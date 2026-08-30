/**
 * OverlayPopover (§5 P4b) — the chart OVERLAYS popover content: the seven master
 * toggles (mockup `#ovPop` rows, ORDER + LABELS verbatim) each with a gear that
 * opens its per-overlay settings via BACK-NAVIGATION inside the SAME popover (the
 * P0 `Popover` — one popover, no nested portals). All state is the per-product
 * `overlaySettings` slice. The CHART TEXT and SCROLL WHEEL segs moved out
 * 2026-08-22: text size to the settings popover, wheel mode to the chart toolbar.
 */

import { useState } from 'react';
import { ChevronLeft, Settings2 } from 'lucide-react';
import { Seg, type SegOption } from '../../components/Seg';
import type { ProductId } from '../../products/registry';
import {
  OVERLAY_DEFAULTS,
  useOverlaySettingsStore,
  type GearKey,
  type GexDte,
  type LabelDensity,
  type OverlaySettingsState,
  type ProductOverlaySettings,
  type SizeMode,
  type VpLookback,
  type HistoryMode,
} from '../../store/overlaySettings';
import { isInertFloor, useOverlayFloors, type FloorKey } from '../../store/overlayFloors';
import { useVpFellBack } from '../../store/vpFallback';
import { SESSION_LABELS, SESSION_ORDER } from './overlays/sessions';

type Floors = Readonly<Partial<Record<FloorKey, number>>> | undefined;

type MasterKey = 'kl' | 'cob' | 'lt' | 'lqm' | 'gex' | 'sess' | 'pins';

interface RowDef {
  key: MasterKey;
  gear: GearKey;
  label: string;
  title: string;
}

/** Mockup `#ovPop` rows — order + labels verbatim. */
const ROWS: readonly RowDef[] = [
  { key: 'kl', gear: 'keyLevelsGear', label: 'Key levels + descriptions', title: 'KEY LEVELS' },
  { key: 'cob', gear: 'cobGear', label: 'High resting orders (COB)', title: 'HIGH RESTING ORDERS' },
  { key: 'lt', gear: 'largeTradesGear', label: 'Large trades', title: 'LARGE TRADES' },
  { key: 'lqm', gear: 'stackPullGear', label: 'Liquidity stack/pull markers', title: 'STACK / PULL' },
  { key: 'gex', gear: 'gexGear', label: 'GEX walls + zero-gamma', title: 'GEX WALLS' },
  { key: 'sess', gear: 'sessionsGear', label: 'Session shading', title: 'SESSION SHADING' },
  { key: 'pins', gear: 'pinsGear', label: 'Event + signal pins', title: 'EVENT + SIGNAL PINS' },
];

const DENSITY_OPTIONS: readonly SegOption<LabelDensity>[] = [
  { value: 'all', label: 'ALL' },
  { value: 'clustered', label: 'CLUSTERED' },
  { value: 'minimal', label: 'MINIMAL' },
];
const SIZE_MODE_OPTIONS: readonly SegOption<SizeMode>[] = [
  { value: 'relative', label: 'RELATIVE' },
  { value: 'static', label: 'STATIC' },
];
const GEX_DTE_OPTIONS: readonly { value: GexDte; label: string }[] = [
  { value: 'follow', label: 'FOLLOW HEADER' },
  { value: 'all', label: 'ALL' },
  { value: '0dte', label: '0DTE' },
  { value: '1dte', label: '1DTE' },
  { value: 'weekly', label: 'WEEKLY' },
  { value: 'monthly', label: 'MONTHLY' },
];
const HISTORY_OPTIONS: readonly SegOption<HistoryMode>[] = [
  { value: 'off', label: 'OFF' },
  { value: 'structural', label: 'STRUCT' },
  { value: 'structural_liq', label: '+LIQ' },
];
const VP_LOOKBACK_OPTIONS: readonly { value: VpLookback; label: string }[] = [
  { value: 'SESSION', label: 'SESSION' },
  { value: '30M', label: '30M' },
  { value: '1H', label: '1H' },
  { value: '4H', label: '4H' },
  { value: '8H', label: '8H' },
  { value: '24H', label: '24H' },
  { value: '72H', label: '72H' },
  { value: 'VISIBLE', label: 'VISIBLE' },
];

export interface OverlayPopoverProps {
  product: ProductId;
}

