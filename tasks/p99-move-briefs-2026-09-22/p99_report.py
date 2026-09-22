"""Build docs/narrative-p99-moves-2026-09-22.md from the p99.sql export.

Run p99.sql first and leave its output beside this file as p99.json:

    Get-Content p99.sql -Raw | docker compose --env-file .env.prod -p booksmart `
        exec -T timescaledb psql -U booksmart -d booksmart -q > p99.json
"""

import json
import re
from datetime import datetime
from pathlib import Path

SP = Path(__file__).parent
OUT = SP.parents[1] / "docs" / "narrative-p99-moves-2026-09-22.md"
PLACEHOLDER = re.compile(r"\[\[([^\[\]]*)\]\]")
_export = SP.joinpath("p99.json").read_text(encoding="utf-8-sig").splitlines()
rows = [json.loads(line) for line in _export if line.strip()]


def unescape(s):
    # COPY TO STDOUT doubles the backslash of every JSON newline escape, so undo that first.
    return (s or "").replace("\\r\\n", "\n").replace("\\n", "\n")


def sub(prose, bound):
    bound = bound or {}
    return PLACEHOLDER.sub(lambda m: str(bound.get(m.group(1), f"[[{m.group(1)}]]")), unescape(prose))


def section(digest, name):
    m = re.search(rf"## {name}\n(.*?)(?:\n## |\Z)", unescape(digest), re.S)
    return m.group(1).strip() if m else ""


