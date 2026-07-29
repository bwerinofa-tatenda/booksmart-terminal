/**
 * SessionCvdModule (#m-cvd, span 13) — "SESSION CVD". Sparkline + header badge from
 * `full_session_cvd` (§4.3 extension field — NEVER the legacy `session_cvd`).
 * KILLZONE stat = `killzone_cvd` + the current session name.
 * The sparkline is LIVE-only (§4.9 history exclusion).
 *
 * Under them, the prior-sessions list (`sessionCvdHistory`, operator design ruling
 * 2026-07-28). It subsumes the old PRIOR SESSION stat — that number is row 2 of the first
 * block — and pairs every session's closing CVD with what price did over the same window,
 * because the tally alone carries neither scale nor outcome.
 *
 * VOL (operator request, 2026-07-29) supplies the scale half directly: the same window's
 * traded contracts, printed to the left of the CVD it is the denominator of.
 */

import { Badge } from '../../../components/Badge';
import { ModuleCard } from '../../../components/ModuleCard';
import { Sparkline } from '../../../components/micro/Sparkline';
import { fmtCompact, fmtDeltaCompact, fmtSigned } from '../../../products/format';
import { barPct, barScale, type SessionCvdHistory, type SessionCvdRow } from '../sessionCvdHistory';

function signClass(v: number | null): string {
  return v == null ? '' : v < 0 ? 'dn' : 'up';
}

/** `27 Jul` — a prior instance is identified by its day; its name is the block header. */
function dayLabel(epochS: number): string {
  return new Date(epochS * 1000).toLocaleDateString('en-GB', {
    day: '2-digit',
    month: 'short',
    timeZone: 'UTC',
  });
}

/**
 * Signed magnitude bar: sold left of the axis, bought right, every row against the same
 * scale. It exists so sign and relative size are scannable without reading eight integers;
 * the integer is printed beside it for the value itself.
 */
function FlowBar({ cvd, scale }: { cvd: number | null; scale: number }) {
  const pct = barPct(cvd, scale);
  if (pct === 0 || cvd === null) return <span className="scv-bar" />;
  const down = cvd < 0;
  const half = `${pct / 2}%`;
  return (
    <span className="scv-bar">
      <span
        className={`scv-fill ${down ? 'dn' : 'up'}`}
        style={down ? { right: '50%', width: half } : { left: '50%', width: half }}
      />
    </span>
  );
}

function HistRow({
  row,
  cvd,
  scale,
  block,
}: {
  row: SessionCvdRow;
  cvd: number | null;
  scale: number;
  /** `today` identifies a row by its session name; `prior` by its day — the name is the
   *  block's own header there, and repeating it four times would say nothing. */
  block: 'today' | 'prior';
}) {
  const label = block === 'today' ? row.name : dayLabel(row.startS);
  return (
    <div className={`scv-row${row.pending ? ' pending' : ''}`}>
      <span className="scv-when">
        {label}
        {row.live && <span className="scv-live"> live</span>}
      </span>
      <FlowBar cvd={cvd} scale={scale} />
      {/* Left of the CVD because it is that number's denominator — read the size of the tape
          first, then the net that came out of it. */}
      <span className="scv-vol num">{fmtCompact(row.volume)}</span>
      <span className={`scv-cvd num ${signClass(cvd)}`}>
        {row.partial && (
          <span
            className="scv-partial"
            title="the feed went quiet well before the boundary — this is the CVD where it stopped, not the session's close"
          >
            ~
          </span>
        )}
        {fmtDeltaCompact(cvd)}
      </span>
      <span className={`scv-dpts num ${signClass(row.deltaPts)}`}>
        {row.deltaPts === null ? '—' : fmtSigned(row.deltaPts, 1)}
      </span>
    </div>
  );
}

export function SessionCvdModule({
  fullCvd,
  killzoneCvd,
  killzone,
  cvdSeries,
  history,
}: {
  fullCvd: number | null;
  killzoneCvd: number | null;
  killzone: string | null;
  cvdSeries: readonly number[];
  history: SessionCvdHistory;
}) {
  const badgeVariant = fullCvd == null ? 'neut' : fullCvd < 0 ? 'bear' : 'bull';
  // The live row's CVD is the frame's `killzone_cvd`, not a history read — it is the same
  // number the stat above prints, and reading it live keeps it ticking without a refetch.
  const cvdOf = (row: SessionCvdRow) => (row.live ? killzoneCvd : row.cvd);
  const scale = barScale([...history.today, ...history.prior].map(cvdOf));

  return (
    <ModuleCard
      title="SESSION CVD"
      moduleId="cvd"
      span={13}
      badge={
        <Badge variant={badgeVariant} className="num">
          {fmtDeltaCompact(fullCvd)}
        </Badge>
      }
    >
      <Sparkline data={cvdSeries} height={46} color="auto" />
      <div className="kv" style={{ marginTop: 8 }}>
        <div>
          <span>KILLZONE · {killzone ?? '—'}</span>
          <b className={`num ${signClass(killzoneCvd)}`}>{fmtDeltaCompact(killzoneCvd)}</b>
        </div>
      </div>
      {history.status === 'ready' && (
        <div className="scv-hist">
          <div className="scv-head">
            <span>THIS TRADING DAY</span>
            <span />
            <span className="scv-num">VOL</span>
            <span className="scv-num">CVD</span>
            <span className="scv-num">Δ PTS</span>
          </div>
          {history.today.map((row) => (
            <HistRow key={row.key} row={row} cvd={cvdOf(row)} scale={scale} block="today" />
          ))}
          <div className="scv-head">
            <span>
              {killzone ?? '—'} ·{' '}
              {history.prior.length > 0 ? `LAST ${history.prior.length}` : 'NO PRIOR SESSIONS RETAINED'}
            </span>
            <span />
            <span />
            <span />
            <span />
          </div>
          {history.prior.map((row) => (
            <HistRow key={row.key} row={row} cvd={row.cvd} scale={scale} block="prior" />
          ))}
        </div>
      )}
    </ModuleCard>
  );
}
