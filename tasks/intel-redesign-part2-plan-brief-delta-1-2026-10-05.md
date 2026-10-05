# Intel redesign, part 2: delta 1 to the planner's brief

Written on 2026-10-05 by session `booksmart-terminal-dd`, while the planner runs. The operator
answered the four items of section 7 of `tasks/intel-redesign-part2-plan-brief-2026-10-05.md` at
2026-10-05T07:23:02Z. The brief isn't edited. Where it and this file differ, this file wins.

The operator, verbatim:

<!-- vale off -->
> decisions: 1. i was about to put that in my last message but i noticed the mock allows you to switch between running every hour and running every 30m and i decided to keep it that way 2. these decisions are answered in the project I pasted here in the first message, by the way you are copying the business logic(bias generation prompt routing etc) as is from that app, 3. briefs are removed(i already answered this), 4. ill go with your recommendation the wording is what a trader would read in a live session so it must be useful and appropriate to that extent
<!-- vale on -->

"The project I pasted here in the first message" is the half-hour chime application,
`C:\Users\Tatenda Bwerinofa\Projects\halfhour-chime`.

Put each of the four under the plan's DECIDED as the operator's, with that stamp, and take the
matching items out of OPEN. The readings below are the dispatching session's; keep them marked as
readings.

## 1. The switch between the two cadences stays

This replaces item 1 of section 7. The product keeps the switch that the mockup has: the
specialists run on the hour, or on every 30m close, and the trader switches between the two.

Readings:

- It is a real switch of how often the backend runs the specialists, not a filter on what the page
  shows.
- It opens on the hourly run, as the mockup does (`#modeSeg`, where "ON THE HOUR" is pressed). That
  is today's behaviour, so the deploy changes no cadence by itself.
- The labels are the mockup's, "ON THE HOUR" and "EVERY 30m CLOSE". The words TODAY and PLANNED
  beside them are notes of the mockup and go.

The plan decides:

- Where the setting lives, and whether it is one per product or one for all three.
- The request path from the terminal. GENERATE NOW needs one too; use one mechanism for both.
- What a 30m run is. It sends no brief to Telegram and changes nothing that the trader receives
  there. The hourly brief of today is the thing that refreshes the specialists (facts F1 and F2),
  so say how the specialists run without it.
- What the Cycles grid draws across a switch. The mockup draws a read that stays in force over
  several columns as one wide cell.
- Where the control sits. The mockup has it in the sample-data banner, which the live page doesn't
  have.

Two things the plan still owes:

- **The cost of a 30m run**, measured from stored rows and logs and stated in the plan. It is a
  fact for the operator now, not an open item.
- **Everything else that reads the specialists' findings**: the fusion, the directive, the signal
  path, the brief. Say what the 30m setting changes for each. If it changes what the signal path
  sees or emits, that is the live emission path: flag it in Risks and put it under OPEN. The
  operator chose the switch from a page that shows the specialists, and hasn't ruled on an effect
  on signals.

## 2. The bias is the application's, copied as it is

This replaces item 1 of section 6 where it says "in place of the application's port", the words
"or a better one" in item 4 of section 6, and items 2 and 4 of section 7.

The business logic comes from the application without a redesign: the fact sheet, the candle
states, the prompt, the validation, the model and its route, the frames and their closes, the
settle delay, and what starts a run. The application refreshes each frame by itself after a close
(`bias_auto_30m` and `bias_auto_4h` in `settings.py`, both on; `_bias_auto_tick` in `app.py`) and
also runs on request. A difference from the application is a departure, listed with its reason.

What isn't business logic, and so changes:

- **The reads.** The application reads the database through `docker exec psql` from the host. A
  product container can't. The same reads go through the backend's own database layer.
- **The key.** The application calls its model with its own key (`API_KEY_ENV` in
  `bias/models.py`). The product services need that key in their environment. That is a write to
  `.env.prod`, which is the operator's step and a staged deploy. Plan it by the variable's name
  only, with the recreate it needs. Say what the bias does when the key is absent or the provider
  refuses: the product doesn't crash, and the brief and the signals aren't touched.
- **The candle model.** The application's `bias/candles.py` is a port of
  `src/booksmart/indicators/candles/model.py`. Where the two agree, use the repo's. Where they
  differ, the application's behaviour wins. Name each difference you find.
- **The products.** The application refreshes the products chosen in its settings. The terminal has
  an Intel page for each of the three, so all three run. That is a reading.

The plan says how the port is shown to equal the application: for example, fact sheets captured
once from the application's own functions and kept as a fixture. The fixture is the only link; the
product still doesn't depend on the application.

State the number of model calls a day that the application's schedule gives for three products. It
is a fact for the operator, not an open item.

## 3. The briefs reader is removed from the terminal

This replaces item 3 of section 7. Point 4 of the operator's message of 05:10:04Z meant the
briefs, and the operator confirms it. The plan deletes the briefs reader and everything under
`frontend/` that only it uses: the component, its hook, its parser, their tests, and any
subscription or contract entry that nothing else needs. Part 1's plan shows how the signal surfaces
were taken out of the terminal. List every deleted file.

Readings:

- "Removed" is the reader in the terminal. The backend still writes the hourly brief and sends it
  to Telegram. No step touches the brief's generation, its delivery, or its stored rows.
- Today's specialists page is replaced by the redesign: the operator's point 4 says that the
  section with the mockup is the only one. Its files are reused, changed, or deleted as the
  component map says. List each deletion by file under one heading, "Deletions that the go
  covers", so that the operator sees them before giving the go.

## 4. The wording is decided in the plan

This replaces item 5 of section 7 and the last sentence of item 11 of section 6. The operator goes
with the session's recommendation, on one test: a trader reads these words in a live session, so
they have to be useful and appropriate there.

So the words for the states that the mockup doesn't draw are written in the plan and hold no
phase. Put them in one table, "Wording the mockup doesn't have": the state, the exact words, and
where they show. Apply the test this way:

- Say what the trader can rely on at this moment: what is known, as of which close, and what isn't.
- Use the words the terminal and the mockup already use. Keep each to a line.
- No internals. That rules out a provider's name, an exception's text, and the name of a table or
  a topic.
- No apology, and no instruction the trader can't act on.

The table stays a recommendation of the session that the operator went with (D298); say so above
it.

## 5. What is left for the operator

Section 7 is now empty. Two things can still go under OPEN: an effect of the 30m setting on the
signal path, if you find one; and anything new that is the operator's by the rules of your
definition. The key in `.env.prod` is an operator step, not an open decision.
