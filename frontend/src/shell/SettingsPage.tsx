import { useEffect, useState } from 'react';
import { Seg } from '../components/Seg';
import { useDataSource } from '../app/dataSourceContext';
import { useToast } from '../components/toastContext';
import { clearSession } from '../services/auth/session';
import { NotificationsCard } from '../features/notify/NotificationsCard';
import { ChimeCard } from '../features/chime/ChimeCard';
import { useProduct } from '../products/productContext';
import { PRODUCTS } from '../products/registry';
import { useAuthStore } from '../store/auth';
import { CHART_DEFAULTS, useChartSettingsStore } from '../store/chartSettings';
import { useConnectionStore } from '../store/connection';
import { usePeekStore } from '../store/peek';
import { type Accent } from '../store/theme';
import { useUiStore } from '../store/ui';
import { accentSwatch, useTheme } from '../theme/theme';
import type { UiScalePct } from '../types/settings';
import './settings.css';

/** Painted through accentSwatch(), not a literal — see the popover's copy. */
const ACCENTS: { id: Accent; label: string }[] = [
  { id: 'gold', label: 'Gold' },
  { id: 'ice', label: 'Ice' },
  { id: 'violet', label: 'Violet' },
  { id: 'slate', label: 'Slate' },
  { id: 'green', label: 'Green' },
];

/**
 * Settings page (D18): route `/{product}/settings`. Single column of stacked mod
 * cards — APPEARANCE / CHART DEFAULTS / PEEK / NOTIFICATIONS / SESSION / DIAGNOSTICS. Writes the
 * SAME persisted slices the popover + toolbar use.
 */
