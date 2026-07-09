import {
  CandlestickChart,
  FileText,
  Radio,
  LayoutGrid,
  Settings as SettingsIcon,
} from "lucide-react";
import type { LucideIcon } from "lucide-react";
import { useStore } from "@/store";
import { SECTIONS, type Section } from "@/store/viewSlice";

const SECTION_META: Record<Section, { label: string; Icon: LucideIcon }> = {
  chart: { label: "Chart", Icon: CandlestickChart },
  briefs: { label: "Briefs", Icon: FileText },
  signals: { label: "Signals", Icon: Radio },
  suites: { label: "Suites", Icon: LayoutGrid },
  settings: { label: "Settings", Icon: SettingsIcon },
};

export default function SectionRail() {
  const activeSection = useStore((s) => s.activeSection);
  const setActiveSection = useStore((s) => s.setActiveSection);

  return (
    <nav className="section-rail" aria-label="Sections">
      {SECTIONS.map((section) => {
        const { label, Icon } = SECTION_META[section];
        const active = section === activeSection;
        return (
          <button
            key={section}
            type="button"
            className={`section-rail-btn${active ? " section-rail-btn--active" : ""}`}
            aria-label={label}
            aria-current={active ? "page" : undefined}
            title={label}
            onClick={() => setActiveSection(section)}
          >
            <Icon size={20} />
          </button>
        );
      })}
    </nav>
  );
}
