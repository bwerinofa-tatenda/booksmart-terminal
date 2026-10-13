/**
 * `BiasCard` (K17, K33, K48, M11 to M13, M17, W1 to W7) — the BIAS column: the frame,
 * the run, and the answer with its reasons and the facts behind them.
 *
 * It reads no store, no data source and no clock: `view` carries every time-dependent
 * text, and the page builds it again each second.
 */

import { Fragment, useEffect, useState } from 'react';
import { Chip } from '../../../components/Chip';
import { Seg } from '../../../components/Seg';
import type { SegOption } from '../../../components/Seg';
import type { biasView } from '../intelView';
import { sessionNameAt, sastHm } from '../intelTime';
import {
  BIAS_QUERY_FAILED,
  frameLabel,
  LOADING_ANSWER,
  noValidAnswer,
  noValidAnswerAtOpen,
  noValidAnswerOnDemand,
  runAtOpenDidNotFinish,
  runDidNotFinish,
  RUN_ON_DEMAND_DID_NOT_FINISH,
} from '../wording';
import type { BiasFrame } from '../wording';
import type { OutlookFact, OutlookRun } from './outlookRun';

type View = ReturnType<typeof biasView>;

type ReadStatus = 'idle' | 'loading' | 'done' | 'error';

const FRAMES: readonly BiasFrame[] = ['30m', '4h', 'session', 'day'];

/** The mockup's own hints for 30m and 4H (`:686`, `:724`); the other two follow their shape. */
const HINTS: Readonly<Record<BiasFrame, string>> = {
  '30m': 'The last closed 30m candle carries the answer, with 15m, 1h and 4h around it.',
  '4h': 'The last closed 4h candle carries the answer, with 1h and day around it.',
  session:
    'The session that just closed carries the answer, with the day and the sessions before it around it.',
  day: 'The trading day since the 18:00 New York open carries the answer, read through its sessions. It runs on demand only.',
};

const HEADS: Readonly<Record<'LONG' | 'SHORT' | 'NONE', string>> = {
  LONG: '▲ Longs only',
  SHORT: '▼ Shorts only',
  NONE: '○ Stand aside',
};

/** How many of the three pips a stored confidence fills (`:1008`). */
const PIPS: Readonly<Record<'LOW' | 'MEDIUM' | 'HIGH', number>> = { LOW: 1, MEDIUM: 2, HIGH: 3 };

const FLASH_MS = 1600;

function verdictClass(permission: string): string {
  if (permission === 'LONG') return 'itl-verdict itl-L';
  if (permission === 'SHORT') return 'itl-verdict itl-S';
  return 'itl-verdict itl-N';
}

function glyphClass(glyph: string | null): string {
  if (glyph === '▲') return 'itl-up';
  if (glyph === '▼') return 'itl-dn';
  return '';
}

interface Entry {
  text: string;
  facts: string[];
}

function leanWord(lean: string | null): string {
  if (lean === 'UP') return 'UP';
  if (lean === 'DOWN') return 'DOWN';
  return 'NONE';
}

function leanClass(lean: string | null): string {
  if (lean === 'UP') return 'itl-up';
  if (lean === 'DOWN') return 'itl-dn';
  return '';
}

function factDomId(id: string): string {
  return `intel-fact-${id}`;
}

/** W3 for a scheduled run, W4 for a run on demand. */
function noAnswerText(run: OutlookRun): string {
  if (run.trigger === 'on_demand' || run.closeAt === null) {
    return noValidAnswerOnDemand(sastHm(run.asOf));
  }
  if (run.frame === 'session') return noValidAnswerAtOpen(sessionNameAt(run.closeAt), sastHm(run.asOf));
  return noValidAnswer(sastHm(run.closeAt), sastHm(run.asOf));
}

/** W6 for a scheduled run, W7 for a run on demand. */
function didNotFinishText(run: OutlookRun): string {
  if (run.trigger === 'on_demand' || run.closeAt === null) return RUN_ON_DEMAND_DID_NOT_FINISH;
  if (run.frame === 'session') return runAtOpenDidNotFinish(sessionNameAt(run.closeAt));
  return runDidNotFinish(sastHm(run.closeAt));
}

/** W5 as stored; a run that couldn't start for no stated reason reads as W6 or W7. */
function unavailableText(run: OutlookRun): string {
  return run.error === null ? didNotFinishText(run) : run.error;
}

/** 'via {model} • {head}', leaving out a part the run didn't store, separator with it. */
function bylineOf(run: OutlookRun): string | null {
  const parts = [run.model === null ? null : `via ${run.model}`, run.facts === null ? null : run.facts.head]
    .filter((part): part is string => part !== null && part !== '');
  return parts.length === 0 ? null : parts.join(' • ');
}

