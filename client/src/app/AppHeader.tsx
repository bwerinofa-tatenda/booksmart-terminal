import { useCallback } from "react";
import { Moon, Sun } from "lucide-react";
import { useStore } from "@/store";
import DateTimeKillzone from "@/components/header/DateTimeKillzone";
import HedgingPressure from "@/components/header/HedgingPressure";

/**
 * Global app header — rendered across ALL 5 sections (chart/briefs/signals/
 * suites/settings). Hosts the killzone clock + hedging-pressure readout that
 * previously lived chart-only, plus the theme toggle.
 */
export default function AppHeader() {
  const theme = useStore((s) => s.theme);
  const setTheme = useStore((s) => s.setTheme);

  const toggleTheme = useCallback(
    () => setTheme(theme === "dark" ? "light" : "dark"),
    [theme, setTheme],
  );

  return (
    <header className="layout-header">
      <DateTimeKillzone />

      <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
        <HedgingPressure />
        <button
          className="theme-toggle-btn"
          onClick={toggleTheme}
          aria-label="Toggle theme"
          style={{
            width: 32,
            height: 32,
            display: "inline-flex",
            alignItems: "center",
            justifyContent: "center",
            background: "none",
            border: "none",
            cursor: "pointer",
            color: "var(--text-secondary)",
          }}
        >
          {theme === "dark" ? <Sun size={18} /> : <Moon size={18} />}
        </button>
      </div>
    </header>
  );
}
