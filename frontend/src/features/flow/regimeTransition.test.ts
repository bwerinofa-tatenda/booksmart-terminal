/**
 * Regime-transitions ribbon domain (§5W2 P14). Asserts the CLIENT-side direction derivation
 * mirrors `signals/regime_transitions.py:_price_direction` (incl. BALANCED + the vol axis),
 * the kind→glyph map (covering every `price_kind` output + VOL_SHIFT), the grade→color class,
 * the conjunction triplet parse (REAL keys + malformed/null guards), the graceful-null tooltip
 * story, and the dedup identity.
 */

import { describe, expect, it } from 'vitest';
import type { RegimeDetectorAnchor, RegimeTimeframeKey, RegimeTimeframes } from '../../types/events';
import {
  buildRegimeAnchors,
  fmtHold,
  parseConjunction,
  parseRegimeTransition,
  regimeDirection,
  regimeGlyph,
  regimeGradeClass,
  regimeRowKey,
  regimeStory,
  type RegimeTransitionRow,
} from './regimeTransition';

describe('regimeDirection — mirrors _price_direction', () => {
  it('_UP → UP, _DOWN → DOWN (DRIFT + TRENDING)', () => {
    expect(regimeDirection('PRICE', 'ONSET', 'DRIFT_UP')).toBe('UP');
    expect(regimeDirection('PRICE', 'ONSET', 'TRENDING_UP')).toBe('UP');
    expect(regimeDirection('PRICE', 'REVERSAL', 'DRIFT_DOWN')).toBe('DOWN');
    expect(regimeDirection('PRICE', 'REVERSAL', 'TRENDING_DOWN')).toBe('DOWN');
  });
  it('BALANCED new label → null (FADE/FLAP_RESOLVE terminals)', () => {
    expect(regimeDirection('PRICE', 'FADE', 'BALANCED')).toBeNull();
    expect(regimeDirection('PRICE', 'FLAP_RESOLVE', 'BALANCED')).toBeNull();
  });
  it('VOL_SHIFT / vol-axis rows have NO price direction', () => {
    expect(regimeDirection('VOL', 'VOL_SHIFT', 'ELEVATED')).toBeNull();
    expect(regimeDirection('VOL', 'VOL_SHIFT', 'EXPANDED')).toBeNull();
    // even a (nonsensical) _UP vol label yields null via the axis guard
    expect(regimeDirection('VOL', 'VOL_SHIFT', 'DRIFT_UP')).toBeNull();
  });
});

describe('regimeGlyph — one per kind (covers every price_kind output)', () => {
  it('ONSET is ▲/▼ per derived direction', () => {
    expect(regimeGlyph('ONSET', 'UP')).toBe('▲');
    expect(regimeGlyph('ONSET', 'DOWN')).toBe('▼');
  });
  it('the remaining kinds', () => {
    expect(regimeGlyph('REVERSAL', null)).toBe('⇄');
    expect(regimeGlyph('ESCALATION', 'UP')).toBe('↟');
    expect(regimeGlyph('FADE', 'UP')).toBe('↓');
    expect(regimeGlyph('FLAP_RESOLVE', null)).toBe('·');
    expect(regimeGlyph('VOL_SHIFT', null)).toBe('◆');
  });
});

describe('regimeGradeClass — color by grade', () => {
  it('ALIGNED→accent, WATCH→amber, MUTE→dim, non-conjunction→neutral', () => {
    expect(regimeGradeClass('ALIGNED')).toBe('rt-aligned');
    expect(regimeGradeClass('WATCH')).toBe('rt-watch');
    expect(regimeGradeClass('MUTE')).toBe('rt-mute');
    expect(regimeGradeClass(null)).toBe('rt-neut');
  });
});

describe('parseConjunction — REAL keys + guards', () => {
  it('parses the C1_VOL/C3_FLOW/C4_BRIEF/grade record', () => {
    const view = parseConjunction(
      JSON.stringify({ C1_VOL: true, C3_FLOW: false, C4_BRIEF: true, grade: 'WATCH' }),
    );
    expect(view).toEqual({ c1Vol: true, c3Flow: false, c4Brief: true, grade: 'WATCH' });
  });
  it('null / non-string / malformed → null (never throws)', () => {
    expect(parseConjunction(null)).toBeNull();
    expect(parseConjunction(undefined)).toBeNull();
    expect(parseConjunction('not json {')).toBeNull();
    expect(parseConjunction('42')).toBeNull(); // valid JSON but not an object
  });
});