export function OverlayPopover({ product }: OverlayPopoverProps) {
  const settings = useOverlaySettingsStore((s) => s.byProduct[product] ?? OVERLAY_DEFAULTS);
  const set = useOverlaySettingsStore((s) => s.set);
  const setGear = useOverlaySettingsStore((s) => s.setGear);
  const floors = useOverlayFloors(product);
  // Read here and passed down, on the `floors` precedent: `renderGear` is a plain function
  // rather than a component, so a hook called inside it would be a hook in a branch.
  const vpFellBack = useVpFellBack(product);

  const [gearKey, setGearKey] = useState<GearKey | null>(null);
  const activeRow = ROWS.find((r) => r.gear === gearKey) ?? null;

  if (activeRow) {
    return (
      <div className="ov-pop">
        <button type="button" className="ov-back" onClick={() => setGearKey(null)}>
          <ChevronLeft size={14} strokeWidth={1.6} /> {activeRow.title}
        </button>
        {renderGear(activeRow.gear, settings, setGear, product, floors, vpFellBack)}
      </div>
    );
  }

  return (
    <div className="ov-pop">
      <h4>CHART OVERLAYS</h4>
      {ROWS.map((row) => {
        const id = `ov-${product}-${row.key}`;
        return (
          <div className="row" key={row.key}>
            <input
              type="checkbox"
              id={id}
              checked={settings[row.key]}
              onChange={(e) => set(product, { [row.key]: e.target.checked })}
            />
            <label htmlFor={id}>{row.label}</label>
            <button
              type="button"
              className="gear"
              aria-label={`${row.title} settings`}
              onClick={() => setGearKey(row.gear)}
            >
              <Settings2 size={12} strokeWidth={1.6} />
            </button>
          </div>
        );
      })}
    </div>
  );
}

