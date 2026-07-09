/**
 * Phase 5b — `SymbolSearch` (GC-only scaffold)
 *
 * The symbol switcher UI: a search input + dropdown that, for now, resolves
 * only to the front-month GC instrument. Selecting a result sets
 * `activeSymbol` in the store so later phases (drawings / volume profile) can
 * key their per-symbol state off it. The multi-result resolver +
 * multi-symbol streaming are a later sprint — for now the only match is GC.
 */
import { useMemo, useState } from "react";
import { Search } from "lucide-react";
import { useStore } from "@/store/index.ts";
import { AVAILABLE_SYMBOLS } from "@/store/symbolSlice.ts";

export default function SymbolSearch() {
  const activeSymbol = useStore((s) => s.activeSymbol);
  const setActiveSymbol = useStore((s) => s.setActiveSymbol);
  const [query, setQuery] = useState("");
  const [open, setOpen] = useState(false);

  // GC-only scaffold: filter the (single-entry) symbol list by the query.
  const results = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q) return AVAILABLE_SYMBOLS;
    return AVAILABLE_SYMBOLS.filter(
      (s) =>
        s.root.toLowerCase().includes(q) ||
        s.label.toLowerCase().includes(q) ||
        s.id.toLowerCase().includes(q),
    );
  }, [query]);

  return (
    <div style={{ position: "relative", userSelect: "none" }}>
      <div
        style={{
          display: "flex",
          alignItems: "center",
          gap: 6,
          background: "var(--bg-secondary)",
          border: "1px solid var(--border-subtle)",
          borderRadius: 6,
          padding: "2px 8px",
          height: 28,
          boxSizing: "border-box",
        }}
      >
        <Search size={14} color="var(--text-secondary)" />
        <input
          type="text"
          value={query}
          placeholder={activeSymbol.root}
          aria-label="Search symbol"
          onChange={(e) => setQuery(e.target.value)}
          onFocus={() => setOpen(true)}
          // Delay close so a result click registers before blur hides the list.
          onBlur={() => setTimeout(() => setOpen(false), 120)}
          style={{
            width: 96,
            border: "none",
            outline: "none",
            background: "transparent",
            color: "var(--text-primary)",
            fontFamily: "inherit",
            fontSize: 12,
          }}
        />
      </div>

      {open && results.length > 0 && (
        <div
          role="listbox"
          style={{
            position: "absolute",
            top: 32,
            left: 0,
            minWidth: 180,
            background: "var(--bg-elevated)",
            border: "1px solid var(--border-subtle)",
            borderRadius: 6,
            boxShadow: "var(--shadow-elevated)",
            zIndex: 12,
            overflow: "hidden",
          }}
        >
          {results.map((sym) => (
            <button
              key={sym.id}
              role="option"
              aria-selected={sym.id === activeSymbol.id}
              onMouseDown={(e) => {
                // onMouseDown fires before the input's onBlur, so selection
                // applies even though blur is about to close the list.
                e.preventDefault();
                setActiveSymbol(sym);
                setQuery("");
                setOpen(false);
              }}
              style={{
                display: "flex",
                flexDirection: "column",
                alignItems: "flex-start",
                width: "100%",
                padding: "6px 10px",
                border: "none",
                cursor: "pointer",
                background:
                  sym.id === activeSymbol.id
                    ? "var(--bg-secondary)"
                    : "transparent",
                color: "var(--text-primary)",
                fontFamily: "inherit",
                textAlign: "left",
              }}
            >
              <span style={{ fontSize: 12, fontWeight: 600 }}>{sym.root}</span>
              <span style={{ fontSize: 10, color: "var(--text-secondary)" }}>
                {sym.label} · {sym.exchange}
              </span>
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
