import { afterEach, beforeEach, describe, expect, it } from 'vitest';
import { readChartTokens } from './colors';

describe('readChartTokens', () => {
  let host: HTMLDivElement;

  beforeEach(() => {
    host = document.createElement('div');
    document.body.appendChild(host);
  });
  afterEach(() => {
    host.remove();
  });

  it('reads each colour off the element it is given', () => {
    host.style.setProperty('--bull', '#123456');
    host.style.setProperty('--ink-low', '#654321');
    const t = readChartTokens(host);
    expect(t.bull).toBe('#123456');
    expect(t.inkLow).toBe('#654321');
  });

  it('invents no colour for a token that does not resolve', () => {
    // tokens.css is the one palette. A fallback here is a second copy of it, and
    // a renamed token would paint the dark house palette into every other theme.
    const invented = Object.entries(readChartTokens(host)).filter(([, v]) => v !== '');
    expect(invented).toEqual([]);
  });
});
