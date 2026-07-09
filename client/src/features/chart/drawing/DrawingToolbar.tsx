/**
 * DrawingToolbar — cursor / horizontal-line / trendline / delete (Phase 6).
 *
 * Selecting a draw tool flips `activeDrawTool` in the store, which is what the
 * `DrawingLayer` capture layer keys its `pointerEvents` off (the capture layer
 * only intercepts pointer events while a draw tool — not `cursor` — is active).
 */
import {
  MousePointer2,
  Minus,
  TrendingUp,
  Trash2,
} from "lucide-react";
import { useStore } from "@/store/index.ts";
import type { DrawingTool } from "@/store/drawingsSlice";

const TOOLS: Array<{ tool: DrawingTool; label: string; Icon: typeof Minus }> = [
  { tool: "cursor", label: "Cursor", Icon: MousePointer2 },
  { tool: "horizontal", label: "Horizontal line", Icon: Minus },
  { tool: "trendline", label: "Trendline", Icon: TrendingUp },
  { tool: "delete", label: "Delete line (click a line)", Icon: Trash2 },
];

const buttonStyle = (active: boolean): React.CSSProperties => ({
  display: "flex",
  alignItems: "center",
  justifyContent: "center",
  width: 28,
  height: 28,
  border: "1px solid var(--border-subtle)",
  borderRadius: 6,
  background: active ? "var(--accent-primary)" : "var(--bg-secondary)",
  color: active ? "#fff" : "var(--text-secondary)",
  cursor: "pointer",
});

export default function DrawingToolbar() {
  const activeDrawTool = useStore((s) => s.activeDrawTool);
  const setActiveDrawTool = useStore((s) => s.setActiveDrawTool);

  return (
    <div
      style={{
        position: "absolute",
        top: 8,
        left: "50%",
        transform: "translateX(-50%)",
        display: "flex",
        gap: 4,
        background: "var(--bg-primary)",
        border: "1px solid var(--border-subtle)",
        borderRadius: 8,
        padding: 3,
        zIndex: 9,
      }}
    >
      {TOOLS.map(({ tool, label, Icon }) => (
        <button
          key={tool}
          onClick={() => setActiveDrawTool(tool)}
          style={buttonStyle(activeDrawTool === tool)}
          aria-label={label}
          aria-pressed={activeDrawTool === tool}
          title={label}
        >
          <Icon size={16} />
        </button>
      ))}
    </div>
  );
}
