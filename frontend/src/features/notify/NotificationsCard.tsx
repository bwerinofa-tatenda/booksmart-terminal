import { useState } from 'react';
import { Seg } from '../../components/Seg';
import { useToast } from '../../components/toastContext';
import { PRODUCTS, isProductEnabled, type ProductId } from '../../products/registry';
import {
  NOTIFY_FRAMES,
  useNotificationsStore,
  type FocusMode,
  type GapS,
  type NewsImpact,
  type NewsLeadMin,
  type NotifyKind,
} from '../../store/notifications';
import { frameLabel } from '../intel/wording';
import { canDeliver, channelStatus, deliver, requestPermission, type ChannelStatus } from './channel';

const STATUS_LINE: Record<ChannelStatus, string> = {
  desktop: 'Delivered by the BookSmart desktop app.',
  granted: 'Delivered by this browser while the page is open.',
  default: 'This browser has not been asked for permission yet.',
  denied: 'This browser blocks notifications for this site. Allow them in the site settings.',
  unsupported: 'This browser has no notifications.',
};

const ORDER_FLOW: readonly { kind: NotifyKind; label: string }[] = [
  { kind: 'absorption', label: 'Absorption' },
  { kind: 'sweep', label: 'Sweep' },
  { kind: 'reaction', label: 'Level held or broken' },
  { kind: 'stackPull', label: 'Stacking or pulling at a key level' },
];

/** A whole number of contracts; an empty, negative or unreadable entry is no minimum. */
function minSize(text: string): number {
  const n = Number(text);
  return Number.isFinite(n) && n > 0 ? Math.floor(n) : 0;
}

function Switch({
  id,
  label,
  checked,
  disabled,
  onChange,
}: {
  id: string;
  label: string;
  checked: boolean;
  disabled?: boolean;
  onChange: (v: boolean) => void;
}) {
  return (
    <div className="set-row">
      <input
        type="checkbox"
        id={id}
        checked={checked}
        disabled={disabled}
        onChange={(e) => onChange(e.target.checked)}
      />
      <label htmlFor={id}>{label}</label>
    </div>
  );
}

