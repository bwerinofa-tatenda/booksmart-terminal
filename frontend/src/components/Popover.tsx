import { useEffect, useLayoutEffect, useRef, type ReactNode, type RefObject } from 'react';
import { createPortal } from 'react-dom';
import './Popover.css';

export interface PopoverProps {
  open: boolean;
  onClose: () => void;
  /** Element the panel anchors to (usually the trigger button). */
  anchorRef: RefObject<HTMLElement | null>;
  title?: string;
  /** Horizontal alignment against the anchor. */
  align?: 'start' | 'end';
  children: ReactNode;
}

const FOCUSABLE =
  'button:not([disabled]),[href],input:not([disabled]),select:not([disabled]),textarea:not([disabled]),[tabindex]:not([tabindex="-1"])';

/** Anchored popover (§3.3): outside-click closes, focus is trapped, Escape closes. */
export function Popover({ open, onClose, anchorRef, title, align = 'end', children }: PopoverProps) {
  const panelRef = useRef<HTMLDivElement>(null);

  // Position against the anchor rect (fixed, portal-rendered). Placement is
  // imperative DOM styling — pixel coordinates never enter React state.
  useLayoutEffect(() => {
    if (!open) return;
    const place = () => {
      const a = anchorRef.current;
      const p = panelRef.current;
      if (!a || !p) return;
      const r = a.getBoundingClientRect();
      const pw = p.offsetWidth;
      const ph = p.offsetHeight;
      let left = align === 'end' ? r.right - pw : r.left;
      left = Math.max(8, Math.min(left, window.innerWidth - pw - 8));
      let top = r.bottom + 6;
      if (top + ph > window.innerHeight - 8) top = Math.max(8, r.top - ph - 6);
      p.style.top = `${top}px`;
      p.style.left = `${left}px`;
      p.style.visibility = 'visible';
    };
    place();
    window.addEventListener('resize', place);
    return () => {
      window.removeEventListener('resize', place);
    };
  }, [open, align, anchorRef]);

  // Focus trap + Escape + outside click.
  useEffect(() => {
    if (!open) return;
    const prev = document.activeElement instanceof HTMLElement ? document.activeElement : null;
    const panel = panelRef.current;
    const focusables = (): HTMLElement[] =>
      panel ? Array.from(panel.querySelectorAll<HTMLElement>(FOCUSABLE)) : [];
    (focusables()[0] ?? panel)?.focus();

    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        e.stopPropagation();
        onClose();
        return;
      }
      if (e.key !== 'Tab') return;
      const els = focusables();
      if (els.length === 0) {
        e.preventDefault();
        return;
      }
      const first = els[0];
      const last = els[els.length - 1];
      const active = document.activeElement;
      if (e.shiftKey && (active === first || active === panel)) {
        e.preventDefault();
        last.focus();
      } else if (!e.shiftKey && active === last) {
        e.preventDefault();
        first.focus();
      }
    };
    const onPointerDown = (e: PointerEvent) => {
      const t = e.target;
      if (!(t instanceof Node)) return;
      if (panelRef.current?.contains(t)) return;
      if (anchorRef.current?.contains(t)) return;
      onClose();
    };
    document.addEventListener('keydown', onKeyDown, true);
    document.addEventListener('pointerdown', onPointerDown, true);
    return () => {
      document.removeEventListener('keydown', onKeyDown, true);
      document.removeEventListener('pointerdown', onPointerDown, true);
      prev?.focus();
    };
  }, [open, onClose, anchorRef]);

  if (!open) return null;
  return createPortal(
    <div
      ref={panelRef}
      className="pop"
      role="dialog"
      aria-label={title}
      tabIndex={-1}
      style={{ visibility: 'hidden', top: 0, left: 0 }}
    >
      {title !== undefined && <h4>{title}</h4>}
      {children}
    </div>,
    document.body,
  );
}
