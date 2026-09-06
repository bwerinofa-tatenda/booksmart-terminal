/**
 * The heatmap settings popover (D500), opened from the flame group in the chart
 * toolbar. Field order and labels are the plan's §3.4.
 *
 * "Show heatmap" writes `chartSettings.heatmap` rather than this slice: that field
 * is chart furniture the toolbar owns, and turning it on is what subscribes the
 * live column.
 */

import { Seg, type SegOption } from '../../components/Seg';
import { Check, GearLabel, NumberField } from '../../components/fields';
import type { ProductId } from '../../products/registry';
import { CHART_DEFAULTS, useChartSettingsStore } from '../../store/chartSettings';
import {
  HEATMAP_DEFAULTS,
  useHeatmapSettingsStore,
  type HeatPalette,
} from '../../store/heatmapSettings';
import { HEAT_RAMPS } from './engine/palettes';

const swatch = (p: HeatPalette): string =>
  `linear-gradient(to right, ${HEAT_RAMPS[p]
    .map((c) => `rgb(${c.map((v) => Math.round(v * 255)).join(' ')})`)
    .join(', ')})`;

// `.seg button` is a centred flex row, so an empty span with only a background
// collapses to 0 by 0 and the gradient paints nothing at all.
const SWATCH_SIZE = {
  flex: '0 0 auto',
  width: 14,
  height: 6,
  marginLeft: 5,
  borderRadius: 2,
} as const;

const PALETTE_OPTIONS: readonly SegOption<HeatPalette>[] = [
  {
    value: 'thermal',
    label: (
      <>
        THERMAL
        <span data-testid="palette-swatch-thermal" style={{ ...SWATCH_SIZE, background: swatch('thermal') }} />
      </>
    ),
  },
  {
    value: 'inferno',
    label: (
      <>
        INFERNO
        <span data-testid="palette-swatch-inferno" style={{ ...SWATCH_SIZE, background: swatch('inferno') }} />
      </>
    ),
  },
  {
    value: 'viridis',
    label: (
      <>
        VIRIDIS
        <span data-testid="palette-swatch-viridis" style={{ ...SWATCH_SIZE, background: swatch('viridis') }} />
      </>
    ),
  },
  {
    value: 'grey',
    label: (
      <>
        GREY
        <span data-testid="palette-swatch-grey" style={{ ...SWATCH_SIZE, background: swatch('grey') }} />
      </>
    ),
  },
];

export interface HeatmapPopoverProps {
  product: ProductId;
}

export function HeatmapPopover({ product }: HeatmapPopoverProps) {
  const chart = useChartSettingsStore((s) => s.byProduct[product] ?? CHART_DEFAULTS);
  const setChart = useChartSettingsStore((s) => s.set);
  const s = useHeatmapSettingsStore((st) => st.byProduct[product] ?? HEATMAP_DEFAULTS);
  const set = useHeatmapSettingsStore((st) => st.set);

  const off = !s.volumeFilter;
  const id = (name: string) => `heat-${product}-${name}`;

  return (
    <div className="ov-pop">
      <h4>LIQUIDITY HEATMAP</h4>
      <Check
        id={id('on')}
        label="Show heatmap"
        checked={chart.heatmap}
        onChange={(v) => setChart(product, { heatmap: v })}
      />
      <GearLabel>HEATMAP STYLE</GearLabel>
      <Seg
        ariaLabel="Heatmap style"
        options={PALETTE_OPTIONS}
        value={s.palette}
        onChange={(v) => set(product, { palette: v })}
      />
      <Check
        id={id('filter')}
        label="Volume filter"
        checked={s.volumeFilter}
        onChange={(v) => set(product, { volumeFilter: v })}
      />
      <div className="ov-sub">
        <Check
          id={id('unit')}
          label="Use contracts"
          checked={s.filterUnit === 'contracts'}
          disabled={off}
          onChange={(v) => set(product, { filterUnit: v ? 'contracts' : 'percent' })}
        />
        {s.filterUnit === 'contracts' ? (
          <NumberField
            label="Threshold (contracts)"
            value={s.filterContracts}
            disabled={off}
            onChange={(v) => set(product, { filterContracts: v })}
          />
        ) : (
          <div className="ov-range">
            <label className="ov-field">
              <span>Threshold %</span>
              <input
                type="range"
                min={0}
                max={100}
                step={1}
                disabled={off}
                value={s.filterPercent}
                onChange={(e) => set(product, { filterPercent: Number(e.target.value) })}
              />
            </label>
            {/* Outside the label: inside, the number would join the field's name. */}
            <b className="mono">{s.filterPercent}</b>
          </div>
        )}
      </div>
      <Check
        id={id('hover')}
        label="Hover info"
        checked={s.hoverInfo}
        onChange={(v) => set(product, { hoverInfo: v })}
      />
      <div className="ov-range">
        <label className="ov-field">
          <span>Contrast</span>
          <input
            type="range"
            min={0.2}
            max={3}
            step={0.05}
            value={s.gamma}
            onChange={(e) => set(product, { gamma: Number(e.target.value) })}
          />
        </label>
        {/* Outside the label: inside, the number would join the field's name. */}
        <b className="mono">{s.gamma.toFixed(2)}</b>
      </div>
      <div className="ov-range">
        <label className="ov-field">
          <span>Exposure</span>
          <input
            type="range"
            min={0.25}
            max={4}
            step={0.05}
            value={s.exposure}
            onChange={(e) => set(product, { exposure: Number(e.target.value) })}
          />
        </label>
        {/* Outside the label: inside, the number would join the field's name. */}
        <b className="mono">{s.exposure.toFixed(2)}</b>
      </div>
      <hr className="ov-sep" />
      <Check
        id={id('light')}
        label="Light mode"
        checked={s.lightMode}
        onChange={(v) => set(product, { lightMode: v })}
      />
      <Check
        id={id('hide')}
        label="Hide candles"
        checked={s.hideCandles}
        onChange={(v) => set(product, { hideCandles: v })}
      />
    </div>
  );
}
