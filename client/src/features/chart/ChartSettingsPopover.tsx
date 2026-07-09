/**
 * Phase 5b — `ChartSettingsPopover`
 *
 * The trimmed chart-settings popover, extracted from the legacy
 * `PriceChart.tsx` `ChartSettingsPopover`. It keeps only the controls that
 * survive the rebuild:
 *   - Large-trade marker min/max size (LargeTradeMarkers stays as-is)
 *   - Bottom sub-chart selector (none / volume / delta)
 *   - Placeholders for drawing defaults + bookmap-bar settings (wired in P6)
 *
 * DELETED from the legacy popover: spoof/pull/stack marker sizes, key-level
 * filters, the heatmap controls (color map / cutoffs / opacity / smoothing),
 * and the full visibility-toggle list — their store fields were pruned.
 */
import { useStore } from "@/store/index.ts";
import type { RightGutter } from "@/store/chartOverlaySlice";

const labelStyle: React.CSSProperties = {
  display: "flex",
  flexDirection: "column",
  gap: 2,
  fontSize: 11,
  color: "var(--text-secondary)",
};

const numberInputStyle: React.CSSProperties = {
  width: 56,
  padding: "2px 6px",
  background: "var(--bg-primary)",
  border: "1px solid var(--border-subtle)",
  borderRadius: 4,
  color: "var(--text-primary)",
  fontFamily: "'JetBrains Mono', monospace",
  fontSize: 12,
};

const sectionLabelStyle: React.CSSProperties = {
  fontSize: 11,
  color: "var(--text-secondary)",
  marginBottom: 4,
};

