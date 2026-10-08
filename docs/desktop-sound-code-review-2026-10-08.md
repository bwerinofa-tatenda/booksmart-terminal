# The sound port's code review (2026-10-08)

One leg, this session, per W-15 of `tasks/desktop-sound-2026-10-07.md`: the review
runs over R1 to U2, before V1 writes the shell the code ships in. Scope: the
affected files and their direct callers - `desktop/src-tauri/src/{sound.rs, chime.rs,
config.rs, main.rs, toast.rs, bridge.js, tray.rs}`, `Cargo.toml`, and on the
frontend `features/chime/*`, `features/notify/channel.ts`, `shell/SettingsPage.tsx`,
`shell/settings.css`. Gates held: `cargo test --release` 97 passed, a 0-warning
build, 2,989 frontend tests (baseline 2,979 + the card's 10), `npx tsc -b`,
`npm run lint`, `npm run knip` clean.

The report says it had one leg (W-15, no independent reviewer leg available in
this environment).

## Findings

**F1 (blocker, fixed before V1). My toast change silenced the tray's test
notification, which the plan's anti-goals forbid touching.** I had replaced
`if alert.silent { sound(None) }` with an unconditional `sound(None)`, and
`Alert::test()` (silent: false) reaches `toast::show` directly from
`tray.rs:52`, not through the `notify` command. Before the port the tray's test
toast spoke with its own sound; after it, it went mute. W-8's rule ("the toast
[rises] with no sound of its own") governs the notify command's alert path only.
Fix: `toast.rs` keeps its pre-port silent rule; the `notify` command plays the
chosen sound through the seam whenever the alert is not marked silent, then
forces `silent = true` on the SAME alert object before showing the toast. Every
noise the page's alerts make now comes from the chime settings, the tray test
keeps its own sound, and the message shape never moved.

**F2 (kept, not a defect). The card disables TEST SOUND while the chime is
muted.** W-9 says the test respects mute but not quiet hours, which the shell's
command honours (an unmuted ask during quiet hours plays). A muted device
cannot reach the command from the card, so the quiet-hours-plays rule shows only
on an unmuted device, which is where it matters. The shell side stays
authoritative either way.

**F3 (kept, not a defect). The page's edits to a custom WAV carry a path the
shell then plays.** `PlaySoundW` only reads audio; it executes nothing, and the
path arrives in the same config surface the operator already sets by hand. The
capability limits the callers to the terminal's own origin.

**F4 (checked, clean). `set_sound`'s payload may carry every served key back**
(`choices`, `interval_hint` and the rest); `SoundSettings::from_stored` reads
only its known keys, `skip_next` never persists (`persisted()`), and coercion
keeps the file in range, so a round trip cannot widen the saved settings.

**F5 (checked, clean). The due handling's quiet evaluation reads the wall clock
at the callback, not at the bell time**, matching the Watcher's
`_quiet_hours_active(None)` path exactly, with the naive-local wall-time model
kept throughout the grid.

**F6 (checked, clean ahead of V1). The sound-command permissions ride the same
runtime capability as `notify`**, and the connect-page capability stays narrow.
The runtime proof that the names are right lands in V1's in-app check, since a
wrong permission name compiles clean (the TASK: the card's edit round trip).

## What the review did not check

The operator's ears. Test sound and the chime cannot be heard by a script; V1's
measurable checks join the last-chime line, the config round trip, and the toast
history, and the sound itself stays the operator's check (the plan's OPEN).
