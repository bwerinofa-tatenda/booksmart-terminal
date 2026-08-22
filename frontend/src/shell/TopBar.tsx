import { useRef, useState } from 'react';
import { Moon, Sun } from 'lucide-react';
import { useProduct } from '../products/productContext';
import { useTheme } from '../theme/theme';
import { Clocks } from './Clocks';
import { HedgingStrip } from './HedgingStrip';
import { ProductSwitcher } from './ProductSwitcher';
import { SettingsPopover } from './SettingsPopover';
import { StatusDot } from './StatusDot';

/**
 * Top bar (§1 D6): brand · product switcher · hedging-pressure strip · feed dot ·
 * NY/CAT clocks · theme toggle · settings. Transcribed geometry (mockup #topbar).
 *
 * The S43 restored-state pill ("NOT LIVE · AS OF …") was mounted here and was
 * REMOVED at the operator's instruction 2026-07-27, on two grounds:
 *
 * 1. It broke the bar. Every segment is `flex:0 0 auto` except `.hedging`, so the
 *    pill's width came wholly out of the hedging strip; with `min-width:0` that
 *    shrank below its content and the minis painted over the right cluster. The
 *    2026-07-26 narrowing (0ad9f6d, feed names dropped for date-only) reduced the
 *    overlap without removing it.
 * 2. It could not tell a stale screen from a quiet one. `store/staleness` clears a
 *    type only when a LIVE frame of that same type arrives, and VOLUME_PROFILE
 *    publishes once a day at 21:00 UTC — so any restart left the pill standing for
 *    the rest of the session over an otherwise entirely live screen.
 *
 * The store itself is untouched and still fed on the frame path; PeekDock reads it
 * for the peer product. Restoring a restored-state indicator here needs a liveness
 * rule that tolerates low-cadence types, not a remount.
 */
export function TopBar() {
  const { active } = useProduct();
  const { effective, setTheme } = useTheme();
  const [settingsOpen, setSettingsOpen] = useState(false);
  const settingsBtn = useRef<HTMLButtonElement>(null);

  return (
    <div className="topbar">
      <div className="tb-seg brand">
        <div className="bx" />
        BOOKSMART <em>TERMINAL</em>
      </div>
      <div className="tb-seg">
        <ProductSwitcher />
      </div>
      {/* key by active product so the strip remounts fresh on switch (no stale bucket) */}
      <HedgingStrip key={active} />
      <div className="tb-seg tb-right">
        <StatusDot />
        <Clocks />
        <button
          type="button"
          className="iconbtn"
          title="Toggle theme"
          aria-label="Toggle theme"
          onClick={() => setTheme(effective === 'dark' ? 'light' : 'dark')}
        >
          {effective === 'dark' ? (
            <Sun size={15} strokeWidth={1.6} aria-hidden="true" />
          ) : (
            <Moon size={15} strokeWidth={1.6} aria-hidden="true" />
          )}
        </button>
        <button
          ref={settingsBtn}
          type="button"
          className="iconbtn"
          title="Settings"
          aria-label="Settings"
          aria-haspopup="dialog"
          aria-expanded={settingsOpen}
          onClick={() => setSettingsOpen((v) => !v)}
        >
          <GearIcon size={15} />
        </button>
      </div>
      <SettingsPopover
        open={settingsOpen}
        onClose={() => setSettingsOpen(false)}
        anchorRef={settingsBtn}
      />
    </div>
  );
}

/** The operator's gear (2026-08-22): squared teeth, an inner ring and a centre
 *  circle. Neither lucide glyph matches — `Settings` lacks the ring, `Cog` adds
 *  spokes — so this is a local SVG on the same stroke conventions as the lucide
 *  icons beside it. */
function GearIcon({ size = 15 }: { size?: number }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth={1.6}
      strokeLinejoin="round"
      aria-hidden="true"
    >
      <path d="M10.87 4.89 L10.40 1.93 L13.60 1.93 L13.13 4.89 L16.23 6.18 L18.00 3.75 L20.25 6.00 L17.82 7.77 L19.11 10.87 L22.07 10.40 L22.07 13.60 L19.11 13.13 L17.82 16.23 L20.25 18.00 L18.00 20.25 L16.23 17.82 L13.13 19.11 L13.60 22.07 L10.40 22.07 L10.87 19.11 L7.77 17.82 L6.00 20.25 L3.75 18.00 L6.18 16.23 L4.89 13.13 L1.93 13.60 L1.93 10.40 L4.89 10.87 L6.18 7.77 L3.75 6.00 L6.00 3.75 L7.77 6.18 Z" />
      <circle cx="12" cy="12" r="4.6" />
      <circle cx="12" cy="12" r="1.8" />
    </svg>
  );
}