function renderGear(
  gear: GearKey,
  s: ProductOverlaySettings,
  setGear: OverlaySettingsState['setGear'],
  product: ProductId,
  floors: Floors,
  vpFellBack: boolean,
) {
  switch (gear) {
    case 'keyLevelsGear':
      return (
        <>
          <GearLabel>LABEL DENSITY</GearLabel>
          <Seg
            ariaLabel="Label density"
            options={DENSITY_OPTIONS}
            value={s.keyLevelsGear.density}
            onChange={(v) => setGear(product, 'keyLevelsGear', { density: v })}
          />
          <Check
            id="klg-liq"
            label="Show liquidity zones"
            checked={s.keyLevelsGear.showLiquidity}
            onChange={(v) => setGear(product, 'keyLevelsGear', { showLiquidity: v })}
          />
          <Check
            id="klg-struct"
            label="Show structural levels"
            checked={s.keyLevelsGear.showStructural}
            onChange={(v) => setGear(product, 'keyLevelsGear', { showStructural: v })}
          />
          <GearLabel>VOLUME PROFILE LOOKBACK</GearLabel>
          <select
            className="ov-select"
            aria-label="Volume profile lookback"
            value={s.keyLevelsGear.vpLookback}
            onChange={(e) => setGear(product, 'keyLevelsGear', { vpLookback: e.target.value as VpLookback })}
          >
            {VP_LOOKBACK_OPTIONS.map((o) => (
              <option key={o.value} value={o.value}>
                {o.label}
              </option>
            ))}
          </select>
          {/* D265. The window asked for could not be built, so the session profile is on
              screen instead. Said here rather than on POC, VAH and VAL, which is where the
              ` · SESSION` label suffix used to say it: those are the same three prices
              either way, and this control is the one the trader can act on.
              D273 takes the review's M8 and rewords it. The old sentence read "no loaded
              bars in this window", which names the one branch of four that essentially
              cannot fire: `since = newest - N`, so the newest bar always passes and an
              empty window needs an empty buffer outright. The branch that fires in the
              field is a null `computeClientVp`, whose dominant cause is a null
              `vpBinWidth`: bars on screen, grid step not yet arrived. So the trader read
              "no loaded bars" while looking at bars. This wording is true on all four. */}
          {vpFellBack && (
            <div className="ov-note" data-testid="vp-lookback-fallback">
              Showing the session profile; this window could not be built.
            </div>
          )}
          <Check
            id="klg-vp-band"
            label="Show volume + delta profile"
            checked={s.keyLevelsGear.vpProfileBand ?? true}
            onChange={(v) => setGear(product, 'keyLevelsGear', { vpProfileBand: v })}
          />
          <Check
            id="klg-vp-tags"
            label="Name POC, VAH and VAL in the band"
            checked={s.keyLevelsGear.vpTags ?? true}
            onChange={(v) => setGear(product, 'keyLevelsGear', { vpTags: v })}
          />
          <GearLabel>SESSION HISTORY</GearLabel>
          <Seg
            ariaLabel="Session history layer"
            options={HISTORY_OPTIONS}
            value={s.keyLevelsGear.history ?? 'structural_liq'}
            onChange={(v) => setGear(product, 'keyLevelsGear', { history: v })}
          />
          {/* DE-42. These gate the gutter chip alone, so the line keeps drawing; that is
              what makes them a different control from the two "Show" boxes above. */}
          <GearLabel>LABEL COLUMN</GearLabel>
          <Check
            id="klg-lbl-struct"
            label="Structural levels"
            checked={s.keyLevelsGear.labelStructural}
            onChange={(v) => setGear(product, 'keyLevelsGear', { labelStructural: v })}
          />
          <Check
            id="klg-lbl-liq"
            label="Liquidity zones"
            checked={s.keyLevelsGear.labelLiquidity}
            onChange={(v) => setGear(product, 'keyLevelsGear', { labelLiquidity: v })}
          />
          <Check
            id="klg-lbl-resting"
            label="Resting-order suffix"
            checked={s.keyLevelsGear.labelResting}
            onChange={(v) => setGear(product, 'keyLevelsGear', { labelResting: v })}
          />
          <Check
            id="klg-lbl-naked"
            label="Naked-level suffix"
            checked={s.keyLevelsGear.labelNaked}
            onChange={(v) => setGear(product, 'keyLevelsGear', { labelNaked: v })}
          />
        </>
      );
    case 'cobGear':
      return (
        <>
          <NumberField
            label="Min block size"
            value={s.cobGear.minBlockSize}
            onChange={(v) => setGear(product, 'cobGear', { minBlockSize: v })}
            floor={floors?.cobBlock}
          />
          <NumberField
            label="Dedup ε (ticks)"
            value={s.cobGear.dedupEpsilonTicks}
            onChange={(v) => setGear(product, 'cobGear', { dedupEpsilonTicks: v })}
          />
        </>
      );
    case 'largeTradesGear':
      return (
        <>
          {/* No `floor` here, and its absence is D383 rather than an omission. #144 put one
              on this field because a value under `threshold_contracts` excluded nothing:
              the chart held only prints that had already cleared the alert gate. It now
              fetches the raw tape down to whatever this says, so a value below the gate is
              exactly where the control does its work, and the hint would report the feature
              as broken. The COB field above keeps its floor: `block_min_size` is still a
              hard backend filter with no history domain behind it. */}
          <NumberField
            label="Min print size"
            value={s.largeTradesGear.minPrintSize}
            onChange={(v) => setGear(product, 'largeTradesGear', { minPrintSize: v })}
          />
          <GearLabel>SIZE MODE</GearLabel>
          <Seg
            ariaLabel="Large-trade size mode"
            options={SIZE_MODE_OPTIONS}
            value={s.largeTradesGear.sizeMode}
            onChange={(v) => setGear(product, 'largeTradesGear', { sizeMode: v })}
          />
          <NumberField
            label="Static size (px)"
            value={s.largeTradesGear.staticPx}
            onChange={(v) => setGear(product, 'largeTradesGear', { staticPx: v })}
          />
          <Check
            id="ltg-ft"
            label="Follow-through stars"
            checked={s.largeTradesGear.ftBadges}
            onChange={(v) => setGear(product, 'largeTradesGear', { ftBadges: v })}
          />
        </>
      );
    case 'stackPullGear':
      return (
        <>
          <NumberField
            label="Lookback (min)"
            value={s.stackPullGear.lookbackMin}
            onChange={(v) => setGear(product, 'stackPullGear', { lookbackMin: v })}
          />
          <NumberField
            label="Max marks"
            value={s.stackPullGear.maxMarks}
            onChange={(v) => setGear(product, 'stackPullGear', { maxMarks: v })}
          />
          <NumberField
            label="Min size"
            value={s.stackPullGear.minSize ?? 0}
            onChange={(v) => setGear(product, 'stackPullGear', { minSize: v })}
          />
          <Check
            id="spg-akl"
            label="At key level only"
            checked={s.stackPullGear.atKeyLevelOnly}
            onChange={(v) => setGear(product, 'stackPullGear', { atKeyLevelOnly: v })}
          />
        </>
      );
    case 'gexGear':
      return (
        <>
          <GearLabel>DTE SCOPE</GearLabel>
          <select
            className="ov-select"
            aria-label="GEX DTE scope"
            value={s.gexGear.dte}
            onChange={(e) => setGear(product, 'gexGear', { dte: e.target.value as GexDte })}
          >
            {GEX_DTE_OPTIONS.map((o) => (
              <option key={o.value} value={o.value}>
                {o.label}
              </option>
            ))}
          </select>
          <Check
            id="gexg-zg"
            label="Show zero-gamma"
            checked={s.gexGear.showZeroGamma}
            onChange={(v) => setGear(product, 'gexGear', { showZeroGamma: v })}
          />
          {/* DE-42, chip only. "Walls" covers the top-5 field strikes: one gutter family. */}
          <GearLabel>LABEL COLUMN</GearLabel>
          <Check
            id="gexg-lbl-walls"
            label="Walls and field strikes"
            checked={s.gexGear.labelWalls}
            onChange={(v) => setGear(product, 'gexGear', { labelWalls: v })}
          />
          <Check
            id="gexg-lbl-zg"
            label="Zero-gamma"
            checked={s.gexGear.labelZeroGamma}
            onChange={(v) => setGear(product, 'gexGear', { labelZeroGamma: v })}
          />
        </>
      );
    case 'sessionsGear':
      return (
        <>
          {SESSION_ORDER.map((name) => (
            <Check
              key={name}
              id={`sessg-${name}`}
              label={SESSION_LABELS[name]}
              checked={s.sessionsGear[name]}
              onChange={(v) => setGear(product, 'sessionsGear', { [name]: v })}
            />
          ))}
        </>
      );
    case 'pinsGear':
      return (
        <>
          <Check
            id="ping-abs"
            label="Absorption"
            checked={s.pinsGear.absorption}
            onChange={(v) => setGear(product, 'pinsGear', { absorption: v })}
          />
          <Check
            id="ping-swp"
            label="Sweeps"
            checked={s.pinsGear.sweeps}
            onChange={(v) => setGear(product, 'pinsGear', { sweeps: v })}
          />
          <Check
            id="ping-rea"
            label="Reactions"
            checked={s.pinsGear.reactions}
            onChange={(v) => setGear(product, 'pinsGear', { reactions: v })}
          />
          <Check
            id="ping-sig"
            label="Signals"
            checked={s.pinsGear.signals}
            onChange={(v) => setGear(product, 'pinsGear', { signals: v })}
          />
          {/* One switch, two surfaces: the same key gates the signal list's bias rows,
              so a trader can never be shown bias on one surface and not the other. */}
          <Check
            id="ping-bias"
            label="Bias"
            checked={s.pinsGear.bias}
            onChange={(v) => setGear(product, 'pinsGear', { bias: v })}
          />
          {/* Last, because it is the only pin drawn at a TIME rather than at a price:
              the news marks sit in the axis band, not in the chart body. */}
          <Check
            id="ping-nws"
            label="News"
            checked={s.pinsGear.news}
            onChange={(v) => setGear(product, 'pinsGear', { news: v })}
          />
          <GearLabel>SIZE MODE</GearLabel>
          <Seg
            ariaLabel="Pin size mode"
            options={SIZE_MODE_OPTIONS}
            value={s.pinsGear.sizeMode}
            onChange={(v) => setGear(product, 'pinsGear', { sizeMode: v })}
          />
        </>
      );
    default:
      return null;
  }
}

