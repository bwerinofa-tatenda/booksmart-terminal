import { useEffect } from "react";
import { useStore } from "@/store";
import AuthGate from "@/app/AuthGate";
import SectionRail from "@/app/SectionRail";
import AppHeader from "@/app/AppHeader";
import ChartSection from "@/sections/chart/ChartSection";
import BriefsLab from "@/sections/briefs/BriefsLab";
import SignalLab from "@/sections/signals/SignalLab";
import IndicatorSuites from "@/sections/suites/IndicatorSuites";
import Settings from "@/sections/settings/Settings";
import type { Section } from "@/store/viewSlice";

function SectionView({ section }: { section: Section }) {
  // Plain switch on activeSection — no react-router, no swap seam.
  switch (section) {
    case "chart":
      return <ChartSection />;
    case "briefs":
      return <BriefsLab />;
    case "signals":
      return <SignalLab />;
    case "suites":
      return <IndicatorSuites />;
    case "settings":
      return <Settings />;
    default:
      return null;
  }
}

function AppShell() {
  const activeSection = useStore((s) => s.activeSection);

  return (
    <div className="app-shell">
      <SectionRail />
      <div className="app-main">
        {/* Global header — visible across ALL 5 sections. */}
        <AppHeader />
        <div className="app-section">
          <SectionView section={activeSection} />
        </div>
      </div>
    </div>
  );
}

function App() {
  const theme = useStore((s) => s.theme);

  // Theme effect — ported verbatim from the original App.tsx.
  useEffect(() => {
    document.documentElement.setAttribute("data-theme", theme);
  }, [theme]);

  return (
    <AuthGate>
      <AppShell />
    </AuthGate>
  );
}

export default App;
