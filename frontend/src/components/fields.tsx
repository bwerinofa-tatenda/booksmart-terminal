/**
 * The three popover field primitives, shared by every settings popover.
 *
 * They lived inside `OverlayPopover` until the heatmap popover needed the same
 * three. The markup and the `ov-` class names are unchanged, because the
 * popover stylesheet is what draws them.
 */

import type { ReactNode } from 'react';
import { isInertFloor } from '../store/overlayFloors';

export function GearLabel({ children }: { children: ReactNode }) {
  return <h4>{children}</h4>;
}

export function Check({
  id,
  label,
  checked,
  onChange,
  disabled,
}: {
  id: string;
  label: string;
  checked: boolean;
  onChange: (v: boolean) => void;
  disabled?: boolean;
}) {
  return (
    <div className="row">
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

/**
 * `floor` (#144) is the backend's own minimum for the quantity this field filters, as
 * OBSERVED on the wire — undefined until a frame has carried one, and never a frontend
 * constant. Note it sits OUTSIDE the `<label>`: inside, it would join the field's
 * accessible name.
 *
 * `min` stays 0 rather than clamping to the floor, because 0 is the OFF sentinel.
 */
export function NumberField({
  label,
  value,
  onChange,
  floor,
  disabled,
}: {
  label: string;
  value: number;
  onChange: (v: number) => void;
  floor?: number;
  disabled?: boolean;
}) {
  const inert = isInertFloor(value, floor);
  return (
    <>
      <label className="ov-field">
        <span>{label}</span>
        <input
          type="number"
          min={0}
          value={value}
          disabled={disabled}
          onChange={(e) => onChange(Math.max(0, Number(e.target.value) || 0))}
        />
      </label>
      {floor === undefined ? null : (
        <p className={inert ? 'ov-floor warn' : 'ov-floor'}>
          {inert ? `No effect below the ${floor} feed floor` : `Feed floor: ${floor}`}
        </p>
      )}
    </>
  );
}
