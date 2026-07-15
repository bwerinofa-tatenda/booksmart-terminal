import type { ReactNode } from 'react';
import './Seg.css';

export interface SegOption<T extends string> {
  value: T;
  label: ReactNode;
  disabled?: boolean;
  title?: string;
}

export interface SegProps<T extends string> {
  options: readonly SegOption<T>[];
  value: T | null;
  onChange: (value: T) => void;
  ariaLabel: string;
  className?: string;
}

/** Segmented control (§3.3) — aria-pressed marks the active option. */
export function Seg<T extends string>({
  options,
  value,
  onChange,
  ariaLabel,
  className,
}: SegProps<T>) {
  return (
    <div className={`seg${className ? ` ${className}` : ''}`} role="group" aria-label={ariaLabel}>
      {options.map((o) => (
        <button
          key={o.value}
          type="button"
          aria-pressed={o.value === value}
          disabled={o.disabled}
          title={o.title}
          onClick={() => {
            onChange(o.value);
          }}
        >
          {o.label}
        </button>
      ))}
    </div>
  );
}
