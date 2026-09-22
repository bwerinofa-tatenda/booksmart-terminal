# D586: the numeral gate counts the digits in the placeholder name

**Status: APPLIED 2026-09-22.** Red `5be4eff2`, green `bb43882d`, both mutants below applied and
killed, `8265 passed, 1 skipped, 26 deselected` and ruff clean uncached. The operator took my
recommendation to land it with `AI_NARRATIVE_ENABLED` left off (`tasks/operator-rulings.md`,
2026-09-22, D298: the recommendation stays mine). **It changes nothing in production**: the layer is
off, so `_narrate` is never reached, and this is a `src/` change that reaches no container until the
next image build. The blast-radius section below was written against the flag being ON and is
superseded; see its own note.

## Root cause

`src/booksmart/ai/narrative_validator.py:35`

```python
if any(ch.isnumeric() for ch in prose):
    return Verdict(False, "numeral")
```

runs on the raw prose, two lines before the placeholder loop at `:37` has looked at anything. The
model is told to write no digits and to reach for `[[token]]` instead. Nine of the tokens
`narrative.py` binds carry a digit in their own name: `alt1_bias`, `alt1_p`, `alt1_activation`,
`alt2_bias`, `alt2_p`, `alt2_activation` (`narrative.py:76-81`), `trend_1h`, `trend_30m`, `vol_30m`
(`:42-44`). Those are the tokens for the two alternative scenarios and the trend labels, so a
narrative that mentions either fails the gate however obediently it was written.

## The measurement

`envelope_census.sql` then `envelope_census.py`, over all 405 envelopes since the layer went live
at 2026-09-14T16:36Z.

| | n | share of attempts |
|---|---|---|
| accepted | 84 | 20.7% |
| rejected | 308 | 76.0% |
| provider failure | 13 | 3.2% |

Of the 308 rejections: `numeral` 279, `unparseable_reply` 28, `unknown_placeholder:lean` 1.

**Of the 279 `numeral` rejections, 278 contain no numeric character once the `[[...]]` tokens are
removed.** One is a real typed digit. So the defect is 90.3% of every rejection and 68.6% of every
attempt. Counts of the offending token across those 278: `alt2_activation` 234,
`alt1_activation` 131, `alt1_bias` 57, `trend_1h` 44, `alt2_bias` 42, `trend_30m` 31, `alt1_p` 15,
`alt2_p` 11, `vol_30m` 4.

Replaying the other checks over the stored envelopes, all 278 clear the delimiter, placeholder and
regime checks as well. `lean` is not stored, so `lean_contradicts_bias` cannot be replayed and can
only lower the figure: **at most 362 of 405, 89.4%, would have been accepted.**

**Ruled out: the prompt telling the model to write numbers.** The 278 wrote none.
**Ruled out: an unbound token.** Every token in all 278 is present in that row's `bound_values`.
**Ruled out: a non-ASCII numeral such as a fraction glyph**, which `isnumeric()` also catches and
`tests/ai/test_narrative_validator.py:132-143` pins. The offending characters are the ASCII `1`,
`2`, `3` and `0` inside the token names.

## Why the existing suite cannot see it

`tests/ai/test_narrative_validator.py:13` is `BOUND = {"front_dte": "3", "front_root": "OG2"}`.
Neither name carries a digit, and `test_code_rendered_placeholder_is_accepted` uses `[[front_dte]]`.
The suite was written against a bound map that cannot expose the defect, while the real one has nine
names that do. The values carry digits; the names are what the gate reads.

## The fix

```diff
--- a/src/booksmart/ai/narrative_validator.py
+++ b/src/booksmart/ai/narrative_validator.py
@@
     prose = result.prose
     if _DIRECTIVE_DELIMITER.search(prose):
         return Verdict(False, "directive_delimiter")
-    if any(ch.isnumeric() for ch in prose):
+    # The gate is on digits the MODEL wrote. A bound token's own name may carry one
+    # (alt2_activation, trend_30m), so the tokens come out before the scan.
+    if any(ch.isnumeric() for ch in PLACEHOLDER.sub("", prose)):
         return Verdict(False, "numeral")
     for name in PLACEHOLDER.findall(prose):
         if name not in bound:
             return Verdict(False, f"unknown_placeholder:{name}")
```

