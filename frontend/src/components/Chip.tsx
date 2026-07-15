import type { ReactNode } from 'react';
import './Chip.css';

export interface ChipProps {
  /** Muted key label rendered before the value (e.g. "Δ"). */
  k?: string;
  children: ReactNode;
  /** Element id to smooth-scroll to on click (strip chip → module, D2). */
  goto?: string;
  onClick?: () => void;
  className?: string;
  title?: string;
}

/** k/v live chip (§3.3). Renders as a button when interactive. */
export function Chip({ k, children, goto, onClick, className, title }: ChipProps) {
  const interactive = goto !== undefined || onClick !== undefined;
  const cls = `chip num${className ? ` ${className}` : ''}`;
  const body = (
    <>
      {k !== undefined && <span className="k">{k}</span>}
      {children}
    </>
  );
  if (!interactive) {
    return (
      <span className={cls} title={title}>
        {body}
      </span>
    );
  }
  const handleClick = () => {
    onClick?.();
    if (goto !== undefined) {
      document.getElementById(goto)?.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }
  };
  return (
    <button type="button" className={cls} title={title} onClick={handleClick}>
      {body}
    </button>
  );
}
