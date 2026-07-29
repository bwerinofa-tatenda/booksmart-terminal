/**
 * RegimeSignatureTable — the body of #m-regime-transitions.
 *
 * Each row is a SIGNATURE (`BALANCED → DRIFT_UP · PRICE 15m`), not an occurrence, and its
 * columns are that signature's track record over the loaded window. The card used to be a
 * chronological ribbon; a chronological record answers "what happened", while a trader here is
 * asking "is there an edge now, which way, do I trust it" — 60-odd markers a week collapse to
 * a handful of rows with a base rate attached (operator ruling, 2026-07-27).
 *
 * Defaults to the current label's EXITS, because only a transition out of where you are can
 * happen next. Everything else is history rather than possibility, and is one toggle away.
 *
 * Two columns are honestly thin. `held_minutes` is only written for transitions the detector
 * saw the START of (#109), with no backfill possible, so MED HELD carries its own `n` and a
 * signature with no measured hold reads "—" rather than borrowing a number from somewhere. Same
 * for CHECKS: the detector grades entries into a directional label, not returns to BALANCED, so
 * an ungraded signature shows "—" instead of three empty circles that would read as "all failed".
 */

import { Fragment, useState } from 'react';
import { fmtSigned } from '../../products/format';
import { priceCell, volCell } from './regimeCells';
import { fmtHold, regimeGlyph, regimeGradeClass } from './regimeTransition';
import type { RegimeSignature, RegimeSignatureChecks, RegimeSignatureInstance } from './regimeSignature';
import { noiseFloorMinutes } from './regimeSignature';

/** Rows shown before the fold — the exits-from-current filter naturally lands near this, so it
 *  is the natural size of the answer rather than an arbitrary truncation of the record. */
const FOLD = 5;

function stamp(epochSeconds: number | null): string {
  if (epochSeconds == null) return '—';
  const d = new Date(epochSeconds * 1000);
  return d.toLocaleString('en-GB', {
    day: '2-digit',
    month: 'short',
    hour: '2-digit',
    minute: '2-digit',
    hour12: false,
  });
}

/** One label rendered exactly as the Regime Monitor renders it, so the same regime never reads
 *  two different ways on one page. */
function Label({ axis, label }: { axis: string; label: string }) {
  const cell = axis === 'PRICE' ? priceCell(label) : volCell(label);
  return (
    <span className={`rs-lbl ${cell.cls}`}>
      {cell.glyph && <span className="rs-gly">{cell.glyph} </span>}
      {cell.label}
    </span>
  );
}

/**
 * The compact check summary. A dot is filled when that check passed in the MAJORITY of the
 * signature's graded instances — the question the column answers is "when this fires, does C1
 * usually confirm it", which is a rate, not a single event. The exact fraction is in the title,
 * and the instance list below carries every individual verdict.
 *
 * The dots are DRAWN in CSS, not typed. `●` (U+25CF) and `○` (U+25CB) are different glyphs with
 * different metrics, so as text a passed check rendered visibly larger than a failed one and the
 * column read as a size ranking rather than three equal verdicts. One box, one radius, fill is
 * the only thing that varies.
 */
function Checks({ checks }: { checks: RegimeSignatureChecks | null }) {
  if (checks === null) {
    return (
      <span className="rs-dim" title="no graded instance — the detector grades entries into a directional label, not returns to BALANCED">
        —
      </span>
    );
  }
  const dots: [string, number][] = [
    ['C1 vol', checks.c1],
    ['C3 flow', checks.c3],
    ['C4 brief', checks.c4],
  ];
  return (
    <span className="rs-dots">
      {dots.map(([label, passed]) => (
        <span
          key={label}
          className={passed * 2 >= checks.n ? 'rs-dot on' : 'rs-dot'}
          title={`${label}: passed ${passed}/${checks.n} graded`}
        />
      ))}
    </span>
  );
}