describe('regimeStory — graceful nulls', () => {
  const base: RegimeTransitionRow = {
    createdAt: 1_780_000_000,
    axis: 'PRICE',
    window: '15m',
    previousLabel: 'BALANCED',
    newLabel: 'TRENDING_UP',
    kind: 'ONSET',
    magnitude: 3.5,
    volRegime: 'ELEVATED',
    windowFillPct: 0.9,
    confirmedMinutes: 3,
    heldMinutes: 47,
    grade: 'ALIGNED',
    advisorySent: true,
    conjunction: null,
    direction: 'UP',
  };
  it('full story with the +.1f magnitude', () => {
    expect(regimeStory(base)).toBe('BALANCED → TRENDING_UP (15m) · +3.5 pts · vol ELEVATED · held 47m');
  });
  it('null magnitude / vol_regime / held_minutes render "—"', () => {
    const s = regimeStory({ ...base, magnitude: null, volRegime: null, heldMinutes: null });
    expect(s).toBe('BALANCED → TRENDING_UP (15m) · — · vol — · held —');
  });
  /**
   * The regression this feature was built on. `confirmed_minutes` is the detector's constant
   * K — all 373 live rows carry 3 — so a story sourced from it said "held 3m" on every hover
   * ever rendered. The earlier version of the test above set `confirmedMinutes: 3` and
   * asserted "held 3m", which is why the defect survived P14 review: it was pinned.
   */
  it('reads heldMinutes, NOT the constant confirmedMinutes', () => {
    const s = regimeStory({ ...base, confirmedMinutes: 3, heldMinutes: 240 });
    expect(s).toContain('held 4h');
    expect(s).not.toContain('held 3m');
  });
});

describe('fmtHold — coarse duration ladder', () => {
  it('minutes below an hour, hours below a day, then days', () => {
    expect(fmtHold(0)).toBe('0m');
    expect(fmtHold(47)).toBe('47m');
    expect(fmtHold(59.4)).toBe('59m');
    expect(fmtHold(60)).toBe('1h');
    expect(fmtHold(133)).toBe('2h');
    expect(fmtHold(1439)).toBe('23h');
    expect(fmtHold(1440)).toBe('1d');
    expect(fmtHold(4320)).toBe('3d');
  });
  it('null → "—"; a negative clock skew clamps rather than rendering "-2m"', () => {
    expect(fmtHold(null)).toBe('—');
    expect(fmtHold(-2)).toBe('0m');
  });
});

describe('parseRegimeTransition', () => {
  it('parses a full row and derives direction from new_label', () => {
    const row = parseRegimeTransition({
      created_at: 1_780_000_000,
      axis: 'PRICE',
      window: '30m',
      previous_label: 'TRENDING_UP',
      new_label: 'TRENDING_DOWN',
      kind: 'REVERSAL',
      magnitude: -4.2,
      vol_regime: 'EXPANDED',
      window_fill_pct: 0.8,
      confirmed_minutes: 3,
      held_minutes: 91.5,
      grade: 'WATCH',
      conjunction_json: JSON.stringify({ C1_VOL: true, C3_FLOW: true, C4_BRIEF: false, grade: 'WATCH' }),
      advisory_sent: true,
    });
    expect(row.direction).toBe('DOWN');
    expect(row.kind).toBe('REVERSAL');
    expect(row.magnitude).toBe(-4.2);
    expect(row.conjunction).toEqual({ c1Vol: true, c3Flow: true, c4Brief: false, grade: 'WATCH' });
    expect(row.advisorySent).toBe(true);
  });
  it('a VOL_SHIFT row has null direction + null conjunction', () => {
    const row = parseRegimeTransition({
      created_at: 1_780_000_100,
      axis: 'VOL',
      window: '30m',
      previous_label: 'QUIET',
      new_label: 'ELEVATED',
      kind: 'VOL_SHIFT',
      magnitude: 12.0,
      vol_regime: null,
      window_fill_pct: 0.7,
      confirmed_minutes: 3,
      grade: null,
      conjunction_json: null,
      advisory_sent: false,
    });
    expect(row.direction).toBeNull();
    expect(row.conjunction).toBeNull();
    expect(row.grade).toBeNull();
    expect(row.volRegime).toBeNull();
  });
});