export function SettingsPage() {
  const { active } = useProduct();
  const ds = useDataSource();
  const toast = useToast();

  const {
    effective,
    scheme,
    accent,
    tint,
    updown,
    setTheme,
    setScheme,
    setAccent,
    setTint,
    setUpdown,
    chtext,
    setChtext,
  } = useTheme();
  const uiScalePct = useUiStore((s) => s.uiScalePct);
  const setUiScale = useUiStore((s) => s.setUiScale);
  const { show, position, setShow, setPosition } = usePeekStore();
  const chart = useChartSettingsStore((s) => s.byProduct[active] ?? CHART_DEFAULTS);
  const setChart = useChartSettingsStore((s) => s.set);

  const token = useAuthStore((s) => s.token);
  const expiresAt = useAuthStore((s) => s.expiresAt);
  const connections = useConnectionStore((s) => s.byProduct);

  const [hello, setHello] = useState('—');
  useEffect(() => {
    let cancelled = false;
    void ds
      .request(active, 'get_hello')
      .then((r) => {
        if (!cancelled) setHello(JSON.stringify(r, null, 2));
      })
      .catch(() => undefined);
    return () => {
      cancelled = true;
    };
  }, [ds, active]);

  const ttlText =
    token && expiresAt
      ? `expires ${new Date(expiresAt).toLocaleString('en-GB', { hour12: false })}`
      : 'No active session (mock/dev)';

  return (
    <section className="page">
      <div className="dash">
        <div className="settings-page">
          <h2>SETTINGS · {active.toUpperCase()}</h2>

          {/* APPEARANCE */}
          <div className="mod">
            <header>
              <span className="t">APPEARANCE</span>
            </header>
            <div className="body">
              <div className="set-field">
                <span className="set-lab">THEME</span>
                <Seg
                  ariaLabel="Theme"
                  value={effective}
                  onChange={setTheme}
                  options={[
                    { value: 'dark', label: 'DARK' },
                    { value: 'light', label: 'LIGHT' },
                  ]}
                />
              </div>
              <div className="set-field">
                <span className="set-lab">SCHEME</span>
                {/* Orthogonal to THEME: each scheme carries its own dark and light
                    variant, so the two controls compose (operator 2026-07-28). */}
                <Seg
                  ariaLabel="Color scheme"
                  value={scheme}
                  onChange={setScheme}
                  options={[
                    { value: 'house', label: 'HOUSE' },
                    { value: 'custom', label: 'CUSTOM' },
                  ]}
                />
              </div>
              <div className="set-field">
                <span className="set-lab">ACCENT</span>
                <div className="swatches">
                  {ACCENTS.map((a) => (
                    <button
                      key={a.id}
                      type="button"
                      className="sw"
                      aria-pressed={!tint && accent === a.id}
                      title={a.label}
                      style={{ background: accentSwatch(a.id) }}
                      onClick={() => {
                        setTint(false);
                        setAccent(a.id);
                      }}
                    />
                  ))}
                </div>
                <div className="set-row" style={{ marginTop: 6 }}>
                  <input
                    type="checkbox"
                    id="sp-tint"
                    checked={tint}
                    onChange={(e) => setTint(e.target.checked)}
                  />
                  <label htmlFor="sp-tint">
                    Product tint <span className="low">(accent follows GC/ES/NQ)</span>
                  </label>
                </div>
              </div>
              <div className="set-field">
                <span className="set-lab">UP / DOWN COLORS</span>
                {/* The CB-SAFE prefix moved into the caption below when the third
                    option landed: it made that button nearly twice its neighbours
                    (85/148/79px measured) and the popover 51px wider. */}
                <Seg
                  ariaLabel="Up/down palette"
                  value={updown}
                  onChange={setUpdown}
                  options={[
                    { value: 'classic', label: 'GREEN / RED' },
                    { value: 'cb', label: 'BLUE / ORANGE' },
                    { value: 'bluered', label: 'BLUE / RED' },
                  ]}
                />
                <span className="seg-note">BLUE / ORANGE is colour-blind safe</span>
              </div>
              <div className="set-field">
                <span className="set-lab">UI TEXT SCALE</span>
                <Seg
                  ariaLabel="UI text scale"
                  value={String(uiScalePct)}
                  onChange={(v) => setUiScale(Number(v) as UiScalePct)}
                  options={[
                    { value: '90', label: '90%' },
                    { value: '100', label: '100%' },
                    { value: '110', label: '110%' },
                  ]}
                />
              </div>
            </div>
          </div>

          {/* CHART DEFAULTS (active product) */}
          <div className="mod">
            <header>
              <span className="t">CHART DEFAULTS · {active.toUpperCase()}</span>
            </header>
            <div className="body">
              <div className="set-field">
                <span className="set-lab">TIMEFRAME</span>
                <Seg
                  ariaLabel="Default timeframe"
                  value={chart.timeframe}
                  onChange={(v) => setChart(active, { timeframe: v })}
                  options={[
                    { value: '5M', label: '5M' },
                    { value: '15M', label: '15M' },
                    { value: '1H', label: '1H' },
                    { value: '4H', label: '4H' },
                    { value: '1D', label: '1D' },
                  ]}
                />
              </div>
              <div className="set-field">
                <span className="set-lab">CHART TYPE</span>
                <Seg
                  ariaLabel="Chart type"
                  value={chart.type}
                  onChange={(v) => setChart(active, { type: v })}
                  options={[
                    { value: 'candles', label: 'CANDLES' },
                    { value: 'line', label: 'LINE' },
                  ]}
                />
              </div>
              <div className="set-field">
                <span className="set-lab">CURSOR</span>
                <Seg
                  ariaLabel="Cursor mode"
                  value={chart.cursor}
                  onChange={(v) => setChart(active, { cursor: v })}
                  options={[
                    { value: 'cross', label: 'CROSSHAIR' },
                    { value: 'pointer', label: 'POINTER' },
                  ]}
                />
              </div>
              <div className="set-field">
                <span className="set-lab">SCROLL WHEEL</span>
                <Seg
                  ariaLabel="Scroll wheel mode"
                  value={chart.wheel}
                  onChange={(v) => setChart(active, { wheel: v })}
                  options={[
                    { value: 'zoom', label: 'ZOOM' },
                    { value: 'pan', label: 'PAN TIME' },
                  ]}
                />
              </div>
              <div className="set-field">
                <span className="set-lab">CHART TEXT</span>
                <Seg
                  ariaLabel="Chart text size"
                  value={chtext}
                  onChange={setChtext}
                  options={[
                    { value: 'xs', label: 'XS' },
                    { value: 's', label: 'S' },
                    { value: 'm', label: 'M' },
                    { value: 'l', label: 'L' },
                    { value: 'xl', label: 'XL' },
                  ]}
                />
              </div>
            </div>
          </div>

          {/* PEEK */}
          <div className="mod">
            <header>
              <span className="t">PEEK (ES / NQ)</span>
            </header>
            <div className="body">
              <div className="set-row">
                <input
                  type="checkbox"
                  id="sp-pk-show"
                  checked={show}
                  onChange={(e) => setShow(e.target.checked)}
                />
                <label htmlFor="sp-pk-show">Show sibling peek</label>
              </div>
              <div className="set-field" style={{ marginTop: 10 }}>
                <span className="set-lab">POSITION</span>
                <Seg
                  ariaLabel="Peek position"
                  value={position}
                  onChange={setPosition}
                  options={[
                    { value: 'bottom', label: 'BOTTOM' },
                    { value: 'top', label: 'TOP' },
                  ]}
                />
              </div>
            </div>
          </div>

          <NotificationsCard />

          <ChimeCard />

          {/* SESSION */}
          <div className="mod">
            <header>
              <span className="t">SESSION</span>
            </header>
            <div className="body">
              <div className="set-kv">
                <span className="k">TOKEN TTL</span>
                <span>{ttlText}</span>
              </div>
              <button
                type="button"
                className="set-logout"
                style={{ marginTop: 10 }}
                onClick={() => {
                  clearSession();
                  toast('Logged out');
                }}
              >
                LOG OUT
              </button>
            </div>
          </div>

          {/* DIAGNOSTICS */}
          <div className="mod">
            <header>
              <span className="t">DIAGNOSTICS</span>
            </header>
            <div className="body set-diag">
              {PRODUCTS.map((p) => {
                const snap = connections[p.id];
                return (
                  <div className="set-kv" key={p.id}>
                    <span className="k">WS · {p.id.toUpperCase()}</span>
                    <span>{snap?.state ?? 'idle'}</span>
                  </div>
                );
              })}
              <div className="set-field" style={{ marginTop: 10 }}>
                <span className="set-lab">TOPICS · {active.toUpperCase()}</span>
                <div className="set-topics">
                  {(connections[active]?.topics ?? []).join(', ') || '—'}
                </div>
              </div>
              <div className="set-field" style={{ marginTop: 10 }}>
                <span className="set-lab">LAST HELLO</span>
                <pre>{hello}</pre>
              </div>
              <div className="set-kv" style={{ marginTop: 10 }}>
                <span className="k">APP VERSION</span>
                <span>{__APP_VERSION__}</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
