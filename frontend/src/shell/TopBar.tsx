import { useRef, useState } from 'react';
import { Moon, Settings2, Sun } from 'lucide-react';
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
          <Settings2 size={15} strokeWidth={1.6} aria-hidden="true" />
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