export default function ChartSettingsPopover({
  onClose,
}: {
  onClose: () => void;
}) {
  const markerSizes = useStore((s) => s.markerSizes);
  const setMarkerSizes = useStore((s) => s.setMarkerSizes);
  const bottomOverlay = useStore((s) => s.bottomOverlay);
  const setBottomOverlay = useStore((s) => s.setBottomOverlay);
  const rightGutter = useStore((s) => s.rightGutter);
  const setRightGutter = useStore((s) => s.setRightGutter);
  const vpBinMultiple = useStore((s) => s.vpBinMultiple);
  const setVpBinMultiple = useStore((s) => s.setVpBinMultiple);
  const bookmapPercentile = useStore((s) => s.bookmapPercentile);
  const setBookmapPercentile = useStore((s) => s.setBookmapPercentile);

  const RIGHT_GUTTER_OPTS: Array<{ value: RightGutter; label: string }> = [
    { value: "off", label: "Off" },
    { value: "vp", label: "Vol Profile" },
    { value: "bookmap", label: "Bookmap" },
  ];

  return (
    <div
      className="panel-elevated chart-settings-popover"
      style={{
        position: "absolute",
        top: 36,
        right: 0,
        zIndex: 12,
        padding: "12px 16px",
        minWidth: 220,
        maxHeight: "calc(100vh - 100px)",
        overflowY: "auto",
      }}
      onClick={(e) => e.stopPropagation()}
    >
      <div
        style={{
          fontSize: 13,
          fontWeight: 600,
          color: "var(--text-primary)",
          marginBottom: 8,
        }}
      >
        Chart Settings
      </div>

      {/* Large Trade Marker size inputs */}
      <div style={sectionLabelStyle}>Large Trade Marker Size (px)</div>
      <div style={{ display: "flex", gap: 8, marginBottom: 12 }}>
        <label style={labelStyle}>
          Min
          <input
            type="number"
            min={4}
            max={markerSizes.ltmMax - 1}
            value={markerSizes.ltmMin}
            onChange={(e) => setMarkerSizes({ ltmMin: Number(e.target.value) })}
            style={numberInputStyle}
          />
        </label>
        <label style={labelStyle}>
          Max
          <input
            type="number"
            min={markerSizes.ltmMin + 1}
            max={100}
            value={markerSizes.ltmMax}
            onChange={(e) => setMarkerSizes({ ltmMax: Number(e.target.value) })}
            style={numberInputStyle}
          />
        </label>
      </div>

      {/* Bottom Sub-Chart selector */}
      <div style={{ ...sectionLabelStyle, marginBottom: 6 }}>
        Bottom Sub-Chart
      </div>
      <div
        style={{
          display: "flex",
          gap: 0,
          marginBottom: 12,
          background: "var(--bg-secondary)",
          border: "1px solid var(--border-subtle)",
          borderRadius: 6,
          overflow: "hidden",
        }}
      >
        {(["none", "volume", "delta"] as const).map((opt) => (
          <button
            key={opt}
            onClick={() => setBottomOverlay(opt)}
            style={{
              flex: 1,
              padding: "4px 0",
              fontSize: 11,
              fontFamily: "inherit",
              border: "none",
              cursor: "pointer",
              background:
                bottomOverlay === opt
                  ? "var(--accent-primary)"
                  : "var(--bg-secondary)",
              color: bottomOverlay === opt ? "#fff" : "var(--text-secondary)",
              transition: "background 120ms ease-out",
            }}
            aria-pressed={bottomOverlay === opt}
          >
            {opt === "none" ? "Off" : opt.charAt(0).toUpperCase() + opt.slice(1)}
          </button>
        ))}
      </div>

      {/* Right gutter — MUTUALLY EXCLUSIVE: Volume Profile | Bookmap | Off.
          VP and Bookmap both draw against the right price axis, so exactly one
          (or neither) renders at a time. */}
      <div
        style={{
          ...sectionLabelStyle,
          marginTop: 10,
          marginBottom: 6,
          borderTop: "1px solid var(--border-subtle)",
          paddingTop: 8,
        }}
      >
        Right Gutter
      </div>
      <div
        style={{
          display: "flex",
          gap: 0,
          marginBottom: 12,
          background: "var(--bg-secondary)",
          border: "1px solid var(--border-subtle)",
          borderRadius: 6,
          overflow: "hidden",
        }}
      >
        {RIGHT_GUTTER_OPTS.map((opt) => (
          <button
            key={opt.value}
            onClick={() => setRightGutter(opt.value)}
            style={{
              flex: 1,
              padding: "4px 0",
              fontSize: 11,
              fontFamily: "inherit",
              border: "none",
              cursor: "pointer",
              background:
                rightGutter === opt.value
                  ? "var(--accent-primary)"
                  : "var(--bg-secondary)",
              color:
                rightGutter === opt.value ? "#fff" : "var(--text-secondary)",
              transition: "background 120ms ease-out",
            }}
            aria-pressed={rightGutter === opt.value}
          >
            {opt.label}
          </button>
        ))}
      </div>

      {/* VP bin multiple (only relevant when VP is active). */}
      <div style={sectionLabelStyle}>Volume Profile Bin (× GC tick)</div>
      <div style={{ display: "flex", gap: 8, marginBottom: 12 }}>
        <label style={labelStyle}>
          Bins
          <input
            type="number"
            min={1}
            max={20}
            value={vpBinMultiple}
            onChange={(e) => setVpBinMultiple(Number(e.target.value))}
            style={numberInputStyle}
          />
        </label>
      </div>

      {/* Bookmap percentile cutoff (only relevant when Bookmap is active). */}
      <div style={sectionLabelStyle}>Bookmap Percentile</div>
      <div style={{ display: "flex", gap: 8, marginBottom: 8 }}>
        <label style={labelStyle}>
          Pctl
          <input
            type="number"
            min={0.5}
            max={1}
            step={0.05}
            value={bookmapPercentile}
            onChange={(e) => setBookmapPercentile(Number(e.target.value))}
            style={numberInputStyle}
          />
        </label>
      </div>

      <button
        onClick={onClose}
        style={{
          marginTop: 8,
          fontSize: 11,
          color: "var(--accent-primary)",
          background: "none",
          border: "none",
          cursor: "pointer",
          padding: 0,
        }}
      >
        Close
      </button>
    </div>
  );
}
