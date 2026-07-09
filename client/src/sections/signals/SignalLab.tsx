import { useEffect, useMemo, useState } from "react";
import { Check, X } from "lucide-react";
import { useDataSource } from "@/contexts/DataSourceContext";
import { EventType } from "@/services/data-source/DataSource";
import { useStore } from "@/store";
import { useLatestSelection } from "@/hooks/useLatestSelection";
import NotesLayout, { NoteMessage } from "@/components/labs/NotesLayout";
import { buildSignalSections, formatPrice } from "@/lib/signalSections";
import type {
  SignalModel,
  SignalSummary,
  SignalSessionSummary,
  SignalUpdated,
} from "@/types/events";

const SESSION_LIMIT = 50;
const SIGNALS_PER_SESSION = 100;

function formatTimestamp(iso: string | null | undefined): string {
  if (!iso) return "";
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return iso;
  return d.toLocaleString(undefined, {
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
    hour12: false,
  });
}

function signalTypeColor(type: SignalModel["signal_type"]): string {
  return type === "LONG" ? "var(--bullish)" : "var(--bearish)";
}

function statusPillStyle(status: SignalModel["status"]): React.CSSProperties {
  switch (status) {
    case "ACTIVE":
      return { backgroundColor: "var(--bullish)", color: "#fff" };
    case "WAITING":
      return { backgroundColor: "var(--warning)", color: "#1A1A1A" };
    case "INVALIDATED":
      return { backgroundColor: "var(--text-tertiary)", color: "#fff" };
  }
}

// ── A single rendered signal (telegram-style ordered sections) ────────────────

function SignalNote({ signal }: { signal: SignalModel }) {
  const sections = useMemo(() => buildSignalSections(signal), [signal]);

  return (
    <NoteMessage timestamp={formatTimestamp(signal.timestamp)}>
      <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
        {sections.map((section) => {
          if (section.kind === "header") {
            return (
              <div
                key={section.kind}
                style={{
                  fontSize: 14,
                  fontWeight: 700,
                  color: signalTypeColor(signal.signal_type),
                }}
              >
                {section.text}
              </div>
            );
          }

          if (section.kind === "status") {
            return (
              <span
                key={section.kind}
                style={{
                  ...statusPillStyle(signal.status),
                  alignSelf: "flex-start",
                  fontSize: 11,
                  fontWeight: 600,
                  padding: "2px 8px",
                  borderRadius: 9999,
                  lineHeight: "16px",
                }}
              >
                {section.text}
              </span>
            );
          }

          if (section.kind === "prices" && section.rows) {
            return (
              <div
                key={section.kind}
                className="font-mono"
                style={{ display: "flex", flexWrap: "wrap", gap: "4px 16px", fontSize: 12 }}
              >
                {section.rows.map((row) => (
                  <span
                    key={row.label}
                    style={{
                      display: "inline-flex",
                      alignItems: "center",
                      gap: 4,
                      color: "var(--text-primary)",
                    }}
                  >
                    {row.label}: {formatPrice(row.price)}
                    {row.label === "Stop" && signal.status === "INVALIDATED" && (
                      <X size={13} style={{ color: "var(--bearish)" }} strokeWidth={2.5} />
                    )}
                    {row.hit && <Check size={13} style={{ color: "#34D399" }} strokeWidth={2.5} />}
                  </span>
                ))}
              </div>
            );
          }

          if (section.kind === "lowWarning") {
            return (
              <span
                key={section.kind}
                style={{ fontSize: 12, fontStyle: "italic", color: "var(--warning)" }}
              >
                {section.text}
              </span>
            );
          }

          if (section.kind === "reasoning") {
            return (
              <div key={section.kind} style={{ display: "flex", flexDirection: "column", gap: 2 }}>
                <span
                  style={{ fontSize: 11, fontWeight: 700, letterSpacing: 0.4, color: "var(--text-secondary)" }}
                >
                  {section.title}
                </span>
                <span
                  style={{
                    fontSize: 12,
                    color: "var(--text-secondary)",
                    lineHeight: 1.5,
                    whiteSpace: "pre-wrap",
                  }}
                >
                  {section.text}
                </span>
              </div>
            );
          }

          // confidence / killzone / time — inline label rows.
          return (
            <span key={section.kind} style={{ fontSize: 12, color: "var(--text-secondary)" }}>
              {section.title}:{" "}
              <span style={{ color: "var(--text-primary)" }}>
                {section.kind === "time" ? formatTimestamp(section.text) : section.text}
              </span>
            </span>
          );
        })}
      </div>
    </NoteMessage>
  );
}

// ── SignalLab ─────────────────────────────────────────────────────────────────

