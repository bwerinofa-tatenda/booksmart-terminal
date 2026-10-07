/**
 * A stored `outlook_runs` row as the grid's page reads it: the lean fields the
 * history domain sends, and the four extra fields `get_outlook_run` returns.
 *
 * A time arrives as ISO text or, once the page's history reader has turned the
 * `generated_at` cursor into a number, as epoch seconds. Both become whole
 * epoch seconds here; anything the page cannot place drops the row.
 */

import { finiteNumber, isArray, isObject, str } from '../../../lib/guard';

const FRAMES = new Set(['30m', '4h', 'session', 'day']);
const STATUSES = new Set(['answered', 'no_answer', 'unavailable', 'failed']);
const TRIGGERS = new Set(['scheduled', 'on_demand']);
const PERMISSIONS = new Set(['LONG', 'SHORT', 'NONE']);
const CONFIDENCES = new Set(['LOW', 'MEDIUM', 'HIGH']);
const STANCES = new Set(['FOR', 'AGAINST']);

export type OutlookFrame = '30m' | '4h' | 'session' | 'day';

export function isOutlookFrame(v: unknown): v is OutlookFrame {
  return typeof v === 'string' && FRAMES.has(v);
}
type OutlookTrigger = 'scheduled' | 'on_demand';
type OutlookStatus = 'answered' | 'no_answer' | 'unavailable' | 'failed';
type OutlookPermission = 'LONG' | 'SHORT' | 'NONE';
type OutlookConfidence = 'LOW' | 'MEDIUM' | 'HIGH';

interface OutlookReason {
  stance: 'FOR' | 'AGAINST';
  text: string;
  facts: string[];
}

interface OutlookWouldChange {
  text: string;
  facts: string[];
}

interface OutlookAnswer {
  summary: string;
  reasons: OutlookReason[];
  wouldChange: OutlookWouldChange[];
}

export interface OutlookFact {
  id: string;
  lean: string | null;
  text: string | null;
}

interface OutlookFacts {
  head: string;
  facts: OutlookFact[];
}

export interface OutlookRunLean {
  id: number;
  generatedAt: number;
  asOf: number;
  frame: OutlookFrame;
  closeAt: number | null;
  trigger: OutlookTrigger;
  status: OutlookStatus;
  permission: OutlookPermission | null;
  confidence: OutlookConfidence | null;
  model: string | null;
}

export interface OutlookRun extends OutlookRunLean {
  contract: string | null;
  error: string | null;
  answer: OutlookAnswer | null;
  facts: OutlookFacts | null;
}

/** Whole epoch seconds from a finite number or ISO text; null when it is no time. */
function epochS(v: unknown): number | null {
  const n = finiteNumber(v);
  if (n !== null) return Math.floor(n);
  const text = str(v);
  if (text === null) return null;
  const ms = Date.parse(text);
  return Number.isNaN(ms) ? null : Math.floor(ms / 1000);
}

function fromSet<T extends string>(set: ReadonlySet<string>, v: unknown): T | null {
  const word = str(v);
  return word !== null && set.has(word) ? (word as T) : null;
}

function leanOf(row: unknown): OutlookRunLean | null {
  if (!isObject(row)) return null;
  const id = finiteNumber(row.id);
  if (id === null || !Number.isInteger(id)) return null;
  const frame = fromSet<OutlookFrame>(FRAMES, row.frame);
  const status = fromSet<OutlookStatus>(STATUSES, row.status);
  const trigger = fromSet<OutlookTrigger>(TRIGGERS, row.trigger);
  if (frame === null || status === null || trigger === null) return null;
  const generatedAt = epochS(row.generated_at);
  const asOf = epochS(row.as_of);
  if (generatedAt === null || asOf === null) return null;
  const closeAt = epochS(row.close_at);
  if (trigger === 'scheduled' && closeAt === null) return null;
  // A run that never answered carries no verdict, whatever the columns hold.
  const permission = status === 'answered' ? fromSet<OutlookPermission>(PERMISSIONS, row.permission) : null;
  const confidence = status === 'answered' ? fromSet<OutlookConfidence>(CONFIDENCES, row.confidence) : null;
  if (status === 'answered' && (permission === null || confidence === null)) return null;
  return {
    id,
    generatedAt,
    asOf,
    frame,
    closeAt,
    trigger,
    status,
    permission,
    confidence,
    model: str(row.model),
  };
}

export function normalizeLeanRun(row: unknown): OutlookRunLean | null {
  return leanOf(row);
}

function factList(v: unknown): string[] {
  if (!isArray(v)) return [];
  return v.filter((f): f is string => str(f) !== null);
}

function reasonOf(v: unknown): OutlookReason | null {
  if (!isObject(v)) return null;
  const stance = fromSet<'FOR' | 'AGAINST'>(STANCES, v.stance);
  if (stance === null) return null;
  return { stance, text: str(v.text) ?? '', facts: factList(v.facts) };
}

function wouldChangeOf(v: unknown): OutlookWouldChange | null {
  if (!isObject(v)) return null;
  return { text: str(v.text) ?? '', facts: factList(v.facts) };
}

function answerOf(raw: unknown): OutlookAnswer | null {
  if (!isObject(raw)) return null;
  const reasons = isArray(raw.reasons) ? raw.reasons.map(reasonOf).filter((r): r is OutlookReason => r !== null) : [];
  const wouldChange = isArray(raw.would_change)
    ? raw.would_change.map(wouldChangeOf).filter((w): w is OutlookWouldChange => w !== null)
    : [];
  return { summary: str(raw.summary) ?? '', reasons, wouldChange };
}

function factOf(v: unknown): OutlookFact | null {
  if (!isObject(v)) return null;
  const id = str(v.id);
  return id === null ? null : { id, lean: str(v.lean), text: str(v.text) };
}

function factsOf(raw: unknown): OutlookFacts | null {
  if (!isObject(raw)) return null;
  const facts = isArray(raw.facts) ? raw.facts.map(factOf).filter((f): f is OutlookFact => f !== null) : [];
  return { head: str(raw.head) ?? '', facts };
}

export function normalizeRun(row: unknown): OutlookRun | null {
  const lean = leanOf(row);
  if (lean === null || !isObject(row)) return null;
  return {
    ...lean,
    contract: str(row.contract),
    error: str(row.error),
    answer: answerOf(row.answer),
    facts: factsOf(row.facts),
  };
}
