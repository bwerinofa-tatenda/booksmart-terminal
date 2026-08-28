/**
 * The VP card carries a permanently-true condition, and the panel must not spend
 * its alarm styling on it.
 *
 * `classify_volume_profile` returns `_defer("volume_profile",
 * "developing_va_unimplemented")` on both paths until F8b writes the rule, so the
 * finding is `degraded=True` on every cycle: 383 of 383 over the seven days to
 * 2026-08-28, against 42.0% on options and 9.7% on cumulative_delta. That one row
 * is 59% of all the degraded styling on the page.
 *
 * Two consequences, and the first is the one that matters. `.spc-is-degraded` sets
 * the whole card to 55% opacity, so the classifier one-line P1 added lands
 * permanently faded on the one card where the sentence IS the content. And the red
 * `DEGRADED · developing_va_unimplemented` badge now restates that sentence in
 * snake_case. Diagnosis: tasks/specialist-panel-fixes-2026-08-28.md.
 */

import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import { PanelNow } from './PanelNow';
import { buildCycles, normalizeFinding, type SpecialistCycle, type SpecialistFinding } from './specialistCycle';

const NOT_BUILT_LINE = 'No mechanical rule is implemented for volume profile yet.';

function finding(key: string, over: { failureClass?: string; oneLine?: string } = {}): SpecialistFinding {
  return normalizeFinding({
    generated_at: 100,
    cycle_id: 'CYC-A',
    panel_id: 'CYC-A',
    specialist_key: key,
    bias: 'NEUTRAL',
    state: 'DEFER',
    one_line: over.oneLine ?? 'No read this cycle.',
    degraded: true,
    failure_class: over.failureClass ?? 'no_own_input',
  });
}

function panel(findings: SpecialistFinding[]): SpecialistCycle {
  return buildCycles(findings, [], [])[0];
}

// DIMENSION_CARDS order: liquidity, volume_profile, large_trades, options.
const VP_CARD = 1;
const LIQ_CARD = 0;

function cards(findings: SpecialistFinding[]): NodeListOf<Element> {
  const { container } = render(<PanelNow cycle={panel(findings)} decimals={1} isLive />);
  return container.querySelectorAll('.spc-card');
}

const notBuilt = (): SpecialistFinding =>
  finding('volume_profile', { failureClass: 'developing_va_unimplemented', oneLine: NOT_BUILT_LINE });

describe('PanelNow — an unwritten rule is not a degraded input', () => {
  it('does not fade the card, so the one-line stays legible', () => {
    expect(cards([notBuilt()])[VP_CARD].className).not.toContain('spc-is-degraded');
  });

  it('renders the one-line rather than swallowing it', () => {
    expect(cards([notBuilt()])[VP_CARD].textContent).toContain(NOT_BUILT_LINE);
  });

  it('states it once, quietly, instead of restating it as an alarm', () => {
    const card = cards([notBuilt()])[VP_CARD];
    expect(card.textContent).toMatch(/NOT BUILT/);
    expect(card.textContent).not.toMatch(/DEGRADED/);
    expect(card.textContent).not.toMatch(/developing_va_unimplemented/);
  });

  it('still fades and still alarms a dimension that genuinely degraded', () => {
    const card = cards([finding('liquidity')])[LIQ_CARD];
    expect(card.className).toContain('spc-is-degraded');
    expect(card.textContent).toMatch(/DEGRADED/);
    expect(card.textContent).not.toMatch(/NOT BUILT/);
  });
});