The unknown-placeholder check still reads the unstripped prose, so `[[4300]]` is refused as an
unbound name rather than slipping through. The order matters: stripping first and scanning the
remainder keeps a typed digit outside a token a `numeral` rejection, which is what the gate is for.

## The red test

Append to `tests/ai/test_narrative_validator.py`, and widen `BOUND` at `:13` to carry a name with a
digit so the rest of the suite stops being blind to this:

```python
def test_digit_in_a_bound_placeholder_name_is_not_a_model_numeral():
    """A token the prompt told the model to use must not trip the gate on its own name."""
    bound = dict(BOUND, alt2_activation="VALUE_ACCEPT:BELOW@VAL", trend_30m="BALANCED")
    prose = "Stand aside until [[alt2_activation]] fires, with the tape [[trend_30m]]."
    verdict = validate(_result(prose), _directive(), bound)
    assert verdict.accepted, verdict


def test_a_typed_digit_beside_a_bound_token_is_still_rejected():
    """Stripping the tokens must not stop the gate seeing a digit the model wrote."""
    bound = dict(BOUND, alt2_activation="VALUE_ACCEPT:BELOW@VAL")
    verdict = validate(_result("Wait 20 minutes for [[alt2_activation]]."), _directive(), bound)
    assert (verdict.accepted, verdict.reason) == (False, "numeral"), verdict
```

**Red confirmed 2026-09-22**, at `5be4eff2`: `1 failed, 21 passed`, on
`where False = Verdict(accepted=False, reason='numeral').accepted`. ⚠️ **This paragraph said
`2 failed` and that was wrong, corrected on the run that landed it.** The second test cannot fail on
the unfixed tree, because the unfixed gate rejects every digit and that is exactly what it asserts;
the next sentence of this paragraph already said so, so the file contradicted itself. It is a guard
against the fix becoming a deletion of the gate, and it goes red only under the second mutant.

**Both mutants applied and killed 2026-09-22.** Drop `PLACEHOLDER.sub("", ...)` back to `prose`:
`1 failed`, `test_digit_in_a_bound_placeholder_name_is_not_a_model_numeral`. Replace the check with
`False`: `6 failed`, the new guard among them with the four non-ASCII arms and the typed-numeral
test. Each reverted with `git checkout --` against the committed fix, never against an uncommitted
one.

**`BOUND` at `:13` was widened as this section asked**, with `trend_30m` rather than a second value,
so the shared fixture carries a digit-bearing NAME and the rest of the file stops being blind. The
two tests still bind their own arrange, which is where the reader needs it.

**Green confirmed the same day without editing the tracked file**, by compiling the module from a
patched string and calling `validate` out of that namespace. Three arms, all as stated above:

```
bound token with a digit in its name : Verdict(accepted=True, reason='')
typed digit beside a bound token     : Verdict(accepted=False, reason='numeral')
a number disguised as a token        : Verdict(accepted=False, reason='unknown_placeholder:4300')
```

## Blast radius if applied

`validate` is called once, from `orchestrator.py` `_narrate`. Nothing else imports it. No schema, no
migration, no config, no `.env`. It ships on a rebuild and deploy like any `src/` change; it is not
on either live bind mount.

⚠️ **SUPERSEDED 2026-09-22, and the precondition is what moved rather than the reasoning.** This
paragraph read: roughly four times as many Telegram briefs become the model's paragraph instead of
the mech's sectioned digest, `docs/narrative-brief-evaluation-2026-09-20.md` measured that swap as a
net loss on all three of informative, actionable and useful, so landing this fix alone makes the
product worse. That was correct with the flag ON. D587 turned it off, so `_narrate` is unreachable
and acceptance is not 89.4% but zero attempts. **Every sentence of it comes back the moment the flag
does**, together with the correction below, so read it as the condition on re-enabling rather than
as history.

🔑 **And the verdict it cites is narrower than it was stated.** That document measured the 84
ACCEPTED envelopes, and `validate` runs `regime_mismatch` and `lean_contradicts_bias` last, so an
accepted narrative cannot disagree with the mech. The accepted population is filtered to agreement
by construction, which makes the finding closer to *prose that agrees with the mech adds little*
than to *the narrative layer is worse*. The twelve briefs the operator read useful were rejected on
`numeral`, which fires before both of those checks, so they were never tested for disagreement at
all. Re-run that evaluation against an unfiltered population before the swap is judged again.

**Reverting** is a revert of the green commit.
