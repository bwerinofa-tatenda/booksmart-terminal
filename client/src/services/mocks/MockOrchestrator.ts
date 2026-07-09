import type { DataSource } from "../data-source/DataSource";
import type { MockDataSource } from "../data-source/MockDataSource";
import { TradeEventGenerator } from "./fixtures/TradeEventGenerator";
import { SyntheticHistoryGenerator } from "./fixtures/SyntheticHistoryGenerator";
import { AbsorptionGenerator } from "./fixtures/AbsorptionGenerator";
import { LiquidityGenerator } from "./fixtures/LiquidityGenerator";
import { CalendarGenerator } from "./fixtures/CalendarGenerator";
import { DeltaGenerator } from "./fixtures/DeltaGenerator";
import { SVIGenerator } from "./fixtures/SVIGenerator";
import { HedgingPressureGenerator } from "./fixtures/HedgingPressureGenerator";
import { ProgramDetectionGenerator } from "./fixtures/ProgramDetectionGenerator";
import { SignalGenerator } from "./fixtures/SignalGenerator";
import { MarketBriefGenerator } from "./fixtures/MarketBriefGenerator";
import { KillzoneGenerator } from "./fixtures/KillzoneGenerator";
import { PriceChartGenerator } from "./fixtures/PriceChartGenerator";
import { HolidayGenerator } from "./fixtures/HolidayGenerator";
import { DepthSnapshotGenerator } from "./fixtures/DepthSnapshotGenerator";
import { UOAGenerator } from "./fixtures/UOAGenerator";
import { OptionsStatusGenerator } from "./fixtures/OptionsStatusGenerator";

/**
 * Starts and stops every mock-data generator against a single DataSource.
 * Usage:
 *   const ds  = new MockDataSource();
 *   const orch = new MockOrchestrator(ds);
 *   orch.start();   // begins emitting all event streams
 *   orch.stop();    // tears down all timers
 */
export class MockOrchestrator {
  private tradeGen: TradeEventGenerator;
  private absorptionGen: AbsorptionGenerator;
  private liquidityGen: LiquidityGenerator;
  private calendarGen: CalendarGenerator;
  private deltaGen: DeltaGenerator;
  private sviGen: SVIGenerator;
  private hedgingGen: HedgingPressureGenerator;
  private programGen: ProgramDetectionGenerator;
  private signalGen: SignalGenerator;
  private marketBriefGen: MarketBriefGenerator;
  private killzoneGen: KillzoneGenerator;
  private priceChartGen: PriceChartGenerator;
  private holidayGen: HolidayGenerator;
  private depthSnapshotGen: DepthSnapshotGenerator;
  private uoaGen: UOAGenerator;
  private optionsStatusGen: OptionsStatusGenerator;
  private synthHistoryGen: SyntheticHistoryGenerator;
  private ds: DataSource;

  constructor(ds: DataSource) {
    this.ds = ds;
    this.tradeGen = new TradeEventGenerator(ds);
    this.absorptionGen = new AbsorptionGenerator(ds, this.tradeGen);
    this.liquidityGen = new LiquidityGenerator(ds, this.tradeGen);
    this.calendarGen = new CalendarGenerator(ds);
    this.deltaGen = new DeltaGenerator(ds);
    this.sviGen = new SVIGenerator(ds);
    this.hedgingGen = new HedgingPressureGenerator(ds);
    this.programGen = new ProgramDetectionGenerator(ds);
    this.signalGen = new SignalGenerator(ds, this.tradeGen);
    this.marketBriefGen = new MarketBriefGenerator(ds);
    this.killzoneGen = new KillzoneGenerator(ds);
    this.priceChartGen = new PriceChartGenerator(ds, this.tradeGen);
    this.holidayGen = new HolidayGenerator(ds);
    this.depthSnapshotGen = new DepthSnapshotGenerator(ds, this.tradeGen);
    this.uoaGen = new UOAGenerator(ds, this.tradeGen);
    this.optionsStatusGen = new OptionsStatusGenerator(ds);
    this.synthHistoryGen = new SyntheticHistoryGenerator(this.tradeGen);
  }

  start(): void {
    this.registerHistoryHandlers();
    this.tradeGen.start();
    this.absorptionGen.start();
    this.liquidityGen.start();
    this.calendarGen.start();
    this.deltaGen.start();
    this.sviGen.start();
    this.hedgingGen.start();
    this.programGen.start();
    this.signalGen.start();
    this.marketBriefGen.start();
    this.killzoneGen.start();
    this.priceChartGen.start();
    this.holidayGen.start();
    this.depthSnapshotGen.start();
    this.uoaGen.start();
    this.optionsStatusGen.start();
  }

  stop(): void {
    this.tradeGen.stop();
    this.absorptionGen.stop();
    this.liquidityGen.stop();
    this.calendarGen.stop();
    this.deltaGen.stop();
    this.sviGen.stop();
    this.hedgingGen.stop();
    this.programGen.stop();
    this.signalGen.stop();
    this.marketBriefGen.stop();
    this.killzoneGen.stop();
    this.priceChartGen.stop();
    this.holidayGen.stop();
    this.depthSnapshotGen.stop();
    this.uoaGen.stop();
    this.optionsStatusGen.stop();
  }

  /**
   * Register the chart-history request handlers on the MockDataSource so the
   * `useHistoryBackfill` hook + LargeTradeTracker resolve `get_bars` /
   * `get_large_trades` offline. Guarded so the orchestrator stays usable
   * against a non-mock DataSource (which has no `setRequestHandler`).
   */
  private registerHistoryHandlers(): void {
    const ds = this.ds as Partial<MockDataSource>;
    if (typeof ds.setRequestHandler !== "function") return;
    const mock = this.ds as MockDataSource;
    mock.setRequestHandler("get_bars", (p) => ({
      instrument: "GCM5",
      bars: this.synthHistoryGen.bars(num(p?.limit, 1500)),
    }));
    mock.setRequestHandler("get_large_trades", (p) =>
      this.synthHistoryGen.largeTrades(num(p?.limit, 50), num(p?.threshold, 20)),
    );
    // Briefs / Signal Labs history (so both populate offline like the real backend).
    mock.setRequestHandler("list_briefs", (p) =>
      this.synthHistoryGen.briefs(num(p?.limit, 30)),
    );
    mock.setRequestHandler("list_signal_sessions", (p) =>
      this.synthHistoryGen.signalSessions(num(p?.limit, 30)),
    );
    mock.setRequestHandler("list_signals", (p) =>
      this.synthHistoryGen.signalSummaries(str(p?.session), num(p?.limit, 100)),
    );
    mock.setRequestHandler("get_signal", (p) =>
      this.synthHistoryGen.signal(str(p?.code)),
    );
  }
}

/** Coerce an unknown request param to a number, falling back to `d`. */
function num(v: unknown, d: number): number {
  return typeof v === "number" ? v : d;
}

/** Coerce an unknown request param to a string, falling back to "". */
function str(v: unknown): string {
  return typeof v === "string" ? v : "";
}
