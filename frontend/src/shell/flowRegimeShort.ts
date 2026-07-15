/**
 * Short-form flow-regime render for the peek SVI chip (§5 P3 PeekDock pin, e.g.
 * `DRIFT↑`). The full P5 regime module renders the long form ("TRENDING↑"); the
 * peek uses this compact variant. Unknown/absent → "—".
 */
export interface RegimeShort {
  label: string;
  arrow: string;
  arrowClass: 'up' | 'dn' | '';
}

export function flowRegimeShort(regime: string | null | undefined): RegimeShort {
  switch (regime) {
    case 'TRENDING_LONG':
      return { label: 'TREND', arrow: '↑', arrowClass: 'up' };
    case 'TRENDING_SHORT':
      return { label: 'TREND', arrow: '↓', arrowClass: 'dn' };
    case 'DRIFT_LONG':
      return { label: 'DRIFT', arrow: '↑', arrowClass: 'up' };
    case 'DRIFT_SHORT':
      return { label: 'DRIFT', arrow: '↓', arrowClass: 'dn' };
    case 'ABSORBING':
      return { label: 'ABSORB', arrow: '', arrowClass: '' };
    case 'CHOPPY':
      return { label: 'CHOP', arrow: '', arrowClass: '' };
    case 'NEUTRAL':
      return { label: 'NEUT', arrow: '', arrowClass: '' };
    case 'WARMING_UP':
      return { label: 'WARM', arrow: '', arrowClass: '' };
    default:
      return { label: '—', arrow: '', arrowClass: '' };
  }
}
