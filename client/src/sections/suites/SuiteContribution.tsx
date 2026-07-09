import { useStore } from "@/store";
import { useLatestSignal } from "@/hooks/useLatestSignal";
import { type SuiteDescriptor } from "./suiteDimensionMap";

// SuiteContribution — block (2) of the Suites main view.
//
// Phase 8 ships the Signal-Lab-LINK fallback: for the most-recent signal, render
// a jump that switches to the Signals section (where the Signal Lab auto-selects
// the newest session — i.e. the latest signal). The structured contribution
// ledger is DEFERRED to Phase 8b. NO prose-parsing of bias_reasoning.

function formatTimestamp(iso: string | null | undefined): string {
  if (!iso) return "";
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return String(iso);
  return d.toLocaleString(undefined, {
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
    hour12: false,
  });
}

export default function SuiteContribution({
  suite,
}: {
  suite: SuiteDescriptor;
}) {
  const latestSignal = useLatestSignal();
  const setActiveSection = useStore((s) => s.setActiveSection);

  return (
    <section data-testid="suite-contribution">
      <div
        style={{
          fontSize: 11,
          fontWeight: 700,
          letterSpacing: 0.4,
          color: "var(--text-secondary)",
          marginBottom: 12,
        }}
      >
        CONTRIBUTION TO LATEST SIGNAL
      </div>

      <div
        style={{
          fontSize: 12,
          color: "var(--text-secondary)",
          marginBottom: 12,
          lineHeight: 1.5,
        }}
      >
        {suite.label} contributes to the{" "}
        <span style={{ color: "var(--text-primary)", fontWeight: 600 }}>
          {suite.dimension}
        </span>{" "}
        confluence dimension.
      </div>

      {!latestSignal && (
        <span style={{ fontSize: 13, color: "var(--text-tertiary)" }}>
          No signal yet — the contribution link appears once a signal is created.
        </span>
      )}

      {latestSignal && (
        <button
          type="button"
          data-testid="signal-lab-link"
          onClick={() => setActiveSection("signals")}
          style={{
            display: "flex",
            flexDirection: "column",
            gap: 4,
            width: "100%",
            textAlign: "left",
            cursor: "pointer",
            border: "1px solid var(--border-subtle)",
            background: "var(--bg-secondary)",
            padding: "10px 12px",
          }}
        >
          <span style={{ fontSize: 13, fontWeight: 600, color: "var(--accent-primary)" }}>
            Open in Signal Lab →
          </span>
          <span style={{ fontSize: 12, color: "var(--text-primary)" }}>
            {latestSignal.signal_type} {latestSignal.instrument}
            {latestSignal.killzone ? ` · ${latestSignal.killzone}` : ""}
            {latestSignal.confidence ? ` · ${latestSignal.confidence}` : ""}
          </span>
          <span
            className="font-mono"
            style={{ fontSize: 11, color: "var(--text-tertiary)" }}
          >
            {latestSignal.signal_id} · {formatTimestamp(latestSignal.timestamp)}
          </span>
        </button>
      )}
    </section>
  );
}
