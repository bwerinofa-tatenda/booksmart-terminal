import { useEffect, useRef, useState } from "react";
import { useDataSource } from "@/contexts/DataSourceContext";
import { NoteMessage } from "@/components/labs/NotesLayout";
import { type SuiteDescriptor, suiteEvents } from "./suiteDimensionMap";

// SuiteLiveReadout — block (1) of the Suites main view. Subscribes the suite's
// mapped event(s) and renders a short rolling list of the most-recent frames as
// notes-style items (bottom-left timestamp), newest-first.

const MAX_ROWS = 25;

interface ReadoutRow {
  id: number;
  eventType: string;
  summary: string;
  timestamp: string;
}

// Browser-local time display (matches the Labs).
function formatTimestamp(iso: string | null | undefined): string {
  if (!iso) return "";
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return String(iso);
  return d.toLocaleString(undefined, {
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
    hour12: false,
  });
}

function numberOr(value: unknown, digits = 2): string | null {
  return typeof value === "number" && Number.isFinite(value)
    ? value.toFixed(digits)
    : null;
}

// Best-effort one-line summary from a wire frame. The Suites readout is a live
// glance, not a structured ledger, so this is a compact human label per event
// shape — falling back to the eventType when no known fields are present.
function summarize(eventType: string, e: Record<string, unknown>): string {
  const parts: string[] = [];
  const side = e.side ?? e.direction ?? e.bias ?? e.signal_type;
  if (typeof side === "string") parts.push(side);

  const price =
    numberOr(e.price_level ?? e.price ?? e.price_zone ?? e.entry_price, 1);
  if (price) parts.push(`@ ${price}`);

  const vol = numberOr(e.volume ?? e.volume_delta ?? e.bucket_volume, 0);
  if (vol) parts.push(`vol ${vol}`);

  const regime = e.flow_regime ?? e.regime ?? e.role ?? e.event_type;
  if (typeof regime === "string") parts.push(regime);

  const score = numberOr(e.score ?? e.signed_pressure_short, 2);
  if (score) parts.push(`p ${score}`);

  const cvd = numberOr(e.session_cvd, 0);
  if (cvd) parts.push(`cvd ${cvd}`);

  const msg = e.message ?? e.narrative ?? e.details ?? e.implication;
  if (typeof msg === "string" && msg) parts.push(msg);

  return parts.length > 0 ? parts.join(" · ") : eventType;
}

export default function SuiteLiveReadout({ suite }: { suite: SuiteDescriptor }) {
  const dataSource = useDataSource();
  const [rows, setRows] = useState<ReadoutRow[]>([]);
  const nextId = useRef(0);

  // Subscribe the suite's mapped events. The component is keyed by suite.id in
  // IndicatorSuites, so a suite change REMOUNTS this component with empty rows —
  // one suite's frames never leak into another's view (no in-effect reset).
  useEffect(() => {
    const events = suiteEvents(suite.id);
    const unsubs = events.map((eventType) =>
      dataSource.subscribe<Record<string, unknown>>(eventType, (frame) => {
        const e = (frame ?? {}) as Record<string, unknown>;
        const row: ReadoutRow = {
          id: nextId.current++,
          eventType,
          summary: summarize(eventType, e),
          timestamp:
            typeof e.timestamp === "string"
              ? e.timestamp
              : new Date().toISOString(),
        };
        setRows((prev) => [row, ...prev].slice(0, MAX_ROWS));
      }),
    );
    return () => {
      for (const unsub of unsubs) unsub();
    };
  }, [dataSource, suite.id]);

  return (
    <section data-testid="suite-live-readout">
      <div
        style={{
          fontSize: 11,
          fontWeight: 700,
          letterSpacing: 0.4,
          color: "var(--text-secondary)",
          marginBottom: 12,
        }}
      >
        LIVE READOUT
      </div>
      {rows.length === 0 && (
        <span style={{ fontSize: 13, color: "var(--text-tertiary)" }}>
          Waiting for live {suite.label} events…
        </span>
      )}
      {rows.map((row) => (
        <NoteMessage key={row.id} timestamp={formatTimestamp(row.timestamp)}>
          <div style={{ display: "flex", flexDirection: "column", gap: 2 }}>
            <span
              className="font-mono"
              style={{ fontSize: 10, color: "var(--text-tertiary)", letterSpacing: 0.3 }}
            >
              {row.eventType}
            </span>
            <span style={{ fontSize: 13, color: "var(--text-primary)" }}>
              {row.summary}
            </span>
          </div>
        </NoteMessage>
      ))}
    </section>
  );
}
