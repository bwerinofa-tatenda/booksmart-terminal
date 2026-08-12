import {
  Activity,
  ChartCandlestick,
  ChartPie,
  Layers,
  Sparkles,
  Zap,
  type LucideIcon,
} from 'lucide-react';

/** The six sections (D1). Rail labels per the mockup (appearance authority). */
export interface SectionDef {
  id: 'chart' | 'flow' | 'orderflow' | 'structure' | 'options' | 'intel';
  railLabel: string;
  title: string;
  description: string;
  chips: string[];
  phase: string;
  icon: LucideIcon;
}

export const SECTIONS: readonly SectionDef[] = [
  {
    id: 'chart',
    railLabel: 'CHART',
    title: 'CHART',
    description: 'Price chart with the full overlay suite and toolbar.',
    chips: [
      'Candles / line',
      'Key levels + descriptions',
      'Large trades',
      'GEX walls + zero-γ',
      'Session shading',
      'Crosshair + wheel zoom/pan',
    ],
    phase: 'P4a',
    icon: ChartCandlestick,
  },
  {
    id: 'flow',
    railLabel: 'FLOW',
    title: 'FLOW',
    description: 'Delta / SVI / regime / COB / session-CVD dashboard.',
    chips: [
      'Cumulative delta + axis-R verdicts',
      'SVI flow regime',
      'Regime monitor (price × vol)',
      'Order book · COB',
      'Session CVD',
    ],
    phase: 'P5',
    icon: Activity,
  },
  {
    id: 'orderflow',
    railLabel: 'EVENTS',
    title: 'ORDERFLOW EVENTS',
    description: 'Unified live event tape with filters, per-type stat tiles, and locate-on-chart.',
    chips: [
      'Absorption + sweeps',
      'Large trades + follow-through',
      'Liquidity markers',
      'Regime transitions',
      'Level reactions S1–S6',
      'HELD/BROKEN stats by session',
    ],
    phase: 'P6',
    icon: Zap,
  },
  {
    id: 'structure',
    railLabel: 'STRUCT',
    title: 'STRUCTURE',
    description: "The market's map: levels, value, and how price reacts at them.",
    chips: [
      'Key levels table · naked · block flags',
      'Multi-horizon hi/lo',
      'Volume profile + developing VA',
      'Level reactions state machine',
      'Session ranges',
    ],
    phase: 'P7',
    icon: Layers,
  },
  {
    id: 'options',
    railLabel: 'OPTIONS',
    title: 'OPTIONS',
    description:
      'Dealer positioning per DTE; degrades honestly per source (GC Rithmic live · ES/NQ CBOE 10-min snapshots).',
    chips: [
      'GEX ladder + walls + zero-γ',
      'Hedging composite detail',
      'UOA feed + 8h summary',
      '0DTE focus',
      'Snapshot age / basis / OI coverage',
    ],
    phase: 'P8',
    icon: ChartPie,
  },
  {
    id: 'intel',
    railLabel: 'INTEL',
    title: 'INTEL',
    description: 'Briefs reader + signal lifecycle dashboard; signal pins overlay onto the chart.',
    chips: [
      'Market briefs (killzone / daily / weekly)',
      'Signal lifecycle + outcomes',
      'Bias tracker state',
      'Four-dimension vote view',
    ],
    phase: 'P9',
    icon: Sparkles,
  },
];

export type SectionId = SectionDef['id'];

export function isSectionId(v: string | undefined): v is SectionId {
  return SECTIONS.some((s) => s.id === v);
}
