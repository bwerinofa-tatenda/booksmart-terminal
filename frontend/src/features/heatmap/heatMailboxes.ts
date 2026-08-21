/**
 * The live column mailboxes, one per product.
 *
 * `HeatMailbox` holds one product's columns. This holds the mailboxes, and it
 * is a separate object rather than a `Map` at the call site for one reason: it
 * is where a frame the codec refuses gets contained.
 *
 * `HeatMailbox.accept` throws on a frame `decodeBkh2` rejects, deliberately, so
 * that a plausible half-empty column is never rendered. That is right for the
 * mailbox and wrong at the transport callback, which is what this sits behind:
 * a throw there escapes the worker's message handler, and at 20 Hz a codec
 * disagreement would do it twenty times a second for the life of the tab.
 *
 * The containment is the shape the Python sampler's slot containment settled on
 * (opus F6): a cumulative counter that never clears, one report when the
 * trouble starts, and another every `HEAT_RELOG_EVERY` after that. Staying
 * silent after the first report loses a session that is failing all day;
 * reporting every frame is the flood the containment exists to prevent.
 */

import type { ProductId } from '../../products/registry';
import type { HeatmapHistoryColumn } from './fetchHeatmapHistory';
import { HeatMailbox } from './heatMailbox';

/** 1,200 rejections is one report a minute at the 50 ms cadence. */
export const HEAT_RELOG_EVERY = 1200;

export class HeatMailboxes {
  private readonly byProduct = new Map<ProductId, HeatMailbox>();

  /** Frames the codec refused, cumulative across products and recoveries. */
  rejected = 0;

  accept(product: ProductId, frame: ArrayBuffer): void {
    let mailbox = this.byProduct.get(product);
    if (!mailbox) {
      mailbox = new HeatMailbox();
      this.byProduct.set(product, mailbox);
    }
    try {
      mailbox.accept(frame);
    } catch (error) {
      this.rejected += 1;
      if (this.rejected === 1 || this.rejected % HEAT_RELOG_EVERY === 0) {
        console.error('[heat] column rejected by the codec', {
          product,
          rejected: this.rejected,
          error,
        });
      }
    }
  }

  /** Everything held for a product, oldest first, leaving it empty. */
  drain(product: ProductId): HeatmapHistoryColumn[] {
    return this.byProduct.get(product)?.drain() ?? [];
  }

  clear(): void {
    this.byProduct.clear();
  }
}

/**
 * The app's registry.
 *
 * A module singleton because the consumer is a render loop rather than React:
 * columns arrive twenty times a second and a store that notified on each one
 * would re-render the shell at the column cadence, which is the coupling the
 * mailbox exists to break. `DataSourceProvider` fills it and clears it on
 * teardown; Phase 3's renderer drains it on its own frame clock.
 */
export const heatMailboxes = new HeatMailboxes();
