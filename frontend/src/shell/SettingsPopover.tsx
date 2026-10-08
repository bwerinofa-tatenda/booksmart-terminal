import { type RefObject } from 'react';
import { useNavigate } from 'react-router';
import { Popover } from '../components/Popover';
import { Seg } from '../components/Seg';
import { accentSwatch, useTheme } from '../theme/theme';
import { usePeekStore } from '../store/peek';
import { useProduct } from '../products/productContext';
import type { Accent } from '../store/theme';

/** Accent swatches — painted through accentSwatch(), not a literal, so the button
 *  shows the colour the app will actually apply in this theme and scheme. */
const ACCENTS: { id: Accent; label: string }[] = [
  { id: 'gold', label: 'Gold' },
  { id: 'ice', label: 'Ice' },
  { id: 'violet', label: 'Violet' },
  { id: 'slate', label: 'Slate' },
  { id: 'green', label: 'Green' },
];

/**
 * Quick-settings popover (§5 P3): theme / chart text / accent / product tint /
 * up-down / peek.
 * Anchored to the top-bar settings button via the P0 Popover (portal, outside-click,
 * focus-trapped). Deeper settings live on the Settings PAGE (D18).
 */
export function SettingsPopover({
  open,
  onClose,
  anchorRef,
}: {
  open: boolean;
  onClose: () => void;
  anchorRef: RefObject<HTMLElement | null>;
}) {
  const {
    effective,
    scheme,
    accent,
    tint,
    updown,
    chtext,
    setTheme,
    setScheme,
    setAccent,
    setTint,
    setUpdown,
    setChtext,
  } = useTheme();
  const { show, position, setShow, setPosition } = usePeekStore();
  const navigate = useNavigate();
  const { active } = useProduct();

  return (
    <Popover open={open} onClose={onClose} anchorRef={anchorRef} align="end">
      <h4>APPEARANCE</h4>
      <Seg
        ariaLabel="Theme"
        value={effective}
        onChange={setTheme}
        options={[
          { value: 'dark', label: 'DARK' },
          { value: 'light', label: 'LIGHT' },
        ]}
      />
      {/* Scheme is a second axis, not a third theme — each scheme has a dark and a
          light variant, so this composes with the switch above (operator 2026-07-28). */}
      <Seg
        ariaLabel="Color scheme"
        value={scheme}
        onChange={setScheme}
        options={[
          { value: 'house', label: 'HOUSE' },
          { value: 'custom', label: 'CUSTOM' },
        ]}
      />
      <hr />
      {/* Moved from the chart OVERLAYS popover 2026-08-22 — chtext is app-wide
          (one theme-store value), so it belongs with the other appearance axes. */}
      <h4>CHART TEXT</h4>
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
      <hr />
      <h4>ACCENT</h4>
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
      <div className="row" style={{ marginTop: 6 }}>
        <input
          type="checkbox"
          id="set-tint"
          checked={tint}
          onChange={(e) => setTint(e.target.checked)}
        />
        <label htmlFor="set-tint">
          Product tint <span className="low">(accent follows GC/ES/NQ)</span>
        </label>
      </div>
      <hr />
      <h4>UP / DOWN COLORS</h4>
      {/* Labels and caption match the Settings PAGE exactly — same option, same
          name on both surfaces. See SettingsPage.tsx for why CB-SAFE moved out. */}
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
      <div className="seg-note">BLUE / ORANGE is colour-blind safe</div>
      <hr />
      <h4>PEEK PANEL (ES / NQ)</h4>
      <div className="row">
        <input
          type="checkbox"
          id="set-pk-show"
          checked={show}
          onChange={(e) => setShow(e.target.checked)}
        />
        <label htmlFor="set-pk-show">Show sibling peek</label>
      </div>
      <Seg
        ariaLabel="Peek position"
        value={position}
        onChange={setPosition}
        options={[
          { value: 'bottom', label: 'BOTTOM' },
          { value: 'top', label: 'TOP' },
        ]}
      />
      <hr />
      <div className="row">
        <button
          type="button"
          title="Open the full settings page"
          onClick={() => {
            onClose();
            navigate(`/${active}/settings`);
          }}
        >
          ALL SETTINGS
        </button>
      </div>
    </Popover>
  );
}
