import type { ReactNode } from "react";

// NotesLayout — the shared two-pane shell for the Briefs and Signal Labs.
//
//   - Left:  a fixed-width (~256px) newest-first selector/menu pane.
//   - Right: a scrollable main view of divider-separated "message" items.
//
// Items are rendered as NOTES, not chat bubbles: each message is a full-width
// block separated by a hairline divider, with a small TIMESTAMP at the
// BOTTOM-LEFT of the block.

export interface NotesMenuItem {
  id: string;
  /** Primary line in the selector. */
  title: string;
  /** Optional secondary line (e.g. session / killzone / count). */
  subtitle?: string;
  /** Optional small timestamp shown in the selector row. */
  timestamp?: string;
}

interface NotesLayoutProps {
  /** Selector rows, newest-first. */
  items: NotesMenuItem[];
  selectedId: string | null;
  onSelect: (id: string) => void;
  /** Title shown above the selector list. */
  menuTitle: string;
  /** Shown when there are no items. */
  emptyMenuLabel?: string;
  /** The main-view content (typically <NoteMessage> blocks). */
  children: ReactNode;
}

export default function NotesLayout({
  items,
  selectedId,
  onSelect,
  menuTitle,
  emptyMenuLabel = "Nothing yet",
  children,
}: NotesLayoutProps) {
  return (
    <div style={{ display: "flex", flex: 1, minHeight: 0, width: "100%" }}>
      {/* Left selector pane */}
      <div
        style={{
          flexShrink: 0,
          width: 256,
          display: "flex",
          flexDirection: "column",
          minHeight: 0,
          borderRight: "1px solid var(--border-subtle)",
          background: "var(--bg-secondary)",
        }}
      >
        <div className="panel-header" style={{ padding: "8px 12px", flexShrink: 0 }}>
          <span style={{ fontSize: 13, fontWeight: 600, color: "var(--text-primary)" }}>
            {menuTitle}
          </span>
        </div>
        <div style={{ overflowY: "auto", flex: 1, minHeight: 0 }}>
          {items.length === 0 && (
            <div style={{ padding: "8px 12px", fontSize: 12, color: "var(--text-tertiary)" }}>
              {emptyMenuLabel}
            </div>
          )}
          {items.map((item) => {
            const active = item.id === selectedId;
            return (
              <button
                key={item.id}
                type="button"
                onClick={() => onSelect(item.id)}
                aria-current={active ? "true" : undefined}
                style={{
                  display: "flex",
                  flexDirection: "column",
                  gap: 2,
                  width: "100%",
                  textAlign: "left",
                  border: "none",
                  borderBottom: "1px solid var(--border-subtle)",
                  borderLeft: active
                    ? "2px solid var(--accent-primary)"
                    : "2px solid transparent",
                  background: active ? "var(--bg-elevated)" : "transparent",
                  cursor: "pointer",
                  padding: "8px 12px",
                }}
              >
                <span
                  style={{
                    fontSize: 13,
                    fontWeight: active ? 600 : 500,
                    color: "var(--text-primary)",
                    overflow: "hidden",
                    textOverflow: "ellipsis",
                    whiteSpace: "nowrap",
                  }}
                >
                  {item.title}
                </span>
                {item.subtitle && (
                  <span style={{ fontSize: 11, color: "var(--text-secondary)" }}>
                    {item.subtitle}
                  </span>
                )}
                {item.timestamp && (
                  <span
                    className="font-mono"
                    style={{ fontSize: 11, color: "var(--text-tertiary)" }}
                  >
                    {item.timestamp}
                  </span>
                )}
              </button>
            );
          })}
        </div>
      </div>

      {/* Right main view */}
      <div
        style={{
          flex: 1,
          minWidth: 0,
          minHeight: 0,
          overflowY: "auto",
          padding: "16px 20px",
        }}
      >
        {children}
      </div>
    </div>
  );
}

// NoteMessage — a single notes-style block: content above, a small
// bottom-left timestamp below, separated from the next block by a divider.
export function NoteMessage({
  timestamp,
  children,
  divider = true,
}: {
  timestamp?: string;
  children: ReactNode;
  divider?: boolean;
}) {
  return (
    <div
      style={{
        display: "flex",
        flexDirection: "column",
        gap: 8,
        paddingBottom: 16,
        marginBottom: 16,
        borderBottom: divider ? "1px solid var(--border-subtle)" : "none",
      }}
    >
      <div>{children}</div>
      {timestamp && (
        <span
          className="font-mono"
          style={{ fontSize: 11, color: "var(--text-tertiary)", alignSelf: "flex-start" }}
        >
          {timestamp}
        </span>
      )}
    </div>
  );
}
