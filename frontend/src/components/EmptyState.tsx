import type { ReactNode } from 'react';
import { Chip } from './Chip';
import './EmptyState.css';

export interface EmptyStateProps {
  icon?: ReactNode;
  title: string;
  description?: string;
  /** Planned-modules chips (§3.3 — disabled products / awaiting data / placeholders). */
  chips?: readonly string[];
  note?: string;
}

/** Icon + planned-modules chips (mockup `.ph` placeholder pattern). */
export function EmptyState({ icon, title, description, chips, note }: EmptyStateProps) {
  return (
    <div className="empty">
      <h3>
        {icon}
        {title}
      </h3>
      {description !== undefined && <p>{description}</p>}
      {chips !== undefined && chips.length > 0 && (
        <div className="chips">
          {chips.map((c) => (
            <Chip key={c}>{c}</Chip>
          ))}
        </div>
      )}
      {note !== undefined && <div className="note num">{note}</div>}
    </div>
  );
}
