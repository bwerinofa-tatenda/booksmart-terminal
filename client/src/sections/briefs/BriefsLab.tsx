import { useEffect, useMemo } from "react";
import ReactMarkdown from "react-markdown";
import { useDataSource } from "@/contexts/DataSourceContext";
import { EventType } from "@/services/data-source/DataSource";
import { useStore } from "@/store";
import { useLatestSelection } from "@/hooks/useLatestSelection";
import NotesLayout, { NoteMessage } from "@/components/labs/NotesLayout";
import { parseBrief } from "@/lib/parseBrief";
import type { MarketBrief } from "@/types/events";

const BRIEF_HISTORY_LIMIT = 50;

// Browser-local time display (matches the CAT killzone labels per the plan).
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

function briefMenuTitle(brief: MarketBrief): string {
  if (brief.isWeekly) return "Weekly Recap";
  if (brief.killzone) return `${brief.killzone} Brief`;
  return "Market Brief";
}

// react-markdown component map — ported from the legacy MarketBrief.tsx renderer.
const MARKDOWN_COMPONENTS = {
  h1: ({ children }: { children?: React.ReactNode }) => (
    <h1 style={{ fontSize: 14, fontWeight: 700, color: "var(--text-primary)", margin: "0 0 8px" }}>
      {children}
    </h1>
  ),
  h2: ({ children }: { children?: React.ReactNode }) => (
    <h2 style={{ fontSize: 13, fontWeight: 700, color: "var(--text-primary)", margin: "12px 0 6px" }}>
      {children}
    </h2>
  ),
  h3: ({ children }: { children?: React.ReactNode }) => (
    <h3 style={{ fontSize: 13, fontWeight: 600, color: "var(--text-primary)", margin: "10px 0 6px" }}>
      {children}
    </h3>
  ),
  p: ({ children }: { children?: React.ReactNode }) => (
    <p style={{ fontSize: 13, color: "var(--text-primary)", margin: "0 0 8px", lineHeight: 1.6 }}>
      {children}
    </p>
  ),
  strong: ({ children }: { children?: React.ReactNode }) => (
    <strong style={{ color: "var(--text-primary)", fontWeight: 700 }}>{children}</strong>
  ),
  code: ({ children }: { children?: React.ReactNode }) => (
    <code
      className="font-mono"
      style={{ fontSize: 12, padding: "1px 4px", borderRadius: 3, backgroundColor: "var(--bg-elevated)" }}
    >
      {children}
    </code>
  ),
  ul: ({ children }: { children?: React.ReactNode }) => (
    <ul style={{ margin: "0 0 8px", paddingLeft: 18, display: "flex", flexDirection: "column", gap: 4 }}>
      {children}
    </ul>
  ),
  li: ({ children }: { children?: React.ReactNode }) => (
    <li style={{ fontSize: 13, color: "var(--text-primary)", lineHeight: 1.5 }}>{children}</li>
  ),
  pre: ({ children }: { children?: React.ReactNode }) => (
    <pre
      style={{
        whiteSpace: "pre-wrap",
        wordWrap: "break-word",
        overflowWrap: "break-word",
        margin: "0 0 8px",
        fontSize: 13,
        lineHeight: 1.5,
        color: "var(--text-primary)",
        background: "none",
        padding: 0,
      }}
    >
      {children}
    </pre>
  ),
};

