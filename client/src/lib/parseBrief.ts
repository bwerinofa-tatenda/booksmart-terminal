// parseBrief — NARRATIVE-FIRST brief parsing.
//
// Design contract (Phase 7): the full markdown `content` is ALWAYS the base
// render. Structure extraction is a best-effort *enhancement* layered on top.
// This module therefore:
//
//   1. Never throws — every step is defensive; bad/empty/odd input degrades to
//      "narrative only, no structured sections".
//   2. Never produces a "blank section" failure mode — a section only appears in
//      the returned table when it actually has non-empty body text. Weekly,
//      truncated, and header-drifted briefs simply yield fewer (or zero)
//      sections and still render their narrative.
//
// The five known headers come from `skills/market_macro.md`'s canonical schema
// (PRIMARY HYPOTHESIS / ALTERNATIVE HYPOTHESES / KEY EVIDENCE /
// KEY LEVELS & TRIGGERS / ACTION WINDOW), matched case-insensitively. The
// Confidence/Probability line lives directly under PRIMARY HYPOTHESIS as
// `Confidence: {HIGH|MEDIUM|LOW} · Probability: {0.00–1.00}`.

export interface BriefSection {
  /** Canonical display title (always upper-case schema label). */
  title: string;
  /** Section body with the heading line stripped; never empty when present. */
  body: string;
}

export interface ParsedBrief {
  /** The full markdown content, always rendered as the base narrative. */
  narrative: string;
  /** Best-effort structured sections (may be empty). */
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
 * Normalize a heading-line's text for comparison: strip leading markdown `#`
 * markers, surrounding whitespace, and a trailing colon, then upper-case.
 */
function normalizeHeading(line: string): string {
  return line
    .replace(/^\s*#{1,6}\s*/, '') // strip "## " etc.
    .replace(/[:\s]+$/, '') // strip trailing colon/space
    .trim()
    .toUpperCase();
}

/** True if a line looks like a markdown `##` heading. */
function isHeadingLine(line: string): boolean {
  return /^\s*#{1,6}\s+\S/.test(line);
}

/** Map a heading's normalized text to its canonical schema title, or null. */
function matchKnownHeader(normalized: string): string | null {
  for (const header of KNOWN_HEADERS) {
    if (normalized === header) return header;
  }
  return null;
}

const CONFIDENCE_RE = /Confidence\s*:\s*([A-Za-z]+)/i;
const PROBABILITY_RE = /Probability\s*:\s*([0-9]*\.?[0-9]+)/i;

/**
 * Parse a market brief into a narrative + best-effort structured enhancement.
 * Guaranteed to return a valid result for ANY string input (including empty,
 * weekly recaps, truncated mid-section briefs, or header-drifted output).
 */
export function parseBrief(content: unknown): ParsedBrief {
  // Defensive: tolerate null/undefined/non-string content. Narrative is the
  // ground truth; if we can't get a string, fall back to "".
  const narrative = typeof content === 'string' ? content : '';

  const empty: ParsedBrief = {
    narrative,
    sections: [],
    confidence: null,
    probability: null,
  };

  if (narrative.trim() === '') return empty;

  try {
    const lines = narrative.split('\n');

    // Walk the lines, splitting at every `##`-style heading. We collect the
    // body that follows each KNOWN heading until the next heading of any kind.
    const sections: BriefSection[] = [];
    let currentTitle: string | null = null;
    let currentBody: string[] = [];

    const flush = () => {
      if (currentTitle !== null) {
        const body = currentBody.join('\n').trim();
        // Only emit sections that actually have body text — this is what
        // prevents the "blank section" failure mode.
        if (body !== '') {
          sections.push({ title: currentTitle, body });
        }
      }
      currentTitle = null;
      currentBody = [];
    };

    for (const line of lines) {
      if (isHeadingLine(line)) {
        // Heading boundary: close out whatever we were accumulating.
        flush();
        const known = matchKnownHeader(normalizeHeading(line));
        currentTitle = known; // null for unknown headers → body discarded
      } else if (currentTitle !== null) {
        currentBody.push(line);
      }
    }
    flush();

    // Confidence / Probability: scan the whole narrative (the line usually sits
    // right under PRIMARY HYPOTHESIS, but a global scan is more robust to drift).
    const confMatch = narrative.match(CONFIDENCE_RE);
    const probMatch = narrative.match(PROBABILITY_RE);

    return {
      narrative,
      sections,
      confidence: confMatch ? confMatch[1].toUpperCase() : null,
      probability: probMatch ? probMatch[1] : null,
    };
  } catch {
    // Belt-and-braces: any unexpected failure degrades to narrative-only.
    return empty;
  }
}