describe('buildRegimeAnchors — live label + how long held', () => {
  const NOW_S = 1_780_000_000;
  const NOW_MS = NOW_S * 1000;

  function tx(axis: string, window: string, newLabel: string, agoMin: number): RegimeTransitionRow {
    return parseRegimeTransition({
      created_at: NOW_S - agoMin * 60,
      axis,
      window,
      previous_label: 'BALANCED',
      new_label: newLabel,
      kind: 'ONSET',
      magnitude: 1,
      vol_regime: 'QUIET',
      window_fill_pct: 1,
      confirmed_minutes: 3,
      held_minutes: 10,
      grade: null,
      conjunction_json: null,
      advisory_sent: false,
    });
  }

  const rung = (price: string | null, vol: string | null) => ({
    price_regime: price,
    vol_regime: vol,
    returns_points: null,
    range_points: null,
  });

  const ladder: RegimeTimeframes = {
    '15m': rung('DRIFT_UP', 'QUIET'),
    '30m': rung('TRENDING_UP', 'ELEVATED'),
    '1h': rung('BALANCED', 'QUIET'),
  };

  const find = (a: ReturnType<typeof buildRegimeAnchors>, axis: string, window: string) => {
    const hit = a.find((x) => x.axis === axis && x.window === window);
    if (!hit) throw new Error(`no anchor emitted for ${axis} ${window}`);
    return hit;
  };

  it('emits exactly the five monitored pairs, in ladder order per axis', () => {
    const anchors = buildRegimeAnchors([], ladder, NOW_MS);
    expect(anchors.map((a) => `${a.axis} ${a.window}`)).toEqual([
      'PRICE 15m',
      'PRICE 30m',
      'PRICE 1h',
      'VOL 30m',
      'VOL 1h',
    ]);
  });

  it('the LABEL always comes from the live ladder, never from history', () => {
    // History says the 15m price regime went TRENDING_DOWN; the ladder says DRIFT_UP. The
    // ladder is the only authority on which label is in force, so it wins outright.
    const anchors = buildRegimeAnchors([tx('PRICE', '15m', 'TRENDING_DOWN', 5)], ladder, NOW_MS);
    expect(find(anchors, 'PRICE', '15m').label).toBe('DRIFT_UP');
  });

  it('holds are measured from the newest transition INTO the live label', () => {
    const anchors = buildRegimeAnchors(
      [
        tx('PRICE', '15m', 'DRIFT_UP', 47),
        tx('PRICE', '30m', 'TRENDING_UP', 133),
        tx('VOL', '1h', 'QUIET', 1440),
      ],
      ladder,
      NOW_MS,
    );
    expect(fmtHold(find(anchors, 'PRICE', '15m').heldMinutes)).toBe('47m');
    expect(fmtHold(find(anchors, 'PRICE', '30m').heldMinutes)).toBe('2h');
    expect(fmtHold(find(anchors, 'VOL', '1h').heldMinutes)).toBe('1d');
  });

  it('picks the NEWEST row per pair regardless of input order', () => {
    const anchors = buildRegimeAnchors(
      [tx('PRICE', '15m', 'DRIFT_UP', 600), tx('PRICE', '15m', 'DRIFT_UP', 12)],
      ladder,
      NOW_MS,
    );
    expect(fmtHold(find(anchors, 'PRICE', '15m').heldMinutes)).toBe('12m');
  });

  /**
   * The suppression guard, and the reason the anchor is trustworthy at all. The cooldown mutes
   * a re-publication while still advancing the confirmed label, so the newest PUBLISHED row can
   * sit on a label the ladder has already left. Elapsed time from that row would span the muted
   * change and read as one long regime — so the hold is withheld. The label is still correct.
   */
  it('withholds the hold when the newest row disagrees with the live label', () => {
    const anchors = buildRegimeAnchors([tx('PRICE', '15m', 'BALANCED', 200)], ladder, NOW_MS);
    const a = find(anchors, 'PRICE', '15m');
    expect(a.label).toBe('DRIFT_UP');
    expect(a.heldMinutes).toBeNull();
  });

  it('no transition for a pair → the label still renders, the hold does not', () => {
    const anchors = buildRegimeAnchors([], ladder, NOW_MS);
    expect(find(anchors, 'VOL', '30m')).toEqual({
      axis: 'VOL',
      window: '30m',
      label: 'ELEVATED',
      heldMinutes: null,
      isLowerBound: false,
    });
  });

  it('an unfilled rung is a null label and never a hold, even with a matching row', () => {
    // A row whose new_label is the string "null" must not satisfy the gate against a null rung.
    const anchors = buildRegimeAnchors([tx('VOL', '30m', 'ELEVATED', 30)], { '30m': rung(null, null) }, NOW_MS);
    expect(find(anchors, 'VOL', '30m').label).toBeNull();
    expect(find(anchors, 'VOL', '30m').heldMinutes).toBeNull();
  });

  it('a null ladder yields five empty anchors rather than throwing', () => {
    const anchors = buildRegimeAnchors([tx('PRICE', '15m', 'DRIFT_UP', 5)], null, NOW_MS);
    expect(anchors).toHaveLength(5);
    expect(anchors.every((a) => a.label === null && a.heldMinutes === null)).toBe(true);
  });

  it('ignores rows for windows the detector does not monitor', () => {
    const anchors = buildRegimeAnchors([tx('PRICE', '4h', 'DRIFT_UP', 10)], ladder, NOW_MS);
    expect(anchors.map((a) => a.window)).not.toContain('4h');
  });

  /* ── live detector anchors (#109) ────────────────────────────────────────────────────
   * Everything above pins the FALLBACK — what an older backend, which sends no anchors,
   * still gets. These pin the preferred path.
   */
  describe('with the detector anchors on the frame', () => {
    const anchor = (
      axis: 'PRICE' | 'VOL',
      window: RegimeTimeframeKey,
      confirmed_label: string,
      agoMin: number | null,
      /** Minutes since the label was SEEDED — the lower bound (#127). Only ever set when
       *  `agoMin` is null, exactly as the detector emits it. */
      seededAgoMin: number | null = null,
    ): RegimeDetectorAnchor => ({
      axis,
      window,
      confirmed_label,
      label_started: agoMin === null ? null : NOW_S - agoMin * 60,
      label_seeded_at: seededAgoMin === null ? null : NOW_S - seededAgoMin * 60,
    });

    it('the detector start wins over the newest published row', () => {
      const anchors = buildRegimeAnchors(
        [tx('PRICE', '15m', 'DRIFT_UP', 300)],
        ladder,
        NOW_MS,
        [anchor('PRICE', '15m', 'DRIFT_UP', 20)],
      );
      expect(fmtHold(find(anchors, 'PRICE', '15m').heldMinutes)).toBe('20m');
    });

    /**
     * The residual this whole path exists to close (was D93). Both edges of an A→B→A flap
     * were muted by the cooldown, so the newest PUBLISHED row is an arrival into the SAME
     * label the ladder now shows — the history gate passes and the hold silently spans the
     * flap. The detector stamped its last entry into A, so the live path reports it.
     */
    it('a fully-suppressed flap no longer overstates the hold', () => {
      const rows = [tx('PRICE', '15m', 'DRIFT_UP', 180)]; // the pre-flap publication
      const stale = buildRegimeAnchors(rows, ladder, NOW_MS);
      expect(fmtHold(find(stale, 'PRICE', '15m').heldMinutes)).toBe('3h'); // the overstatement

      const fixed = buildRegimeAnchors(rows, ladder, NOW_MS, [anchor('PRICE', '15m', 'DRIFT_UP', 9)]);
      expect(fmtHold(find(fixed, 'PRICE', '15m').heldMinutes)).toBe('9m');
    });

    it('a pending streak withholds the hold rather than dating the incoming label', () => {
      // The ladder already reads DRIFT_UP; the detector has not confirmed it yet, so its
      // stamp still belongs to BALANCED. Crediting DRIFT_UP with it would be a fabrication.
      const anchors = buildRegimeAnchors([], ladder, NOW_MS, [
        anchor('PRICE', '15m', 'BALANCED', 240),
      ]);
      const a = find(anchors, 'PRICE', '15m');
      expect(a.label).toBe('DRIFT_UP');
      expect(a.heldMinutes).toBeNull();
    });

    it('a seeded anchor with NO bound is "cannot be stated", not a fall back to history', () => {
      // A restart reseeds the label. History still holds a matching row from the previous
      // era, and using it would date the label from before the process that lost the start.
      // This is also the pre-#127 backend, which sends no `label_seeded_at` at all.
      const anchors = buildRegimeAnchors(
        [tx('PRICE', '15m', 'DRIFT_UP', 900)],
        ladder,
        NOW_MS,
        [anchor('PRICE', '15m', 'DRIFT_UP', null)],
      );
      const a = find(anchors, 'PRICE', '15m');
      expect(a.heldMinutes).toBeNull();
      expect(a.isLowerBound).toBe(false);
    });

    it('a seeded anchor WITH a seed time reports the bound — still not history (#127)', () => {
      // Same 900m history row as above, deliberately: the bound must come from the seed
      // (90m), never from the pre-restart era the null start exists to disown.
      const anchors = buildRegimeAnchors(
        [tx('PRICE', '15m', 'DRIFT_UP', 900)],
        ladder,
        NOW_MS,
        [anchor('PRICE', '15m', 'DRIFT_UP', null, 90)],
      );
      const a = find(anchors, 'PRICE', '15m');
      expect(fmtHold(a.heldMinutes)).toBe('1h');
      expect(a.isLowerBound).toBe(true);
    });

    it('an exact start beats the bound, and is never flagged as one', () => {
      // Both fields populated is not a state the detector emits — it clears the seed on the
      // first real confirmation — but the preference order must not depend on that.
      const anchors = buildRegimeAnchors([], ladder, NOW_MS, [
        anchor('PRICE', '15m', 'DRIFT_UP', 20, 600),
      ]);
      const a = find(anchors, 'PRICE', '15m');
      expect(fmtHold(a.heldMinutes)).toBe('20m');
      expect(a.isLowerBound).toBe(false);
    });

    it('the bound is gated on the ladder agreeing, exactly as the exact start is', () => {
      // A pending streak: the ladder reads DRIFT_UP, the detector still confirms BALANCED.
      // A bound dated against the wrong label is as wrong as an exact hold dated against it.
      const anchors = buildRegimeAnchors([], ladder, NOW_MS, [
        anchor('PRICE', '15m', 'BALANCED', null, 240),
      ]);
      const a = find(anchors, 'PRICE', '15m');
      expect(a.label).toBe('DRIFT_UP');
      expect(a.heldMinutes).toBeNull();
      expect(a.isLowerBound).toBe(false);
    });

    it('a pair absent from a non-empty array does not fall back either', () => {
      // The detector is demonstrably live (it spoke for PRICE 15m), so a missing VOL 30m
      // means it has nothing confirmed there — not that history should answer.
      const anchors = buildRegimeAnchors(
        [tx('VOL', '30m', 'ELEVATED', 45)],
        ladder,
        NOW_MS,
        [anchor('PRICE', '15m', 'DRIFT_UP', 20)],
      );
      expect(find(anchors, 'VOL', '30m').label).toBe('ELEVATED');
      expect(find(anchors, 'VOL', '30m').heldMinutes).toBeNull();
    });

    it('an EMPTY array is not a claim — history still answers', () => {
      // The control: this is what an old backend sends, and it must be indistinguishable
      // from the pre-#109 behaviour, or every hold vanishes the moment the two disagree.
      const anchors = buildRegimeAnchors([tx('PRICE', '15m', 'DRIFT_UP', 47)], ladder, NOW_MS, []);
      expect(fmtHold(find(anchors, 'PRICE', '15m').heldMinutes)).toBe('47m');
    });

    it('the LABEL still comes from the ladder, never from confirmed_label', () => {
      const anchors = buildRegimeAnchors([], ladder, NOW_MS, [
        anchor('PRICE', '1h', 'TRENDING_DOWN', 30),
      ]);
      expect(find(anchors, 'PRICE', '1h').label).toBe('BALANCED'); // the ladder's 1h rung
      expect(find(anchors, 'PRICE', '1h').heldMinutes).toBeNull();
    });
  });
});

describe('regimeRowKey — stable transition identity', () => {
  it('is stable across a live frame (advisory_sent false) and its hydrated row (true)', () => {
    const common = {
      created_at: 1_780_000_000, axis: 'PRICE', window: '15m',
      previous_label: 'BALANCED', new_label: 'DRIFT_UP', kind: 'ONSET',
      magnitude: 2.0, vol_regime: 'ELEVATED', window_fill_pct: 0.9,
      confirmed_minutes: 3, grade: 'WATCH', conjunction_json: null,
    };
    const live = parseRegimeTransition({ ...common, advisory_sent: false });
    const hydrated = parseRegimeTransition({ ...common, advisory_sent: true });
    expect(regimeRowKey(live)).toBe(regimeRowKey(hydrated));
  });
});
