import ChartShell from "@/features/chart/ChartShell";
import CVDChart from "@/components/charts/CVDChart";
import LargeTradeTracker from "@/components/panels/LargeTradeTracker";
import UnusualOptionsActivity from "@/components/panels/UnusualOptionsActivity";
import ProgramGauge from "@/components/panels/ProgramGauge";
import SVIMonitor from "@/components/panels/SVIMonitor";
import Signals from "@/components/panels/Signals";
import MarketBrief from "@/components/panels/MarketBrief";

/**
 * Chart section — the original central chart + sidebar composition, lifted out
 * of App.tsx unchanged. Phase 5a: the chart now mounts `ChartShell` (the thin
 * shell + 3 verbatim-ported hooks) in place of the `PriceChart` monolith. The
 * chart toolbar is re-homed in Phase 5b.
 */
export default function ChartSection() {
  return (
    <div className="layout-body">
      {/* ── Central View ── */}
      <main className="layout-central">
        <div className="central-card">
          {/* Price chart — ~75% */}
          <div className="central-chart">
            <ChartShell />
          </div>

          {/* 1px horizontal divider */}
          <div className="central-divider-h" />

          {/* Bottom row — ~25% */}
          <div className="central-bottom">
            <div className="central-cvd">
              <CVDChart />
            </div>

            {/* 1px vertical divider */}
            <div className="central-divider-v" />

            <div className="central-tracker">
              <LargeTradeTracker />
            </div>

            {/* 1px vertical divider */}
            <div className="central-divider-v" />

            <div className="central-uoa">
              <UnusualOptionsActivity />
            </div>
          </div>
        </div>
      </main>

      {/* ── Right Sidebar ── */}
      <aside className="layout-sidebar">
        <div className="panel-standard">
          <ProgramGauge />
        </div>
        <div className="panel-standard">
          <SVIMonitor />
        </div>

        {/* Panels 3+4: Signals + Brief (zero gap group) */}
        <div className="sidebar-signals-brief-group">
          <Signals />
          <MarketBrief />
        </div>
      </aside>
    </div>
  );
}
