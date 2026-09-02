import type { ReactNode } from 'react';
import './Badge.css';

type BadgeVariant = 'bull' | 'bear' | 'neut';

export interface BadgeProps {
  variant?: BadgeVariant;
  children: ReactNode;
  className?: string;
  title?: string;
}

/** Semantic badge (§3.3): bull/bear at a 12% color-mix background, neut on chip-bg. */
export function Badge({ variant = 'neut', children, className, title }: BadgeProps) {
  return (
    <span className={`badge ${variant}${className ? ` ${className}` : ''}`} title={title}>
      {children}
    </span>
  );
}
