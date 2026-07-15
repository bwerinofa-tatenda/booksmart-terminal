/**
 * parseBrief (§5 P9, ported from the v1 client) — NARRATIVE-FIRST brief parsing.
 *
 * Contract: the full markdown `content` is ALWAYS the base render; structured
 * section extraction is a best-effort enhancement layered on top. This module
 *   1. NEVER throws — every step is defensive; bad/empty/odd input degrades to
 *      "narrative only, no structured sections".
 *   2. NEVER produces a "blank section" — a section only appears when it has
 *      non-empty body text; weekly / truncated / header-drifted briefs simply
 *      yield fewer (or zero) sections and still render their narrative.
 *
 * The five canonical ALL-CAPS headers (PRIMARY HYPOTHESIS / ALTERNATIVE
 * HYPOTHESES / KEY EVIDENCE / KEY LEVELS & TRIGGERS / ACTION WINDOW) are matched
 * case-insensitively, tolerant of `#`/numbered/bold heading variants.
 */

export interface BriefSection {
  /** Canonical display title (always the upper-case schema label). */
  title: string;
  /** Section body with the heading line stripped; never empty when present. */
  body: string;
}

export interface ParsedBrief {
  /** The full markdown content, always rendered as the base narrative. */
  narrative: string;
  /** Best-effort structured sections (may be empty → raw-markdown fallback). */
  sections: BriefSection[];
  /** Best-effort `Confidence: …` value (e.g. "HIGH"), if found. */
  confidence: string | null;
  /** Best-effort `Probability: …` value (e.g. "0.55"), if found. */
  probability: string | null;
}

// Canonical schema headers, in render order. Match is case-insensitive and
// tolerant of the `& ` in "KEY LEVELS & TRIGGERS".
const KNOWN_HEADERS = [
  'PRIMARY HYPOTHESIS',
  'ALTERNATIVE HYPOTHESES',
  'KEY EVIDENCE',
  'KEY LEVELS & TRIGGERS',
  'ACTION WINDOW',
] as const;

/**
 * Normalize a heading line for comparison: strip leading markdown `#` markers, a
 * leading `N.`/`N)` numbering, surrounding `**` bold, whitespace, and a trailing
 * colon, then upper-case. Tolerates `###`/numbered/bold heading variants.
 */
function normalizeHeading(line: string): string {
  return line
    .replace(/^\s*#{1,6}\s*/, '') // strip "## "
    .replace(/^\s*\d+[.)]\s*/, '') // strip "1. " / "2) "
    .replace(/\*\*/g, '') // strip bold markers
    .replace(/[:\s]+$/, '') // strip trailing colon/space
    .trim()
    .toUpperCase();
}

/** Map a heading's normalized text to its canonical schema title, or null. */
function matchKnownHeader(normalized: string): string | null {
  for (const header of KNOWN_HEADERS) {
    if (normalized === header) return header;
  }
  return null;
}

/**
 * True if a line STARTS a new section. A markdown `##` heading or a bold-only line
 * (`**KEY EVIDENCE**`) is always a boundary. A NUMBERED line (`2. KEY EVIDENCE`) is a
 * boundary ONLY when its text is a canonical header — a bare numbered list item
 * (`1. Resistance at the session high`) is body, NOT a heading, so a section whose
 * body is a numbered list (AI briefs commonly number triggers) is never discarded.
 */
function isHeadingLine(line: string, known: string | null): boolean {
  if (/^\s*#{1,6}\s+\S/.test(line)) return true; // markdown "## " heading
  if (/^\s*\*\*[^*]+\*\*\s*:?\s*$/.test(line)) return true; // bold-only heading
  if (/^\s*\d+[.)]\s+\S/.test(line)) return known !== null; // numbered ⇒ only if canonical
  return false;
}

const CONFIDENCE_RE = /Confidence\s*:\s*([A-Za-z]+)/i;
const PROBABILITY_RE = /Probability\s*:\s*([0-9]*\.?[0-9]+)/i;

/**
 * Parse a market brief into a narrative + best-effort structured enhancement.
 * Guaranteed to return a valid result for ANY input (empty, weekly recap,
 * truncated mid-section, or header-drifted). Never throws.
 */
export function parseBrief(content: unknown): ParsedBrief {
  const narrative = typeof content === 'string' ? content : '';

  const empty: ParsedBrief = { narrative, sections: [], confidence: null, probability: null };
  if (narrative.trim() === '') return empty;

  try {
    const lines = narrative.split('\n');
    const sections: BriefSection[] = [];
    let currentTitle: string | null = null;
    let currentBody: string[] = [];

    const flush = () => {
      if (currentTitle !== null) {
        const body = currentBody.join('\n').trim();
        if (body !== '') sections.push({ title: currentTitle, body });
      }
      currentTitle = null;
      currentBody = [];
    };

    for (const line of lines) {
      const known = matchKnownHeader(normalizeHeading(line));
      if (isHeadingLine(line, known)) {
        flush();
        currentTitle = known; // non-canonical markdown/bold heading → null → body discarded
      } else if (currentTitle !== null) {
        currentBody.push(line);
      }
    }
    flush();

    const confMatch = narrative.match(CONFIDENCE_RE);
    const probMatch = narrative.match(PROBABILITY_RE);
    return {
      narrative,
      sections,
      confidence: confMatch ? confMatch[1].toUpperCase() : null,
      probability: probMatch ? probMatch[1] : null,
    };
  } catch {
    return empty;
  }
}
