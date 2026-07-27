/**
 * The armed drawing tool — TRANSIENT ON PURPOSE (drawing-tools spec §5), which is
 * why it is its own store and not a fourth `CursorMode`.
 *
 * `CursorMode = 'cross' | 'pointer'` is PERSISTED per product in `chartSettings`.
 * Adding a `'draw'` mode there would boot the terminal into draw mode days later,
 * pointing at a chart the operator came back to read — every press placing a line
 * they did not ask for. The tool is armed for ONE placement and clears itself.
 *
 * No `persist` middleware here, deliberately. Nothing about it survives a reload.
 */

import { create } from 'zustand';
import type { DrawingKind } from './drawings';

interface ChartToolsState {
  /** `null` = no tool armed: presses hit-test, and a miss falls through to pan. */
  tool: DrawingKind | null;
  setTool: (tool: DrawingKind | null) => void;
}

export const useChartToolsStore = create<ChartToolsState>()((set) => ({
  tool: null,
  setTool: (tool) => set({ tool }),
}));
