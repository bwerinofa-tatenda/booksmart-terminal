import { useRef, useState } from 'react';
import { Settings2 } from 'lucide-react';
import { useTheme } from '../theme/theme';
import { Badge } from './Badge';
import { Chip } from './Chip';
import { DataTable } from './DataTable';
import { EmptyState } from './EmptyState';
import { ModuleCard } from './ModuleCard';
import { Popover } from './Popover';
import { RangePicker, type TimeContext } from './RangePicker';
import { Seg } from './Seg';
import { SummaryStrip } from './SummaryStrip';
import { useToast } from './toastContext';
import { DepthBar } from './micro/DepthBar';
import { Gauge } from './micro/Gauge';
import { Histogram } from './micro/Histogram';
import { LadderBars } from './micro/LadderBars';
import { Sparkline } from './micro/Sparkline';
import './KitchenSink.css';

/* Deterministic demo series (mulberry32, mockup's PRNG). */
function mulberry32(a: number): () => number {
  return () => {
    a |= 0;
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function walk(seed: number, n: number, bias: number): number[] {
  const rnd = mulberry32(seed);
  let v = 0;
  const pts: number[] = [];
  for (let i = 0; i < n; i++) {
    v += (rnd() - 0.5 + bias) * 10;
    pts.push(v);
  }
  return pts;
}

const SPARK_UP = walk(91, 60, 0.09);
const SPARK_DN = walk(55, 60, -0.08);

const VP_BINS = (() => {
  const rnd = mulberry32(7);
  const bins: { price: number; volume: number }[] = [];
  for (let i = 0; i < 24; i++) {
    const price = 4196 - i;
    const center = Math.exp(-((i - 11) ** 2) / 34);
    bins.push({ price, volume: Math.round(200 + center * 1400 + rnd() * 160) });
  }
  return bins;
})();

const GEX_ROWS = [
  { strike: 4230, value: 1.6 },
  { strike: 4220, value: 2.1 },
  { strike: 4210, value: 1.1 },
  { strike: 4200, value: 0.7 },
  { strike: 4190, value: 0.2 },
  { strike: 4180, value: -0.4 },
  { strike: 4170, value: -0.9 },
  { strike: 4165, value: -1.4 },
  { strike: 4150, value: -0.8 },
  { strike: 4140, value: -0.3 },
] as const;

const DELTA_COLUMNS = [
  { key: 'tf', label: 'TF' },
  { key: 'delta', label: 'Δ' },
  { key: 'rate', label: 'RATE/M' },
  { key: 'ret', label: 'RET PTS' },
  { key: 'fill', label: 'FILL' },
  { key: 'axisr', label: 'AXIS R' },
] as const;

const DELTA_ROWS = [
  { tf: '5m', delta: <span className="up">+312</span>, rate: '+62', ret: <span className="up">+1.2</span>, fill: '100%', axisr: <span className="up vd">✓ REWARDED</span> },
  { tf: '30m', delta: <span className="up">+1,240</span>, rate: '+41', ret: <span className="up">+4.0</span>, fill: '100%', axisr: <span className="up vd">✓ REWARDED</span> },
  { tf: '1h', delta: <span className="dn">−210</span>, rate: '−4', ret: <span className="up">+0.8</span>, fill: '100%', axisr: <span className="dn vd">✗ UNREW (SELL)</span> },
  { tf: '8h', delta: <span className="up">+3,480</span>, rate: '+7', ret: <span className="up">+11.9</span>, fill: '87%', axisr: <span className="up vd">✓ REWARDED</span> },
];

const THEME_OPTIONS = [
  { value: 'dark', label: 'DARK' },
  { value: 'light', label: 'LIGHT' },
  { value: 'system', label: 'SYSTEM' },
] as const;

const ACCENTS = ['gold', 'ice', 'violet', 'slate', 'green'] as const;

const UPDOWN_OPTIONS = [
  { value: 'classic', label: 'GREEN / RED' },
  { value: 'cb', label: 'CB-SAFE BLUE / ORANGE' },
] as const;

const CHTEXT_OPTIONS = [
  { value: 'xs', label: 'XS' },
  { value: 's', label: 'S' },
  { value: 'm', label: 'M' },
  { value: 'l', label: 'L' },
  { value: 'xl', label: 'XL' },
] as const;

/** Dev-only route `/dev/kitchen-sink` (§3.3): every component variant on one page.
 *  The headless gate screenshots it in both themes. */
export function KitchenSink() {
  const theme = useTheme();
  const toast = useToast();
  const popAnchor = useRef<HTMLButtonElement>(null);
  const [popOpen, setPopOpen] = useState(false);
  const [segDemo, setSegDemo] = useState<'zoom' | 'pan' | 'off'>('zoom');
  const [rangeA, setRangeA] = useState<TimeContext>({ mode: 'LIVE' });
  const [rangeB, setRangeB] = useState<TimeContext>({ mode: 'LIVE' });

  return (
    <section className="page">
      <div className="dash">
        <SummaryStrip title="KITCHEN SINK" note="dev-only route">
          <Chip k="Δ" goto="m-ks-table">
            +1.24k <b className="up vd">✓R</b>
          </Chip>
          <Chip k="SVI">
            TRENDING<span className="up">↑</span> 0.31
          </Chip>
          <Chip k="BOOK">58/42 STACKING</Chip>
          <Chip>static chip</Chip>
        </SummaryStrip>
        <div className="grid">
          <ModuleCard title="THEME CONTROLS" moduleId="ks-theme" span={12}>
            <div className="sink-row">
              <span className="sink-lab">THEME</span>
              <Seg ariaLabel="Theme" options={THEME_OPTIONS} value={theme.theme} onChange={theme.setTheme} />
              <span className="low num">effective: {theme.effective}</span>
            </div>
            <div className="sink-row">
              <span className="sink-lab">ACCENT</span>
              <div className="swatches">
                {ACCENTS.map((a) => (
                  <button
                    key={a}
                    type="button"
                    className={`sw ${a}`}
                    title={a}
                    aria-pressed={theme.accent === a}
                    onClick={() => {
                      theme.setAccent(a);
                    }}
                  />
                ))}
              </div>
            </div>
            <div className="sink-row">
              <span className="sink-lab">UP / DOWN</span>
              <Seg ariaLabel="Up/down palette" options={UPDOWN_OPTIONS} value={theme.updown} onChange={theme.setUpdown} />
            </div>
            <div className="sink-row">
              <span className="sink-lab">CHART TEXT</span>
              <Seg ariaLabel="Chart text size" options={CHTEXT_OPTIONS} value={theme.chtext} onChange={theme.setChtext} />
            </div>
          </ModuleCard>

          <ModuleCard title="CHIPS + BADGES" moduleId="ks-chips" badge={<Badge variant="bull">BUYERS PAYING</Badge>} span={6}>
            <div className="sink-row">
              <span className="sink-lab">CHIP</span>
              <Chip k="Δ">+1.24k</Chip>
              <Chip k="REGIME">
                5m · <span className="up">DRIFT_UP</span> · ELEVATED
              </Chip>
              <Chip
                onClick={() => {
                  toast('Chip clicked');
                }}
              >
                clickable
              </Chip>
            </div>
            <div className="sink-row">
              <span className="sink-lab">BADGE</span>
              <Badge variant="bull">BULLISH</Badge>
              <Badge variant="bear">BEARISH</Badge>
              <Badge>NEUTRAL</Badge>
              <Badge variant="neut" className="num">
                RANGE 0.71
              </Badge>
            </div>
          </ModuleCard>

          <ModuleCard title="SEG · POPOVER · TOAST" moduleId="ks-controls" span={6}>
            <div className="sink-row">
              <span className="sink-lab">SEG</span>
              <Seg
                ariaLabel="Scroll wheel mode"
                options={[
                  { value: 'zoom', label: 'ZOOM' },
                  { value: 'pan', label: 'PAN TIME' },
                  { value: 'off', label: 'OFF', disabled: true, title: 'disabled variant' },
                ]}
                value={segDemo}
                onChange={setSegDemo}
              />
            </div>
            <div className="sink-row">
              <span className="sink-lab">POPOVER</span>
              <button
                ref={popAnchor}
                type="button"
                className="chip num"
                onClick={() => {
                  setPopOpen((v) => !v);
                }}
              >
                <Settings2 size={12} strokeWidth={1.6} /> OVERLAYS
              </button>
              <Popover open={popOpen} onClose={() => { setPopOpen(false); }} anchorRef={popAnchor} title="CHART OVERLAYS">
                <div className="row">
                  <input type="checkbox" id="ks-ov-kl" defaultChecked />
                  <label htmlFor="ks-ov-kl">Key levels + descriptions</label>
                </div>
                <div className="row">
                  <input type="checkbox" id="ks-ov-cob" defaultChecked />
                  <label htmlFor="ks-ov-cob">High resting orders (COB)</label>
                </div>
                <div className="row">
                  <input type="checkbox" id="ks-ov-pins" />
                  <label htmlFor="ks-ov-pins">Event + signal pins</label>
                </div>
                <hr />
                <button
                  type="button"
                  className="chip num"
                  onClick={() => {
                    setPopOpen(false);
                  }}
                >
                  CLOSE
                </button>
              </Popover>
            </div>
            <div className="sink-row">
              <span className="sink-lab">TOAST</span>
              <Chip
                onClick={() => {
                  toast('Peek hidden — re-enable in Settings');
                }}
              >
                show toast
              </Chip>
            </div>
          </ModuleCard>

          <ModuleCard title="DATA TABLE" moduleId="ks-table" badge={<Badge variant="bull">BUYERS PAYING</Badge>} detailTo="/gc/flow" span={7}>
            <DataTable columns={DELTA_COLUMNS} rows={DELTA_ROWS} rowKey={(r) => String(r.tf)} />
          </ModuleCard>

          <ModuleCard title="EMPTY STATE" moduleId="ks-empty" span={5}>
            <EmptyState
              icon={<Settings2 size={15} strokeWidth={1.6} />}
              title="AWAITING DATA"
              description="Planned modules render here once their feeds arrive."
              chips={['GEX ladder', 'Hedging detail', 'UOA feed']}
              note="EMPTYSTATE VARIANT — DISABLED PRODUCT / NO DATA"
            />
          </ModuleCard>

          <ModuleCard title="RANGE PICKER" moduleId="ks-range" span={12}>
            <div className="sink-row">
              <span className="sink-lab">UNLIMITED</span>
              <RangePicker value={rangeA} onChange={setRangeA} />
            </div>
            <div className="sink-row">
              <span className="sink-lab">30D RETENTION</span>
              <RangePicker value={rangeB} onChange={setRangeB} maxDays={30} />
            </div>
          </ModuleCard>

          <ModuleCard title="SPARKLINE" moduleId="ks-spark" badge={<Badge variant="bull" className="num">+3.2k</Badge>} span={6}>
            <Sparkline data={SPARK_UP} />
            <div style={{ height: 8 }} />
            <Sparkline data={SPARK_DN} />
            <div style={{ height: 8 }} />
            <Sparkline data={SPARK_UP} color="accent" height={30} />
          </ModuleCard>

          <ModuleCard title="GAUGE + DEPTH BAR" moduleId="ks-gauge" span={6}>
            <Gauge label="PRESSURE · SHORT" valueLabel="+0.31" value={0.65} />
            <div style={{ height: 7 }} />
            <Gauge label="PRESSURE · LONG" valueLabel="−0.24" value={0.38} color="bear" />
            <div style={{ height: 7 }} />
            <Gauge label="BUCKET FILL" valueLabel="412 / 500" value={0.82} color="accent" />
            <div style={{ height: 12 }} />
            <DepthBar bidPct={58} bidLabel="BID 58% · 12.4k" askLabel="9.0k · 42% ASK" />
          </ModuleCard>

          <ModuleCard title="HISTOGRAM · VOLUME PROFILE" moduleId="ks-vp" span={6}>
            <Histogram bins={VP_BINS} poc={4185} vah={4191} val={4179} height={190} />
          </ModuleCard>

          <ModuleCard title="LADDER BARS · GEX" moduleId="ks-gex" span={6}>
            <LadderBars rows={GEX_ROWS} callWall={4220} putWall={4165} zeroGamma={4186} height={190} />
          </ModuleCard>
        </div>
      </div>
    </section>
  );
}