def mins(a, b):
    fmt = "%Y-%m-%d %H:%M"
    return int((datetime.strptime(a, fmt) - datetime.strptime(b, fmt)).total_seconds() // 60)


rows.sort(key=lambda r: (r["move_start"], r["product"]))
n_acc = sum(1 for r in rows if r["status"] == "accepted")
n_rej = sum(1 for r in rows if r["status"] == "rejected")

o = []
w = o.append

w("# What the briefs were saying into the week's biggest moves: 2026-09-14 to 2026-09-22")
w("")
w("**Question asked by the operator, 2026-09-22:** show the narratives that came in the hour on or")
w("before moves in the 99th percentile, over the time the narrative layer was on, for all three")
w("products.")
w("")
w("**Answer in one paragraph.** There were 12 such moves. Every one of them had a brief inside the")
w("preceding hour, with 4 to 56 minutes of lead. All 12 briefs read the same: BALANCE, NEUTRAL,")
w("WAIT, stand aside. Not one leaned with the move and not one leaned against it. The narrative was")
w(f"actually delivered on {n_acc} of the 12; on the other {n_rej} it was written and then blocked for")
w("writing a digit, so the mech brief went out instead. Both versions are reproduced in full below,")
w("because the blocked ones are still the model's read of that hour. The largest move of the week")
w("hit all three products inside 60 seconds of each other and was the Fed decision, which the")
w("calendar had stored four hours late, so neither layer warned about it.")
w("")
w("---")
w("")
w("## 1. What counts as a move")
w("")
w("A move is the price change over a rolling 30 minute window, measured on every minute bar, as a")
w("percentage of the price 30 minutes earlier. 30 minutes because it is the shorter of the two")
w("horizons the narrative envelope itself pre-declares, and because it is long enough that a single")
w("thin print cannot manufacture one. The 99th percentile is taken per product over the whole window")
w("the layer was on, so the threshold is that product's own week rather than a number carried in")
w("from somewhere else.")
w("")
w("| product | minutes measured | median 30 min move | p99 threshold | largest |")
w("|---|---|---|---|---|")
w("| GC | 7,559 | 0.1045% | **0.6589%** | 1.6241% |")
w("| ES | 7,275 | 0.0387% | **0.3352%** | 1.1199% |")
w("| NQ | 7,095 | 0.0617% | **0.4419%** | 1.2079% |")
w("")
w("Minutes over the threshold are grouped into episodes, merging anything within 31 minutes, so one")
w("move is counted once rather than once per minute it stays extended. The episode's move starts 30")
w("minutes before its first exceedance, which is where the price the move is measured from sits.")
w("")
w("Two things the arithmetic has to get right here, and both would otherwise invent moves:")
w("")
w("- **Returns are computed inside one contract.** ES and NQ rolled from U6 to Z6 during the window.")
w("  Measuring across the roll produced two fake p99 episodes at exactly 2026-09-18 00:00Z, +0.88%")
w("  on ES and +1.01% on NQ, which is the calendar spread and not a move. Partitioning the window")
w("  function by contract removes both.")
w("- **The window needs 25 of its 30 minutes present.** Without that, the first bar after a session")
w("  break compares against a price from the previous session.")
w("")
w("The front month is GCZ6 throughout, ESU6 and NQU6 to 2026-09-18 00:00Z, ESZ6 and NQZ6 after it.")
w("That cut is where the volume moved: on 09-18 ESZ6 traded 1,260,294 against ESU6's 7,074.")
w("")
w("## 2. The 12 moves and the brief that preceded each one")
w("")
w("The brief cadence is hourly, so at most one brief falls in the hour before a move. All 12")
w("episodes matched exactly one, none matched zero.")
w("")
w("| # | product | move window (UTC) | from -> to | move | brief (UTC) | lead | what the trader got | directive |")
w("|---|---|---|---|---|---|---|---|---|")
for n, r in enumerate(rows, 1):
    st = r["status"]
    delivered = {"accepted": "narrative", "rejected": "mech", "provider_failure": "mech"}.get(st, st)
    lead = f'{mins(r["move_start"], r["brief_t"])} min' if r.get("brief_t") else "-"
    w(
        f'| {n} | {r["product"]} | {r["move_start"]} -> {r["peak_t"]} | {r["from_px"]} -> {r["to_px"]} '
        f'| {r["pct"]:+.2f}% | {r.get("brief_t","-")} | {lead} | {delivered} | {r["regime"]}/{r["bias"]}/{r["conviction"]} |'
    )
w("")
n_floor = sum(1 for r in rows if float(r["primary_p"]) == 0.30)
assert all(r["bias"] == "NEUTRAL" and r["conviction"] == "WAIT" for r in rows), "not all 12 are NEUTRAL/WAIT"
w(f"**The directive column is the finding.** All 12 are BALANCE / NEUTRAL / WAIT, and {n_floor} of the 12")
w("carry p=0.30, the floor. That is not a reaction to the moves, and it should not be read as one:")
w("370 of the 402 directives in this window, 92.0%, are NEUTRAL / WAIT. Twelve of twelve is what")
w("that base rate predicts, which is the point. The system said exactly the same thing into the")
w("week's twelve largest moves as it said into every other hour of the week.")
w("")
w(f"**The narrative reached the trader on {n_acc} of the 12.** Across the whole window it is accepted on")
w("84 of 402 attempts, 20.9%, so 2 of 12 is the base rate again rather than a failure specific to")
w("volatile hours. What the other 10 wrote is preserved in the envelope, so it is below as well.")
w("")
w("## 3. Every one of them, in full")
w("")
for n, r in enumerate(rows, 1):
    w(f'### {n}. {r["product"]} {r["pct"]:+.2f}% starting {r["move_start"]}Z')
    w("")
    w(
        f'{r["from_px"]} to {r["to_px"]} on {r["move_instrument"]}, peak {r["peak_t"]}Z, '
        f'{r["mins"]} minute(s) over the p99 threshold, last exceedance {r["last_ex"]}Z.'
    )
    w("")
    w(
        f'Brief {r["brief_t"]}Z on {r["brief_instrument"]}, '
        f'{mins(r["move_start"], r["brief_t"])} minutes before the move started. '
        f'Directive {r["regime"]} / {r["bias"]} / {r["conviction"]}, p={r["primary_p"]}.'
    )
    if r["brief_instrument"].split(":")[0] != r["move_instrument"]:
        w("")
        w(
            f'**Contract mismatch: the brief was computed on {r["brief_instrument"]} while the move '
            f'happened in {r["move_instrument"]}.** The product was still pinned to the expired U6 '
            f'contract at this point.'
        )
    w("")
    if r["status"] == "accepted":
        w("Delivered to the trader:")
        w("")
        for line in sub(r["prose"], r["bound_values"]).strip().splitlines():
            w("> " + line.strip())
        w("")
    else:
        w(f'Narrative **{r["status"]}** (`{r["reason"]}`), so the mech brief went out. Its primary read:')
        w("")
        w("> " + section(r["digest_text"], "PRIMARY HYPOTHESIS").splitlines()[0])
        w("")
        if r.get("prose"):
            w("What the narrator had written for that hour, blocked before delivery:")
            w("")
            for line in sub(r["prose"], r["bound_values"]).strip().splitlines():
                w("> " + line.strip())
            w("")

w("## 4. The Fed decision, which is moves 2, 3 and 4")
w("")
w("The three biggest moves of the week are one event: GC -1.62%, NQ -1.21% and ES -1.12%, the two")
w("index products starting within 60 seconds of each other at 18:04 and 18:05Z.")
w("")
w("`booksmart_data.news_items` holds Federal Funds Rate, the FOMC Statement and the Economic")
w("Projections at **22:00:00+00**, and the Press Conference at 22:30Z. Those stored times are late")
w("by the ET offset, which is the defect already on the register as D575. Taking the four hours off")
w("puts the decision at 18:00Z, and the tape moved at 18:04Z, so the two agree. That last step is an")
w("inference from the known offset rather than a second measurement.")
w("")
w("The consequence is visible in the briefs and it is the same for both layers. The ACTION WINDOW")
w("of every mech brief in the two hours around the decision reads `Next scheduled read in ~60 min.`")
w("and carries no CAUTION line, because as far as the calendar was concerned nothing was due. The")
w("narrator, reading the same calendar, wrote into the ES brief five minutes before the decision")
w("that the next read lands in roughly an hour, ahead of Federal Funds Rate. It named the event and")
w("placed it after the next brief.")
w("")
w("So at the largest move of the week neither layer was wrong about the tape. Both were blind to a")
w("scheduled, maximum-impact event that was four minutes away, and the cause is upstream of both.")
w("")
w("## 5. What this answers, and what it does not")
w("")
w("It answers what the briefs were saying into the week's largest moves: stand aside, in 12 cases")
w("out of 12, in both layers, at the floor probability. It does not show the narrative layer being")
w("worse than the mech here. On these 12 the two agree by construction, because the validator")
w("rejects any narrative whose regime differs or whose lean opposes the directive, so the narrative")
w("could only ever have restated WAIT in prose.")
w("")
w("The comparison of the two layers on content, where they do differ, is")
w("`docs/narrative-brief-evaluation-2026-09-20.md`.")
w("")
w("---")
w("")
w("## Premises")
w("")
w("| Claim | Label | Evidence | Date |")
w("|---|---|---|---|")
w("| p99 of the 30 minute move is 0.6589% GC, 0.3352% ES, 0.4419% NQ over 7,559 / 7,275 / 7,095 minutes | measured | `percentile_cont(0.99)` over `public.minute_bars`, window partitioned by contract, `nbars >= 25` | 2026-09-22 |")
w("| 12 p99 episodes, each preceded by exactly one brief inside the hour | measured | episode grouping with a 31 minute merge, left joined to `staging_mech_directives` on `generated_at` in (move_start - 60 min, move_start] | 2026-09-22 |")
w("| All 12 directives are BALANCE / NEUTRAL / WAIT | measured | the `regime`, `bias`, `conviction` columns of those 12 rows | 2026-09-22 |")
w("| 370 of 402 directives in the window, 92.0%, are NEUTRAL / WAIT | measured | `group by bias, conviction` over the window, the control for the row above | 2026-09-22 |")
w("| The narrative was delivered on 2 of the 12; the base rate is 84 of 402, 20.9% | measured | `narrative_envelope->>'status'` on the same rows and over the window | 2026-09-22 |")
w("| Measuring returns across the ES and NQ roll invents two p99 episodes at 2026-09-18 00:00Z | measured | the same query partitioned by product rather than by contract, which returned them; ESZ6 volume 1,260,294 against ESU6 7,074 on 09-18 | 2026-09-22 |")
w("| Federal Funds Rate, the FOMC Statement and the Economic Projections are stored at 22:00Z on 2026-09-16 | measured | `select title, event_time, impact from booksmart_data.news_items where event_time >= '2026-09-16' and event_time < '2026-09-17 06:00'` | 2026-09-22 |")
w("| The decision therefore landed at 18:00Z, four minutes before the move | mechanism | the stored time less the ET offset of D575; the move start of 18:04Z is the measured half | 2026-09-22 |")
w("| No mech brief around the decision carried a CAUTION line | measured | `substring(digest_text from '## ACTION WINDOW...')` on the six briefs from 16:55 to 18:05Z | 2026-09-22 |")
w("| An accepted narrative cannot carry a regime or lean that differs from the directive | mechanism | `src/booksmart/ai/narrative_validator.py`, the `regime_mismatch` and `lean_contradicts_bias` checks | 2026-09-20 |")
w("| ES and NQ briefs were still computed on the expired U6 contract after the market rolled | observed | `brief_instrument` is `NQU6:CME` on move 10 while the move is in NQZ6 | 2026-09-22 |")
w("")

OUT.write_text("\n".join(o), encoding="utf-8")
print("wrote", OUT, len(o), "lines")
print("accepted:", n_acc, "rejected:", n_rej)
