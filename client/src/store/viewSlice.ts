import type { StateCreator } from "zustand";

// ---------------------------------------------------------------------------
// View slice — single `activeSection` driving a plain `switch` in the app
// shell (no react-router, no swap seam). Persisted under `booksmart:section`.
// ---------------------------------------------------------------------------

const SECTION_KEY = "booksmart:section";

export const SECTIONS = [
  "chart",
  "briefs",
  "signals",
  "suites",
  "settings",
] as const;

export type Section = (typeof SECTIONS)[number];

export function loadSection(): Section {
  const stored = localStorage.getItem(SECTION_KEY);
  return SECTIONS.includes(stored as Section) ? (stored as Section) : "chart";
}

export interface ViewSlice {
  activeSection: Section;
  setActiveSection: (section: Section) => void;
}

export const createViewSlice: StateCreator<ViewSlice, [], [], ViewSlice> = (
  set,
) => ({
  activeSection: loadSection(),
  setActiveSection: (section) => {
    localStorage.setItem(SECTION_KEY, section);
    set({ activeSection: section });
  },
});