/** The mockup's chip (`:944-960`): it opens the sheet, then marks and scrolls to the fact. */
function FactChip({ id, onFamily, onOpen }: { id: string; onFamily: (f: string | null) => void; onOpen: (id: string) => void }) {
  const family = id.slice(0, 1);
  return (
    <button
      type="button"
      className="itl-fc"
      aria-label={`Open fact ${id}`}
      onClick={() => onOpen(id)}
      onPointerEnter={() => onFamily(family)}
      onPointerLeave={() => onFamily(null)}
      onFocus={() => onFamily(family)}
      onBlur={() => onFamily(null)}
    >
      {id}
    </button>
  );
}

function FoldButton({
  open,
  word,
  count,
  onToggle,
}: {
  open: boolean;
  word: string;
  count: string;
  onToggle: () => void;
}) {
  return (
    <button type="button" className="itl-fold" aria-expanded={open} onClick={onToggle}>
      <span className="itl-tri">{open ? '▾' : '▸'}</span>
      <span>{word}</span>
      <span className="itl-cnt">{count}</span>
      <span className="itl-act">{open ? 'HIDE' : 'SHOW'}</span>
    </button>
  );
}

function ReasonList({
  word,
  entries,
  list,
  onFamily,
  onOpen,
}: {
  word: string;
  entries: readonly Entry[];
  list?: string;
  onFamily: (family: string | null) => void;
  onOpen: (id: string) => void;
}) {
  return (
    <Fragment>
      <span className="itl-k">{word}</span>
      <ul className={list === undefined ? 'itl-rs' : `itl-rs ${list}`}>
        {entries.map((entry) => (
          <li key={entry.text}>
            <span>
              {entry.text}{' '}
              {entry.facts.map((id) => (
                <FactChip key={id} id={id} onFamily={onFamily} onOpen={onOpen} />
              ))}
            </span>
          </li>
        ))}
      </ul>
    </Fragment>
  );
}

/**
 * The answered run's body (`:349-369`): the verdict, the confidence, the since line,
 * the summary, the Reasoning fold, the byline, the disclaimer and the Facts fold.
 *
 * The `key` of the page's run resets both folds to their defaults, which a prop change
 * alone would not (M17).
 */
function Answer({
  run,
  since,
  onFamily,
}: {
  run: OutlookRun;
  since: string | null;
  onFamily: (family: string | null) => void;
}) {
  const answer = run.answer;
  const [reasoning, setReasoning] = useState(true);
  const [factsOpen, setFactsOpen] = useState(false);
  const [flash, setFlash] = useState<string | null>(null);

  useEffect(() => {
    if (flash === null) return;
    const el = document.getElementById(factDomId(flash));
    el?.scrollIntoView({ block: 'nearest' });
    const timer = window.setTimeout(() => setFlash(null), FLASH_MS);
    return () => window.clearTimeout(timer);
  }, [flash]);

  if (answer === null) return <p className="itl-sum">{BIAS_QUERY_FAILED}</p>;

  const facts = run.facts;
  const sheet = facts === null ? [] : facts.facts;
  const forReason = answer.reasons.filter((r) => r.stance === 'FOR');
  const against = answer.reasons.filter((r) => r.stance === 'AGAINST');
  const wouldChange = answer.wouldChange;
  const permission = run.permission ?? 'NONE';
  const confidence = run.confidence ?? 'LOW';
  const filled = PIPS[confidence] ?? 1;
  const byline = bylineOf(run);
  const openFact = (id: string) => {
    setFactsOpen(true);
    setFlash(id);
  };

  return (
    <Fragment>
      <div className={verdictClass(permission)}>
        <span className="itl-hl1">{HEADS[permission]}</span>
        <span className="itl-cf">
          <span className="itl-k">confidence</span>
          <span className="itl-pips" aria-hidden="true">
            <i className={filled > 0 ? 'itl-f' : undefined} />
            <i className={filled > 1 ? 'itl-f' : undefined} />
            <i className={filled > 2 ? 'itl-f' : undefined} />
          </span>
          <span className="itl-cword">{confidence}</span>
        </span>
      </div>
      {since !== null && <div className="itl-since">{since}</div>}
      <p className="itl-sum">{answer.summary}</p>
      <FoldButton
        open={reasoning}
        word="Reasoning"
        count={`${forReason.length} for · ${against.length} against · ${wouldChange.length} would change it`}
        onToggle={() => setReasoning(!reasoning)}
      />
      {reasoning && (
        <div className="itl-foldin">
          <ReasonList word="Reasons for" entries={forReason} onFamily={onFamily} onOpen={openFact} />
          <ReasonList word="Reasons against" entries={against} list="itl-against" onFamily={onFamily} onOpen={openFact} />
          <ReasonList
            word="What would change it"
            entries={wouldChange}
            list="itl-chg"
            onFamily={onFamily}
            onOpen={openFact}
          />
        </div>
      )}
      {byline !== null && <div className="itl-byline">{byline}</div>}
      <p className="itl-discl">
        Decision support only. Confidence measures how consistently the facts agree, not the
        chance of a winning trade.
      </p>
      {facts !== null && (
        <Fragment>
          <FoldButton
            open={factsOpen}
            word="Facts"
            count={`${sheet.length} on the fact sheet`}
            onToggle={() => setFactsOpen(!factsOpen)}
          />
          {factsOpen && (
            <FactSheet facts={facts.facts} flash={flash} />
          )}
        </Fragment>
      )}
    </Fragment>
  );
}

