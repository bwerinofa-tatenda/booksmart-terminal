import { Moon, Sun } from "lucide-react";
import { useStore } from "@/store";
import type { ConnectionStatus } from "@/store";

const STATUS_META: Record<
  ConnectionStatus,
  { label: string; color: string }
> = {
  connected: { label: "Connected", color: "var(--bullish)" },
  connecting: { label: "Connecting…", color: "var(--warning)" },
  reconnecting: { label: "Reconnecting…", color: "var(--warning)" },
  disconnected: { label: "Disconnected", color: "var(--critical)" },
};

export default function Settings() {
  const theme = useStore((s) => s.theme);
  const setTheme = useStore((s) => s.setTheme);
  const connectionStatus = useStore((s) => s.connectionStatus);
  const logout = useStore((s) => s.logout);

  const status = STATUS_META[connectionStatus];

  return (
    <div className="settings-section">
      <div className="settings-card">
        <h2 className="settings-heading">Settings</h2>

        {/* Theme */}
        <div className="settings-row">
          <span className="settings-row-label">Theme</span>
          <button
            type="button"
            className="settings-action"
            onClick={() => setTheme(theme === "dark" ? "light" : "dark")}
          >
            {theme === "dark" ? <Sun size={16} /> : <Moon size={16} />}
            <span>{theme === "dark" ? "Light" : "Dark"}</span>
          </button>
        </div>

        {/* Connection */}
        <div className="settings-row">
          <span className="settings-row-label">Connection</span>
          <span
            className="settings-status"
            style={{ color: status.color }}
          >
            <span
              className="settings-status-dot"
              style={{ backgroundColor: status.color }}
            />
            {status.label}
          </span>
        </div>

        {/* Logout */}
        <div className="settings-row">
          <span className="settings-row-label">Session</span>
          <button
            type="button"
            className="settings-action settings-action--danger"
            onClick={logout}
          >
            Log out
          </button>
        </div>
      </div>
    </div>
  );
}