export default function SignalLab() {
  const dataSource = useDataSource();
  const signals = useStore((s) => s.signals);
  const mergeSignals = useStore((s) => s.mergeSignals);
  const addSignal = useStore((s) => s.addSignal);
  const applySignalUpdated = useStore((s) => s.applySignalUpdated);

  const [sessions, setSessions] = useState<SignalSessionSummary[]>([]);
  // The set of signal codes the `list_signals` history call returned for the
  // CURRENTLY selected session. Keyed by session so a stale fetch can't leak
  // into the wrong session's view.
  const [sessionCodes, setSessionCodes] = useState<{
    session: string;
    codes: Set<string>;
  } | null>(null);

  // Load the session list once.
  useEffect(() => {
    let cancelled = false;
    dataSource
      .request<SignalSessionSummary[]>("list_signal_sessions", { limit: SESSION_LIMIT })
      .then((rows) => {
        if (!cancelled && Array.isArray(rows)) setSessions(rows);
      })
      .catch((err) => console.error("[SignalLab] list_signal_sessions failed:", err));
    return () => {
      cancelled = true;
    };
  }, [dataSource]);

  // Merge live signal frames into the canonical store.
  useEffect(() => {
    const unsubCreated = dataSource.subscribe<SignalModel>(
      EventType.SIGNAL_CREATED,
      (signal) => addSignal(signal),
    );
    const unsubUpdated = dataSource.subscribe<SignalUpdated>(
      EventType.SIGNAL_UPDATED,
      (update) => applySignalUpdated(update),
    );
    return () => {
      unsubCreated();
      unsubUpdated();
    };
  }, [dataSource, addSignal, applySignalUpdated]);

  const sessionIds = useMemo(() => sessions.map((s) => s.session), [sessions]);
  const { selectedId: selectedSession, select } = useLatestSelection(sessionIds);

  // When a session is selected, fetch its signal summaries then the full record
  // for each, merging the full models into the canonical store.
  useEffect(() => {
    if (!selectedSession) return;
    let cancelled = false;

    (async () => {
      try {
        const summaries = await dataSource.request<SignalSummary[]>("list_signals", {
          session: selectedSession,
          limit: SIGNALS_PER_SESSION,
        });
        if (cancelled || !Array.isArray(summaries)) return;

        // Record the codes that belong to this session so the store can be
        // filtered by session in the derivation below.
        setSessionCodes({
          session: selectedSession,
          codes: new Set(summaries.map((s) => s.signal_id)),
        });

        const fulls = await Promise.all(
          summaries.map((s) =>
            dataSource
              .request<SignalModel | null>("get_signal", { code: s.signal_code })
              .catch((err) => {
                console.error("[SignalLab] get_signal failed:", s.signal_code, err);
                return null;
              }),
          ),
        );
        if (cancelled) return;
        const loaded = fulls.filter((s): s is SignalModel => s != null);
        if (loaded.length > 0) mergeSignals(loaded);
      } catch (err) {
        console.error("[SignalLab] list_signals failed:", err);
      }
    })();

    return () => {
      cancelled = true;
    };
  }, [dataSource, selectedSession, mergeSignals]);

  // Derive the signals shown for the selected session. A stored signal belongs
  // to the session if EITHER its code came back from this session's
  // `list_signals` call, OR it is a live SIGNAL_CREATED whose killzone matches
  // the session's killzone (so freshly arrived signals slot in without an
  // effect-driven setState). Pure derivation — no cascading renders.
  const visibleSignals = useMemo(() => {
    if (!selectedSession) return [];
    const codes =
      sessionCodes?.session === selectedSession ? sessionCodes.codes : null;
    const activeKz = sessions.find((s) => s.session === selectedSession)?.killzone;
    return signals.filter(
      (s) =>
        codes?.has(s.signal_id) ||
        (activeKz != null && s.killzone === activeKz),
    );
  }, [signals, sessionCodes, sessions, selectedSession]);

  const menuItems = sessions.map((s) => ({
    id: s.session,
    title: s.session,
    subtitle: s.killzone ? `${s.killzone} · ${s.count} signal${s.count === 1 ? "" : "s"}` : `${s.count}`,
    timestamp: formatTimestamp(s.latest),
  }));

  return (
    <NotesLayout
      menuTitle="Sessions"
      emptyMenuLabel="No signals yet"
      items={menuItems}
      selectedId={selectedSession}
      onSelect={select}
    >
      {!selectedSession && (
        <span style={{ fontSize: 13, color: "var(--text-tertiary)" }}>Select a session.</span>
      )}
      {selectedSession && visibleSignals.length === 0 && (
        <span style={{ fontSize: 13, color: "var(--text-tertiary)" }}>No signals in this session.</span>
      )}
      {visibleSignals.map((signal) => (
        <SignalNote key={signal.signal_id} signal={signal} />
      ))}
    </NotesLayout>
  );
}