function GearLabel({ children }: { children: React.ReactNode }) {
  return <h4>{children}</h4>;
}

function Check({
  id,
  label,
  checked,
  onChange,
}: {
  id: string;
  label: string;
  checked: boolean;
  onChange: (v: boolean) => void;
}) {
  return (
    <div className="row">
      <input type="checkbox" id={id} checked={checked} onChange={(e) => onChange(e.target.checked)} />
      <label htmlFor={id}>{label}</label>
    </div>
  );
}

/**
 * `floor` (#144) is the backend's own minimum for the quantity this field filters, as
 * OBSERVED on the wire — undefined until a frame has carried one, and never a frontend
 * constant. Note it sits OUTSIDE the `<label>`: inside, it would join the field's
 * accessible name.
 *
 * `min` stays 0 rather than clamping to the floor, because 0 is the OFF sentinel.
 */
function NumberField({
  label,
  value,
  onChange,
  floor,
}: {
  label: string;
  value: number;
  onChange: (v: number) => void;
  floor?: number;
}) {
  const inert = isInertFloor(value, floor);
  return (
    <>
      <label className="ov-field">
        <span>{label}</span>
        <input
          type="number"
          min={0}
          value={value}
          onChange={(e) => onChange(Math.max(0, Number(e.target.value) || 0))}
        />
      </label>
      {floor === undefined ? null : (
        <p className={inert ? 'ov-floor warn' : 'ov-floor'}>
          {inert ? `No effect below the ${floor} feed floor` : `Feed floor: ${floor}`}
        </p>
      )}
    </>
  );
}