/** The NOTIFICATIONS card of the settings page: every choice the notifier reads. */
export function NotificationsCard() {
  const settings = useNotificationsStore((s) => s.settings);
  const set = useNotificationsStore((s) => s.set);
  const toast = useToast();
  const [status, setStatus] = useState<ChannelStatus>(channelStatus);

  const off = !settings.enabled;
  const products = PRODUCTS.filter((p) => isProductEnabled(p.id));
  const locked = <T extends string>(options: readonly { value: T; label: string }[]) =>
    options.map((o) => ({ ...o, disabled: off }));

  const setKind = (kind: NotifyKind, on: boolean) => set({ kinds: { ...settings.kinds, [kind]: on } });
  const setProduct = (id: ProductId, on: boolean) => set({ products: { ...settings.products, [id]: on } });

  // On only where an alert can be shown: a browser that has not answered is asked first.
  const toggle = (enabled: boolean) => {
    if (!enabled || canDeliver(status)) {
      set({ enabled });
      return;
    }
    if (status !== 'default') return;
    void requestPermission().then((answer) => {
      setStatus(answer);
      if (canDeliver(answer)) set({ enabled: true });
    });
  };
  const blocked = status === 'denied' || status === 'unsupported';

  const sendTest = () => {
    const shown = deliver(
      { title: 'BookSmart', body: 'Notifications are working.', route: null },
      { silent: !settings.sound },
    );
    if (!shown) toast('The notification could not be shown');
  };

  return (
    <div className="mod">
      <header>
        <span className="t">NOTIFICATIONS</span>
      </header>
      <div className="body nt">
        <div className="nt-head">
          <Switch
            id="nt-on"
            label="Desktop notifications"
            checked={settings.enabled}
            disabled={off && blocked}
            onChange={toggle}
          />
          <button type="button" className="nt-test" disabled={off} onClick={sendTest}>
            SEND TEST
          </button>
        </div>
        <p className="nt-status">{STATUS_LINE[status]}</p>

        <div className="nt-group">
          <span className="set-lab">PRODUCTS</span>
          <div className="nt-inline">
            {products.map((p) => (
              <Switch
                key={p.id}
                id={`nt-p-${p.id}`}
                label={p.id.toUpperCase()}
                checked={settings.products[p.id]}
                disabled={off}
                onChange={(on) => setProduct(p.id, on)}
              />
            ))}
          </div>
        </div>

        <div className="nt-group">
          <span className="set-lab">BIAS</span>
          <Switch
            id="nt-k-bias"
            label="Bias change"
            checked={settings.kinds.bias}
            disabled={off}
            onChange={(on) => setKind('bias', on)}
          />
          <div className="nt-inline nt-sub">
            {NOTIFY_FRAMES.map((frame) => (
              <Switch
                key={frame}
                id={`nt-f-${frame}`}
                label={frameLabel(frame)}
                checked={settings.biasFrames[frame]}
                disabled={off || !settings.kinds.bias}
                onChange={(on) => set({ biasFrames: { ...settings.biasFrames, [frame]: on } })}
              />
            ))}
          </div>
        </div>

        <div className="nt-group">
          <span className="set-lab">NEWS</span>
          <Switch
            id="nt-k-release"
            label="Economic release"
            checked={settings.kinds.newsRelease}
            disabled={off}
            onChange={(on) => setKind('newsRelease', on)}
          />
          <Switch
            id="nt-k-headline"
            label="Headline"
            checked={settings.kinds.newsHeadline}
            disabled={off}
            onChange={(on) => setKind('newsHeadline', on)}
          />
          <div className="set-field">
            <span className="set-lab">IMPACT</span>
            <Seg
              ariaLabel="News impact"
              value={settings.newsImpact}
              onChange={(v: NewsImpact) => set({ newsImpact: v })}
              options={locked<NewsImpact>([
                { value: 'high', label: 'HIGH ONLY' },
                { value: 'medium', label: 'HIGH + MEDIUM' },
              ])}
            />
          </div>
          <div className="set-field">
            <span className="set-lab">HEADS-UP BEFORE A RELEASE</span>
            <Seg
              ariaLabel="News heads-up"
              value={String(settings.newsLeadMin)}
              onChange={(v) => set({ newsLeadMin: Number(v) as NewsLeadMin })}
              options={locked([
                { value: '0', label: 'OFF' },
                { value: '1', label: '1 MIN' },
                { value: '5', label: '5 MIN' },
                { value: '15', label: '15 MIN' },
              ])}
            />
          </div>
        </div>

        <div className="nt-group">
          <span className="set-lab">ORDER FLOW</span>
          <Switch
            id="nt-k-largeTrade"
            label="Large trade"
            checked={settings.kinds.largeTrade}
            disabled={off}
            onChange={(on) => setKind('largeTrade', on)}
          />
          <div className="nt-inline nt-sub">
            {products.map((p) => (
              <span className="nt-size" key={p.id}>
                {p.id.toUpperCase()}
                <input
                  type="number"
                  min={0}
                  step={1}
                  inputMode="numeric"
                  placeholder="any"
                  aria-label={`${p.id.toUpperCase()} large trade minimum size`}
                  value={settings.largeTradeMin[p.id] > 0 ? settings.largeTradeMin[p.id] : ''}
                  disabled={off || !settings.kinds.largeTrade}
                  onChange={(e) =>
                    set({ largeTradeMin: { ...settings.largeTradeMin, [p.id]: minSize(e.target.value) } })
                  }
                />
              </span>
            ))}
            <span className="seg-note">minimum contracts</span>
          </div>
          {ORDER_FLOW.map(({ kind, label }) => (
            <Switch
              key={kind}
              id={`nt-k-${kind}`}
              label={label}
              checked={settings.kinds[kind]}
              disabled={off}
              onChange={(on) => setKind(kind, on)}
            />
          ))}
        </div>

        <div className="nt-group">
          <span className="set-lab">DELIVERY</span>
          <div className="set-field">
            <span className="set-lab">MINIMUM GAP · PER PRODUCT AND KIND</span>
            <Seg
              ariaLabel="Minimum gap"
              value={String(settings.gapS)}
              onChange={(v) => set({ gapS: Number(v) as GapS })}
              options={locked([
                { value: '0', label: 'NONE' },
                { value: '15', label: '15 S' },
                { value: '60', label: '1 MIN' },
                { value: '300', label: '5 MIN' },
              ])}
            />
          </div>
          <div className="set-field">
            <span className="set-lab">WHEN</span>
            <Seg
              ariaLabel="When to notify"
              value={settings.focusMode}
              onChange={(v: FocusMode) => set({ focusMode: v })}
              options={locked<FocusMode>([
                { value: 'always', label: 'ALWAYS' },
                { value: 'background', label: 'ONLY IN BACKGROUND' },
              ])}
            />
          </div>
          <Switch
            id="nt-sound"
            label="Play sound"
            checked={settings.sound}
            disabled={off}
            onChange={(on) => set({ sound: on })}
          />
        </div>
      </div>
    </div>
  );
}