function Instance({ inst, axis }: { inst: RegimeSignatureInstance; axis: string }) {
  const conj = inst.conjunction;
  return (
    <div className="rs-inst-row num">
      <span className={`rs-inst-gly ${regimeGradeClass(inst.grade)}`}>
        {regimeGlyph(inst.kind, inst.direction)}
      </span>
      <span className="rs-inst-when">{stamp(inst.createdAt)}</span>
      <span className="rs-inst-mag">{inst.magnitude != null ? `${fmtSigned(inst.magnitude, 1)} pts` : '—'}</span>
      <span className="rs-inst-vol">{axis === 'VOL' ? '' : `vol ${inst.volRegime ?? '—'}`}</span>
      <span className="rs-inst-held">held {fmtHold(inst.heldMinutes)}</span>
      <span className="rs-inst-conj">
        {conj ? (
          <>
            <span className={conj.c1Vol ? 'rt-ck ok' : 'rt-ck no'}>{conj.c1Vol ? '✓' : '✗'} C1</span>
            <span className={conj.c3Flow ? 'rt-ck ok' : 'rt-ck no'}>{conj.c3Flow ? '✓' : '✗'} C3</span>
            <span className={conj.c4Brief ? 'rt-ck ok' : 'rt-ck no'}>{conj.c4Brief ? '✓' : '✗'} C4</span>
          </>
        ) : (
          <span className="rs-dim">ungraded</span>
        )}
      </span>
      {inst.advisorySent && (
        <span className="rs-inst-adv" title="advisory sent">
          ✉
        </span>
      )}
    </div>
  );
}

function Row({ sig }: { sig: RegimeSignature }) {
  const [open, setOpen] = useState(false);
  const floor = noiseFloorMinutes(sig.window);
  return (
    <>
      <button
        type="button"
        className={`rs-row${open ? ' open' : ''}`}
        aria-expanded={open}
        onClick={() => {
          setOpen((v) => !v);
        }}
      >
        <span className="rs-sig">
          <Label axis={sig.axis} label={sig.previousLabel} />
          <span className="rs-arrow">→</span>
          <Label axis={sig.axis} label={sig.newLabel} />
          <span className="rs-pair">
            · {sig.axis} {sig.window}
          </span>
        </span>
        <span className="rs-num num">{sig.fires}</span>
        <span className="rs-num num">
          {sig.heldN > 0 ? (
            <>
              {fmtHold(sig.medianHeld)} <span className="rs-n">n={sig.heldN}</span>
            </>
          ) : (
            <span className="rs-dim" title="no instance of this signature has a measured hold yet — held_minutes is written forward from #109 only and cannot be backfilled">
              —
            </span>
          )}
        </span>
        <span className="rs-num num">
          {sig.heldN > 0 && floor != null ? (
            <span title={`held past ${floor}m — this signature's own window`}>
              {sig.pastFloor}/{sig.heldN}
            </span>
          ) : (
            <span className="rs-dim">—</span>
          )}
        </span>
        <Checks checks={sig.checks} />
      </button>
      {open && (
        <div className="rs-inst">
          {sig.instances.map((inst, i) => (
            <Instance key={`${inst.createdAt ?? 'x'}|${i}`} inst={inst} axis={sig.axis} />
          ))}
        </div>
      )}
    </>
  );
}

export function RegimeSignatureTable({
  signatures,
  exitsOnly,
  onExitsOnlyChange,
  exitsAvailable,
}: {
  signatures: readonly RegimeSignature[];
  exitsOnly: boolean;
  onExitsOnlyChange: (v: boolean) => void;
  /** False in RANGE mode / with no ladder frame — the filter has no live label to filter on. */
  exitsAvailable: boolean;
}) {
  const [showAll, setShowAll] = useState(false);
  const visible = showAll ? signatures : signatures.slice(0, FOLD);
  const hidden = signatures.length - visible.length;

  return (
    <div className="rs-table">
      <div className="rs-filter">
        {exitsAvailable && (
          <button
            type="button"
            className={`rs-tog${exitsOnly ? ' on' : ''}`}
            onClick={() => {
              onExitsOnlyChange(!exitsOnly);
            }}
            title="only transitions OUT of the label currently in force — the only ones that can happen next"
          >
            EXITS FROM CURRENT
          </button>
        )}
        <span className="rs-count num">
          {signatures.length} signature{signatures.length === 1 ? '' : 's'}
        </span>
      </div>
      <div className="rs-head">
        <span>SIGNATURE</span>
        <span className="rs-num">FIRES</span>
        <span className="rs-num">MED HELD</span>
        <span className="rs-num">&gt; FLOOR</span>
        <span>CHECKS</span>
      </div>
      {visible.map((sig) => (
        <Fragment key={sig.key}>
          <Row sig={sig} />
        </Fragment>
      ))}
      {(hidden > 0 || showAll) && (
        <button
          type="button"
          className="rs-more"
          onClick={() => {
            setShowAll((v) => !v);
          }}
        >
          {showAll ? 'SHOW TOP 5' : `SHOW ALL — ${hidden} MORE`}
        </button>
      )}
    </div>
  );
}