function StructureTable({ briefContent }: { briefContent: string }) {
  const parsed = useMemo(() => parseBrief(briefContent), [briefContent]);

  // Narrative-first: if no structure was extracted, render nothing here — the
  // narrative below carries the full content.
  if (parsed.sections.length === 0 && !parsed.confidence && !parsed.probability) {
    return null;
  }

  return (
    <div
      style={{
        display: "flex",
        flexDirection: "column",
        gap: 0,
        border: "1px solid var(--border-subtle)",
        borderRadius: 0,
        marginBottom: 16,
        background: "var(--bg-secondary)",
      }}
    >
      {(parsed.confidence || parsed.probability) && (
        <div
          style={{
            display: "flex",
            gap: 16,
            padding: "8px 12px",
            borderBottom: "1px solid var(--border-subtle)",
            fontSize: 12,
          }}
        >
          {parsed.confidence && (
            <span style={{ color: "var(--text-secondary)" }}>
              Confidence:{" "}
              <span style={{ color: "var(--text-primary)", fontWeight: 600 }}>{parsed.confidence}</span>
            </span>
          )}
          {parsed.probability && (
            <span style={{ color: "var(--text-secondary)" }}>
              Probability:{" "}
              <span className="font-mono" style={{ color: "var(--text-primary)", fontWeight: 600 }}>
                {parsed.probability}
              </span>
            </span>
          )}
        </div>
      )}
      {parsed.sections.map((section) => (
        <div
          key={section.title}
          style={{
            display: "flex",
            flexDirection: "column",
            gap: 4,
            padding: "8px 12px",
            borderBottom: "1px solid var(--border-subtle)",
          }}
        >
          <span
            style={{
              fontSize: 11,
              fontWeight: 700,
              letterSpacing: 0.4,
              color: "var(--text-secondary)",
            }}
          >
            {section.title}
          </span>
          <span style={{ fontSize: 12, color: "var(--text-primary)", lineHeight: 1.5, whiteSpace: "pre-wrap" }}>
            {section.body}
          </span>
        </div>
      ))}
    </div>
  );
}

export default function BriefsLab() {
  const dataSource = useDataSource();
  const briefs = useStore((s) => s.briefs);
  const mergeBriefs = useStore((s) => s.mergeBriefs);
  const addBrief = useStore((s) => s.addBrief);

  // Hydrate history once on mount.
  useEffect(() => {
    let cancelled = false;
    dataSource
      .request<MarketBrief[]>("list_briefs", { limit: BRIEF_HISTORY_LIMIT })
      .then((rows) => {
        if (!cancelled && Array.isArray(rows)) mergeBriefs(rows);
      })
      .catch((err) => {
        console.error("[BriefsLab] list_briefs failed:", err);
      });
    return () => {
      cancelled = true;
    };
  }, [dataSource, mergeBriefs]);

  // Merge live brief frames.
  useEffect(() => {
    return dataSource.subscribe<MarketBrief>(EventType.MARKET_BRIEF, (brief) => {
      addBrief(brief);
    });
  }, [dataSource, addBrief]);

  // Stable id per brief: prefer briefId, fall back to timestamp for unkeyed
  // live frames so they remain selectable.
  const itemId = (b: MarketBrief): string =>
    b.briefId != null ? String(b.briefId) : `ts:${b.timestamp}`;

  const ids = useMemo(() => briefs.map(itemId), [briefs]);
  const { selectedId, select } = useLatestSelection(ids);

  const selected = briefs.find((b) => itemId(b) === selectedId) ?? null;

  const menuItems = briefs.map((b) => ({
    id: itemId(b),
    title: briefMenuTitle(b),
    subtitle: b.isWeekly ? "Weekly" : (b.session ?? undefined),
    timestamp: formatTimestamp(b.timestamp),
  }));

  return (
    <NotesLayout
      menuTitle="Briefs"
      emptyMenuLabel="No briefs yet"
      items={menuItems}
      selectedId={selectedId}
      onSelect={select}
    >
      {!selected && (
        <span style={{ fontSize: 13, color: "var(--text-tertiary)" }}>Select a brief.</span>
      )}
      {selected && (
        <NoteMessage timestamp={formatTimestamp(selected.timestamp)} divider={false}>
          <StructureTable briefContent={selected.content} />
          <div style={{ overflowWrap: "break-word", wordBreak: "break-word" }}>
            <ReactMarkdown components={MARKDOWN_COMPONENTS}>{selected.content}</ReactMarkdown>
          </div>
        </NoteMessage>
      )}
    </NotesLayout>
  );
}