/** The fact sheet's rows (`:1024-1031`): the id, its lean, and the text. */
function FactSheet({ facts, flash }: { facts: readonly OutlookFact[]; flash: string | null }) {
  return (
    <ul className="itl-flist" aria-label="Facts">
      {facts.map((fact) => (
        <li
          key={fact.id}
          id={factDomId(fact.id)}
          className={fact.id === flash ? 'itl-fact itl-flash' : 'itl-fact'}
        >
          <b>{fact.id}</b>
          <i className={leanClass(fact.lean)}>{leanWord(fact.lean)}</i>
          <span>{fact.text}</span>
        </li>
      ))}
    </ul>
  );
}

/** A run with no answer (M12): W3 or W4, and the fact sheet already open (W3). */
function NoAnswer({ run }: { run: OutlookRun }) {
  const [open, setOpen] = useState(true);
  const facts = run.facts;
  if (facts === null) return <p className="itl-sum">{noAnswerText(run)}</p>;
  return (
    <Fragment>
      <p className="itl-sum">{noAnswerText(run)}</p>
      <FoldButton
        open={open}
        word="Facts"
        count={`${facts.facts.length} on the fact sheet`}
        onToggle={() => setOpen(!open)}
      />
      {open && <FactSheet facts={facts.facts} flash={null} />}
    </Fragment>
  );
}

/** Which of the five bodies the card is showing; the run's own status picks three of them. */
function Body({
  view,
  run,
  runStatus,
  listStatus,
  onFamily,
}: {
  view: View;
  run: OutlookRun | null;
  runStatus: ReadStatus;
  listStatus: ReadStatus;
  onFamily: (family: string | null) => void;
}) {
  if (view.shown === null) {
    if (listStatus === 'idle' || listStatus === 'loading') {
      return <p className="itl-sum">{LOADING_ANSWER}</p>;
    }
    if (listStatus === 'error') return <p className="itl-sum">{BIAS_QUERY_FAILED}</p>;
    return <p className="itl-sum">{view.empty ?? LOADING_ANSWER}</p>;
  }
  if (run === null) {
    return (
      <p className="itl-sum">{runStatus === 'error' ? BIAS_QUERY_FAILED : LOADING_ANSWER}</p>
    );
  }
  if (run.status === 'answered') {
    return <Answer key={run.id} run={run} since={view.since} onFamily={onFamily} />;
  }
  if (run.status === 'no_answer') return <NoAnswer key={run.id} run={run} />;
  if (run.status === 'unavailable') return <p className="itl-sum">{unavailableText(run)}</p>;
  return <p className="itl-sum">{didNotFinishText(run)}</p>;
}

/** The switch's own options: the frame's name, then the glyph its newest run answered (M11). */
function frameOptions(glyphs: View['glyphs']): SegOption<BiasFrame>[] {
  return FRAMES.map((value) => {
    const glyph = glyphs[value];
    return {
      value,
      label: (
        <>
          {frameLabel(value)}
          {glyph !== null && <i className={glyphClass(glyph)}>{glyph}</i>}
        </>
      ),
    };
  });
}

export function BiasCard({
  frame,
  view,
  run,
  runStatus,
  listStatus,
  symbol,
  contract,
  onFrame,
  onGenerate,
  onFamily,
}: {
  frame: BiasFrame;
  view: View;
  run: OutlookRun | null;
  runStatus: ReadStatus;
  listStatus: ReadStatus;
  symbol: string;
  contract: string;
  onFrame: (frame: BiasFrame) => void;
  onGenerate: () => void;
  onFamily: (family: string | null) => void;
}) {
  const waiting = view.buttonText === 'GENERATING…';
  return (
    <section className="itl-biascol" aria-label="Bias">
      <div className="itl-bhead">
        <h2>BIAS</h2>
        <Chip k={symbol}>{run?.contract ?? contract}</Chip>
        <Seg
          ariaLabel="Bias frame"
          className="itl-big"
          options={frameOptions(view.glyphs)}
          value={frame}
          onChange={onFrame}
        />
      </div>
      <div className="itl-panel">
        <div className="itl-hd">
          <span className="itl-frame">{view.title}</span>
          <span className="itl-hint">{HINTS[frame]}</span>
        </div>
        <div className="itl-bd">
          <div className="itl-genrow">
            <button
              type="button"
              className="itl-gen"
              disabled={!view.canGenerate}
              onClick={onGenerate}
            >
              {view.buttonText}
            </button>
            <span className={waiting ? 'itl-gstat itl-busy' : 'itl-gstat'} role="status">
              {view.status}
            </span>
            {view.next !== null && <span className="itl-next">{view.next}</span>}
          </div>
          <div className={waiting ? 'itl-livebody itl-wait' : 'itl-livebody'}>
            <Body view={view} run={run} runStatus={runStatus} listStatus={listStatus} onFamily={onFamily} />
          </div>
        </div>
      </div>
    </section>
  );
}
