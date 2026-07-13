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
