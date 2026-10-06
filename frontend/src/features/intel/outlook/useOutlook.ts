/**
 * `useOutlook` (K48) and `useOutlookRun` (K19) — the bias list over the grid's window,
 * the run on demand, and one full row by id.
 *
 * The list lives in the hook's own state, unlike the specialists' cycles: the page
 * unmounts only when the trader leaves Intel, and a return there may as well pay one
 * list read. The GENERATE NOW wait ends on exactly four things, so a second click while
 * one is in flight sends nothing — which is why the frame in flight sits in a ref the
 * handler writes, not in the state the next click would have to wait a render to see.
 */

import { useCallback, useEffect, useRef, useState } from 'react';
import { useDataSource } from '../../../app/dataSourceContext';
import { isObject } from '../../../lib/guard';
import { onEachConnect } from '../../../services/datasource/connectionGate';
import type { ProductId } from '../../../products/registry';
import type { MarketCalendar } from '../../../types/hello';
import { windowStart } from '../intelTime';
import { pageRange } from '../specialists/pageRange';
import type { OutlookFrame, OutlookRun, OutlookRunLean } from './outlookRun';
import { normalizeLeanRun, normalizeRun } from './outlookRun';

type Status = 'idle' | 'loading' | 'done' | 'error';

/** Seconds past now that the window's upper edge sits, so a close still settling lands in it. */
const BEFORE_SLACK_S = 300;

export interface OutlookState {
  runs: readonly OutlookRunLean[];
  status: Status;
  truncated: boolean;
  generating: OutlookFrame | null;
  generatingSinceMs: number | null;
  busyFrame: OutlookFrame | null;
  requestFailed: boolean;
  generate: (frame: OutlookFrame) => void;
}

export interface OutlookRunState {
  run: OutlookRun | null;
  status: Status;
}

export function useOutlook(
  product: ProductId,
  cal: MarketCalendar | null,
  nowMs: () => number = Date.now,
): OutlookState {
  const ds = useDataSource();
  const [runs, setRuns] = useState<readonly OutlookRunLean[]>([]);
  const [status, setStatus] = useState<Status>('idle');
  const [truncated, setTruncated] = useState(false);
  const [generating, setGenerating] = useState<OutlookFrame | null>(null);
  const [generatingSinceMs, setGeneratingSinceMs] = useState<number | null>(null);
  const [busyFrame, setBusyFrame] = useState<OutlookFrame | null>(null);
  const [requestFailed, setRequestFailed] = useState(false);
  const generatingRef = useRef<OutlookFrame | null>(null);

  // What the read keeps, read off a ref so the effect doesn't depend on the list.
  const keptRef = useRef(runs);
  useEffect(() => {
    keptRef.current = runs;
  });

  const endWait = useCallback(() => {
    generatingRef.current = null;
    setGenerating(null);
    setGeneratingSinceMs(null);
  }, []);

  useEffect(() => {
    if (cal === null) return;
    let aborted = false;
    let inFlight = false;
    let rerun = false;

    const run = async (soft = false): Promise<void> => {
      if (inFlight) {
        rerun = true;
        return;
      }
      inFlight = true;
      const keep = keptRef.current.length > 0;
      if (!soft && !keep) setStatus('loading');
      try {
        const nowS = Math.floor(nowMs() / 1000);
        const page = await pageRange(
          ds,
          product,
          'outlook_runs',
          windowStart(cal, nowS),
          nowS + BEFORE_SLACK_S,
          () => aborted,
        );
        if (aborted) return;
        const lean: OutlookRunLean[] = [];
        for (const row of page.rows) {
          const run = normalizeLeanRun(row);
          if (run !== null) lean.push(run);
        }
        lean.sort((a, b) => a.generatedAt - b.generatedAt);
        setRuns(lean);
        setTruncated(page.truncated);
        setStatus('done');
      } catch (err) {
        const e = err as { name?: unknown; message?: unknown; reqId?: unknown; code?: unknown };
        console.error('[outlook] query failed', {
          product,
          soft,
          name: e?.name,
          message: e?.message,
          reqId: e?.reqId,
          code: e?.code,
        });
        if (!aborted && !keep) {
          setRuns([]);
          setStatus('error');
        }
      } finally {
        inFlight = false;
        if (rerun && !aborted) {
          rerun = false;
          void run(true);
        }
      }
    };

    const stopGate = onEachConnect(ds, product, () => {
      endWait();
      setBusyFrame(null);
      void run();
    });
    const unsub = ds.subscribe(product, 'OUTLOOK', (ev) => {
      if (isObject(ev) && ev.trigger === 'on_demand') endWait();
      setBusyFrame(null);
      setRequestFailed(false);
      void run(true);
    });
    return () => {
      aborted = true;
      stopGate();
      unsub();
    };
  }, [ds, product, cal, nowMs, endWait]);

  const generate = useCallback(
    (frame: OutlookFrame) => {
      if (generatingRef.current !== null) return;
      generatingRef.current = frame;
      setGenerating(frame);
      setGeneratingSinceMs(nowMs());
      setBusyFrame(null);
      setRequestFailed(false);
      void ds
        .request(product, 'generate_outlook', { frame })
        .then((reply) => {
          if (generatingRef.current === null) return;
          if (isObject(reply) && reply.accepted === true) return;
          const running = isObject(reply) ? reply.running_frame : null;
          endWait();
          setBusyFrame(running === '30m' || running === '4h' ? running : null);
          setRequestFailed(running !== '30m' && running !== '4h');
        })
        .catch(() => {
          if (generatingRef.current === null) return;
          endWait();
          setBusyFrame(null);
          setRequestFailed(true);
        });
    },
    [ds, product, nowMs, endWait],
  );

  return { runs, status, truncated, generating, generatingSinceMs, busyFrame, requestFailed, generate };
}

/** One id's fetch: a run once written is never rewritten (K14). */
interface RunEntry {
  run: OutlookRun | null;
  status: Status;
}

export function useOutlookRun(product: ProductId, id: number | null): OutlookRunState {
  const ds = useDataSource();
  const [entries, setEntries] = useState<Readonly<Record<number, RunEntry>>>({});
  // Which ids already hold a run, read off a ref so the effect doesn't depend on them.
  const heldRef = useRef(entries);
  useEffect(() => {
    heldRef.current = entries;
  });

  useEffect(() => {
    if (id === null) return;
    const already = heldRef.current[id];
    if (already !== undefined && already.run !== null) return;
    let aborted = false;
    const fetchRun = async () => {
      try {
        const reply = await ds.request(product, 'get_outlook_run', { id });
        if (aborted) return;
        const run = normalizeRun(isObject(reply) ? reply.run : null);
        setEntries((prev) => ({
          ...prev,
          [id]: { run, status: run === null ? 'error' : 'done' },
        }));
      } catch (err) {
        const e = err as { name?: unknown; message?: unknown; reqId?: unknown; code?: unknown };
        console.error('[outlook] run fetch failed', {
          product,
          id,
          name: e?.name,
          message: e?.message,
          reqId: e?.reqId,
          code: e?.code,
        });
        if (!aborted) setEntries((prev) => ({ ...prev, [id]: { run: null, status: 'error' } }));
      }
    };
    const stopGate = onEachConnect(ds, product, () => void fetchRun());
    return () => {
      aborted = true;
      stopGate();
    };
  }, [ds, product, id]);

  const entry = id === null ? undefined : entries[id];
  return {
    run: entry?.run ?? null,
    status: id === null ? 'idle' : (entry?.status ?? 'loading'),
  };
}
