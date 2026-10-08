# The Watcher's sound system, ported to the desktop app (2026-10-07)

STATUS: done. The port is in, installed on this machine, and the checks pass:
the installed shell renders the SOUND card, the card's edits round trip
through `config.json`, test_sound returned the bell's description, and the
chime fired at a one-minute interval with the line `11:57 chime played - Bell
(single strike), sine (soft), volume 38%` on the card. Everything was
restored: 30 minutes, `https://localhost/`, no debug port, Vite stopped, the
clean (probe-free) bundle installed. The frontend card ships with the deploy
that still waits; the reinstall already runs it in the shell (a browser locks
the card gracefully).
LAST UPDATED: 2026-10-08T12:05:00Z
DONE: d050da23 (plan + ruling line), 35f030d7 (D645 row + W-11 style fix),
7b4602eb (STATUS update), 21eef2ba (R1 red: the port's tests, 212 errors naming
50 APIs), d7bf7b74 (R2 red: the due handling wording), cd2aa9c1 (R2 green: the
pure halves, 95 tests), 57802afb (R3 red: the edits and shape map), 028ad883
(R3 green: the wiring; test run 97 passed; build 0 warnings), 7a8480ef (U1
red: the SOUND card's tests), 61e2daf5 (U2 green: the card, the mount and the
channel typing; tsc, lint, knip clean), 31a4bb7b (W-REV F1: the tray test
audible again; the report is `docs/desktop-sound-code-review-2026-10-08.md`),
a4425b3f (the two rapid edits red), 15303c17 (one answer shape + the card's
pending merge), 262b7ceb (the manifest's command list + the probe removed).
GATES AT THE CLOSE: cargo test --release 97 passed with a 0-warning build;
`npx vitest run` 2,990 passed (U1 baseline 2,979 + the card's 11); `npx tsc -b`,
`npm run lint` and `npm run knip` exit 0; `python -m ruff check --no-cache src
scripts tests` clean; `PYTHONPATH=src python -m pytest tests -q` 9675 passed,
1 skipped, 26 deselected.
DECIDED additions since the CONTRACT froze, none of them a contract change:
- The config file work landed with R2 (the red was in R1).
- `format_countdown`, `seconds_until` and the Scheduler's `seconds_to_next`
  did not port: the anti-goals drop the countdown, and nothing consumed them.
- V1 found the manifest omission in `build.rs` (the panic hook caught a
  silent 101 exit) and the set-answer shape gap (the card crashed on its
  first edit); both fixed and pinned.
NEXT: R1, the Rust red tests. In `desktop/src-tauri`, create `src/sound.rs` and `src/chime.rs`
holding their ported test modules only, add `mod sound; mod chime;` to `main.rs`, and run
`$env:RUSTUP_HOME='D:\rust\rustup'; $env:CARGO_HOME='D:\rust\cargo'; $env:CARGO_TARGET_DIR='D:\rust\target\booksmart-desktop'; $env:CARGO_BUILD_JOBS='1'; D:\rust\cargo\bin\cargo.exe test --release` from `desktop/src-tauri` at below-normal priority: it must fail to compile, every error naming an API the tests call (the shape the shell's own S3 red had). Commit the red alone, path-scoped to `desktop/src-tauri/src`.
Before any edit under `frontend/src/features/notify/`, check `git status` and `git log` there:
other sessions commit under it. Every cargo run is judged by its log's last lines, not by the
exit code of the `cmd /c "start /belownormal /b /wait ..."` wrapper, which reads 0 on a failed
compile. A killed app can leave its WebView2 processes alive for a while; stop the app and every
`msedgewebview2.exe` whose command line names `com.booksmart.terminal` before restarting it.
RUNNING: nothing outside the tree. No agent is dispatched and no build is in flight.
DECIDED: see `## DECIDED`. Every entry below the scope one is a recommendation of mine under the
operator's standing delegation; none of them is the operator's decision.
OPEN: see `## Open`.

## CONTRACT

**FROZEN:** 2026-10-07

Deliverables:

1. **`desktop/src-tauri/src/sound.rs`**: the Watcher's `sounds.py` ported. The eleven choices (nine
   synthesised patterns with the Watcher's exact tone values, five Windows system sounds, a custom
   WAV), three tone shapes, the volume map (0-100 onto the 0.05-0.95 synthesis amplitude), repeats
   (1-5, 0.45 s gap), the mono 16-bit 44.1 kHz WAV render with attack, release, decay, glide and
   partials, the on-disk cache under the app's config dir, prewarm, the play description strings,
   the fallbacks (unknown sound to the chime; a missing custom WAV to the chime with a note), and
   stop. The OS calls (`PlaySoundW`, `MessageBeep`, the purge) sit behind one seam so tests record
   instead of play.
2. **`desktop/src-tauri/src/chime.rs`**: the Watcher's `schedule.py`, `scheduler.py` and the due
   handling ported. The boundary grid on interval multiples since midnight (1-720 minutes, default
   30), quiet hours that cross midnight, mute, Skip next (in-memory, consumed by the next
   boundary), the once-and-latest handling of missed bells after sleep, the late note past 90 s,
   and the last-chime line. The firing thread is wired in `main.rs`.
3. **The sound settings in `config.json`**: one object shared by the chime and the alerts, written
   atomically (temporary file, then rename), with the coercion of a hand-edited file back into
   range.
4. **Four shell commands**: `get_sound`, `set_sound`, `test_sound`, `stop_sound`, behind the same
   origin check and the same runtime capability as `notify`, exposed on the bridge object.
5. **The alert sound**: when the page's `notify` is not silent, the shell plays the chosen sound
   and raises the toast with no sound of its own. The `notify` message shape does not change.
6. **The frontend SOUND card** (`frontend/src/features/chime/ChimeCard.tsx`): the sound picker with
   its hint, tone shape, repeat, volume, the system-sound picker, the custom WAV row, Test sound
   and Stop sound, the last-chime line, and the chime schedule (on or off, every N minutes with
   the presets, quiet hours, mute, Skip next). It edits through the shell commands and locks in a
   browser.
7. **The installer rebuilt and reinstalled**, so the chime takes over from the Watcher app at the
   operator's own settings.
8. **The records**: this plan, the D645 row, the ruling line in `tasks/operator-rulings.md`.

Done is decided by:

- `cargo test --release` green in `desktop/src-tauri`, `cargo build --release` with 0 warnings, and
  `npx tauri build` finishing one NSIS bundle.
- `npx tsc -b`, `npx vitest run`, `npm run lint` and `npm run knip` green in `frontend/`, with the
  test count above the baseline taken at U1.
- The installed app: the card renders every choice and edits them (a `config.json` round trip),
  `test_sound` returns, the chime fires at a one-minute interval and the last-chime line names the
  bell, and everything is restored (30 minutes, the live address, no debug port).
- `git status --short -- desktop frontend/src` empty when the work ends, and no change under
  `deploy/`, `config/`, `skills/` or `frontend/dist`.

Anti-goals:

- No edit to the Watcher repo. It stays as it is; retiring it is the operator closing it.
- No Browse file dialog in this version (paste the path instead; the dialog is an open item).
- No chime log file, no countdown, no tray menu change, no change to the tray's test notification.
- No sound path from the page (no WebAudio) and no new Tauri plugin.
- No change to the `notify` message shape, and no change to what a browser does with the page's
  own `Notification`.
- No migration that reads the Watcher's settings at runtime; the defaults are seeded statically.
- No deploy inside this plan. The frontend half still reaches production through
  `scripts/deploy.ps1`, outside market hours, on the operator's word.

## Premises

| # | Claim | Label | Evidence | Date |
|---|---|---|---|---|
| 1 | The Watcher's sound system is 11 choices (9 synthesised, 5 system sounds, custom WAV), 3 tone shapes, volume 0-100, repeats 1-5 with a 0.45 s gap, WAV synthesis with attack, release, decay, glide and partials, an on-disk cache, prewarm, and play/stop through `winsound` | observed | `halfhour_chime/sounds.py` in full; the SOUND frame in `app.py:211-296` | 2026-10-07 |
| 2 | The Watcher's schedule is a boundary grid on interval multiples since midnight (1-720, default 30), quiet hours that cross midnight, and a step-driven scheduler that reports missed bells and lateness, chiming once for the newest slot | observed | `halfhour_chime/schedule.py`, `scheduler.py`, `app.py:606-663` | 2026-10-07 |
| 3 | The Watcher's suite is green and never plays audio (stubs replace `winsound`) | measured | `python -m pytest` in the Watcher repo: 197 dots, no failure marks, exit 0; `python -m ruff check .` clean; the stubbing in `tests/test_sounds.py:46-67` | 2026-10-07 |
| 4 | The operator's own Watcher settings are: Bell (single strike), Sine (soft), volume 46, repeats 1, interval 30 minutes, quiet hours off, not muted, no custom WAV, system sound Asterisk | measured | `%APPDATA%\HalfHourChime\settings.json` read in full | 2026-10-07 |
| 5 | `windows` 0.62.2 is already compiled for the shell, and it exports `PlaySoundW` with `SND_ASYNC`, `SND_FILENAME`, `SND_NODEFAULT` and `SND_PURGE` under `Win32_Media_Audio`, and `MessageBeep` under `Win32_System_Diagnostics_Debug` taking the `MESSAGEBOX_STYLE` flags of `Win32_UI_WindowsAndMessaging` | measured | `desktop/src-tauri/Cargo.lock`; the registry sources at `D:\rust\cargo\registry\src\index.crates.io-1949cf8c6b5b557f\windows-0.62.2\src\Windows\Win32\{Media\Audio,System\Diagnostics\Debug}` | 2026-10-07 |
| 6 | `chrono` 0.4.45 is already compiled for the shell, so local wall time adds no new compilation | measured | `desktop/src-tauri/Cargo.lock` | 2026-10-07 |
| 7 | `winsound` refuses to play an in-memory buffer asynchronously, which is why the Watcher writes a small WAV file to disk and plays the file | observed | the module docstring of `halfhour_chime/sounds.py:1-9`, and the same flag set in `ChimePlayer.play` | 2026-10-07 |
| 8 | The shell can raise a toast with no sound of its own, independent of any `PlaySoundW` call | measured | `toast.rs:102-104` already maps `silent` to `toast.sound(None)`; the two mechanisms are unrelated | 2026-10-07 |
| 9 | The page's alert path already carries the sound decision as the `silent` flag, set from the Play sound switch | measured | `channel.ts:63`; the switch at `NotificationsCard.tsx:94-100` | 2026-10-07 |
| 10 | A chime must survive a page reload, which can land on WebView2's own error page during a deploy | observed | the desktop plan's OPEN item on failed navigations (`tasks/desktop-app-2026-10-07.md`), and `D-26`'s connect page | 2026-10-07 |
| 11 | The settings page stacks cards, and a new card mounts after `NotificationsCard` | measured | `frontend/src/shell/SettingsPage.tsx:287` | 2026-10-07 |
| 12 | The `.nt-*` settings styles live in one stylesheet the new card can reuse | measured | `frontend/src/shell/settings.css:20-32` | 2026-10-07 |
| 13 | A one-job, below-normal release build and `npx tauri build` fit beside the live stack on this host | measured | four such builds in the desktop plan (`tasks/desktop-app-2026-10-07.md`, premise 19); free RAM 641 MB with the stack up, 1433 MB after the npm restore | 2026-10-07 |
| 14 | The bridge object is frozen: the page can call its methods but not replace them | measured | `bridge.js:5`; the in-app patch attempt returned `not-writable` | 2026-10-07 |

## DECIDED

**Scope and route**

- W-1. The port covers the alert sounds and the clock chime. The operator chose this between the
  two options I offered (alert sounds only, or alerts plus the chime so the Watcher app can be
  retired); their answer is recorded in `tasks/operator-rulings.md`. The build runs in this
  session's main thread, like the desktop work before it.
- W-2. **The Watcher's sound code complies with this project's practices and is ported, not
  redesigned.** Its core is pure and unit-tested, its OS seam is thin and stubbed in the suite, its
  settings coerce a hand-edited file back into range, its save is atomic, its comments carry the
  why, and it leans on the standard library only. The forced differences are the language (Rust
  for the shell, React for the card), the process (a shell thread instead of tkinter's loop), and
  the one improvement below. Nothing else is redesigned.
- W-3. The shell owns the sound: synthesis, cache, playback, the chime thread, and the settings.
  The
  page never plays sound. Three reasons: the chime must survive page reloads and error pages
  (premise 10); native playback has no autoplay policy; the toast already lives in the shell.
- W-4. One sound object serves the chime and the alerts, stored in the shell's `config.json`, not
  in the page's stores. The card edits it through the shell commands and shows the shell's coerced
  answer. In a browser, the whole card locks under a line that says why. One object, not one per
  use, because the Watcher has one and a second pick doubles the card for no asked-for gain.

**The port's own choices**

- W-5. The shipped defaults are the operator's own Watcher settings (premise 4): the bell, sine,
  volume 46, once, every 30 minutes, quiet hours off, unmuted. The takeover from the Watcher is
  seamless, and nothing reads the Watcher's file at runtime.
- W-6. The OS calls sit behind one seam (play a file, beep, purge), so `cargo test` records calls
  instead of playing, the way the Watcher's suite stubs `winsound`.
- W-7. The cache key hashes the sound spec with std's `DefaultHasher` into 16 hex characters. std
  adds no dependency; a hash that changes across Rust versions costs one re-render of one file.
- W-8. The alert path keeps its shape: the page still sends `silent` per its Play sound switch. The
  shell plays the chosen sound when the message is not silent, and always raises the toast with no
  sound of its own. A browser keeps the browser's own notification sound.
- W-9. Quiet hours, mute and Skip next govern the chime only. Test sound respects mute but not
  quiet hours, as the Watcher behaves (`app.py:621-631`). An alert's sound is governed by the Play
  sound switch, never by the chime's mute or quiet settings.
- W-10. Skip next is in-memory state, never written to `config.json`, and is consumed by the next
  boundary, like the Watcher's tick that clears itself.
- W-11. The last chime is one line (the Watcher's log wording ported, with the missed-bell and
  lateness notes folded in), held in the shell, and shown on the card. No log file, no countdown.
- W-12. The grid and the quiet hours run on local wall time through chrono's `Local` (already
  compiled, premise 6), matching the Watcher's local-time grid.
- W-13. No Browse dialog in this version. The custom WAV row takes a pasted path plus Clear; a
  missing file falls back to the chime sound with a note, as the Watcher does. The operator uses
  no custom WAV today (premise 4), and the dialog (the `rfd` crate) is an open item.
- W-14. The card is its own module, `frontend/src/features/chime/ChimeCard.tsx`, titled SOUND,
  mounted after NOTIFICATIONS, reusing the `.nt-*` styles. The Play sound switch on the
  NOTIFICATIONS card stays; its meaning becomes "alerts use the sound set on the SOUND card".
- W-15. One review, by this session (no independent reviewer leg is available in this environment),
  after the implementation and before the install, written to
  `docs/desktop-sound-code-review-2026-10-07.md` with its `!docs/` line. The need: the change
  reaches the running system through the install and the deploy, and it would be expensive to
  undo. Its findings are fixed before V1, and the report says it had one leg.
- W-16. The mutation routine does not run: nothing here guards the signal, risk or data-integrity
  paths, so the committed red-then-green pairs are the bar, as D-4 ruled for the notifier.

## Steps

- P0. This plan, the ruling line, and the D645 row. Verify: the three commits exist path-scoped.
- R1. Rust red: the ported test modules alone in `src/sound.rs`, `src/chime.rs` and the sound half
  of `src/config.rs`, with `mod sound; mod chime;` added to `main.rs`. Verify: `cargo test
  --release` fails to compile, every error naming an API the tests call.
- R2. Rust green, the pure halves: `sound.rs` (tone patterns, synthesis, volume, repeats, WAV
  render, cache, coercion, descriptions behind the seam) and `chime.rs` (the grid, quiet hours,
  step, due handling) above their tests. Verify: the R1 tests pass under `cargo test --release`.
- R3. The shell wiring: the `config.json` sound block with the atomic save and its round-trip
  tests, the four commands with their coercion tests, the runtime capability, `bridge.js` methods,
  the chime thread in `main.rs`, and the notify split (toast always without its own sound; the
  chosen sound plays when the message is not silent). Verify: `cargo test --release` green,
  `cargo build --release` 0 warnings, judged by the log's last lines.
- U1. Frontend red: `ChimeCard.test.tsx` (a browser locks the card; the shell shows it; edits go
  through `set_sound` and show the coerced answer; Test and Stop call the bridge; the last-chime
  line; the custom WAV row appears for the custom choice) and the bridge types. Verify: `npx
  vitest run` fails on the missing module.
- U2. Frontend green: `ChimeCard.tsx`, the `SettingsPage` mount, and any new styles in
  `settings.css`. Verify: the U1 tests plus `npx tsc -b`, `npx vitest run`, `npm run lint`,
  `npm run knip`, count above the baseline taken just before U1.
- W-REV. The review of W-15, over the R1 to U2 diffs. Verify: the report file exists with its
  `!docs/` line, and every blocker found is fixed with the gates re-run.
- V1. Build, install, in-app check: `npx tauri build` at one job and below-normal priority, judged
  by its log; the silent install; then the mock-Vite check of the card (the four groups, an edit
  round trip visible in `config.json`, `test_sound` returns, the chime at a one-minute interval
  observed through the last-chime line); then the restore (30 minutes, `https://localhost/`, no
  debug port, Vite stopped). Verify: `Test-NetConnection 127.0.0.1 -Port 9223` is false and
  `git status --short -- desktop frontend/src` is empty.

## Open

- **The operator's ears.** A script cannot hear: Test sound plays the bell, the chime at 30
  minutes sounds through the day, and after the deploy an alert plays the chosen sound. The
  last-chime line and the toast history carry what a script can measure; the sound itself is the
  operator's check.
- **The Watcher app's retirement.** The chime takes over only when the operator closes the Watcher
  and unticks its own "Start automatically when Windows starts", or the two apps chime together.
- **The Browse dialog** (the `rfd` crate) for the custom WAV row, when the operator wants it.
- **The frontend deploy** stays the operator's time-bound step from the desktop plan, and now ships
  the SOUND card with it. The reinstall can come before or after the deploy: the new shell chimes
  and plays the chosen alert sound on its own, and the card locks gracefully on an old shell.
