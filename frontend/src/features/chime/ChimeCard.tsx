import { useEffect, useRef, useState } from 'react';
import { Seg } from '../../components/Seg';
import { soundBridge, SYSTEM_SOUND_LABEL, CUSTOM_WAV_LABEL, type ShellSound } from './shellSound';

const LOCK_LINE = 'The sound runs in the desktop app; a browser page alone cannot set or hear it.';
const OLD_SHELL_LINE = 'This card needs a newer desktop build; the installed app has no sound commands.';
const READ_LINE = 'Reading the sound settings...';
const INTERVAL_PRESETS = ['15', '30', '60'];
const REPEAT_CHOICES = ['1', '2', '3', '4', '5'];
const POLL_MS = 2_000;

function Switch({
  id,
  label,
  checked,
  disabled,
  onChange,
}: {
  id: string;
  label: string;
  checked: boolean;
  disabled?: boolean;
  onChange: (v: boolean) => void;
}) {
  return (
    <div className="set-row">
      <input type="checkbox" id={id} checked={checked} disabled={disabled} onChange={(e) => onChange(e.target.checked)} />
      <label htmlFor={id}>{label}</label>
    </div>
  );
}

const BLANK: ShellSound = {
  chime_enabled: true,
  interval_minutes: 30,
  sound: '',
  tone_shape: '',
  volume: 0,
  repeats: 1,
  system_sound: '',
  custom_wav: '',
  quiet_hours_enabled: false,
  quiet_start: '',
  quiet_end: '',
  muted: false,
  skip_next: false,
  last_chime: '',
  choices: [],
  shapes: [],
  system_sounds: [],
  interval_hint: '',
};

/** The SOUND card of the settings page: the chime and the alert sound, both governed by the shell. */
export function ChimeCard() {
  // The bridge is injected before the page's scripts run, so every read of it holds.
  const shell = soundBridge();
  const [sound, setSound] = useState<ShellSound | null>(null);
  const [played, setPlayed] = useState<string | null>(null);
  const [failure, setFailure] = useState<string | null>(null);
  // What the shell currently holds, as far as this card knows: rapid edits
  // build on it, so a second change before the first answer never drops the first.
  const latest = useRef<ShellSound | null>(null);

  useEffect(() => {
    const shellNow = soundBridge();
    if (shellNow?.get_sound === undefined) return;
    const pullSound = shellNow.get_sound;
    const pull = () => {
      pullSound()
        .then((answer) => {
          setFailure(null);
          latest.current = answer;
          setSound(answer);
        })
        .catch(() => {
          // A failed round trip keeps the last answer; the next poll tries again.
        });
    };
    pull();
    const timer = setInterval(pull, POLL_MS);
    return () => clearInterval(timer);
  }, []);

  const ready = sound !== null;
  const shown = sound ?? BLANK;
  const line =
    shell === null ? LOCK_LINE : shell.get_sound === undefined ? OLD_SHELL_LINE : ready ? null : READ_LINE;
  const set = (patch: Partial<ShellSound>) => {
    const base = latest.current;
    if (!ready || base === null) return;
    const shell = soundBridge();
    if (shell?.set_sound === undefined) return;
    const body = { ...base, ...patch };
    latest.current = body;
    void shell
      .set_sound(body)
      .then((answer) => {
        setFailure(null);
        latest.current = answer;
        setSound(answer);
      })
      .catch(() => setFailure('The shell did not take the change.'));
  };

  const sendTest = () => {
    const shell = soundBridge();
    if (shell?.test_sound === undefined) return;
    shell
      .test_sound()
      .then((description) => {
        setFailure(null);
        setPlayed(description);
      })
      .catch((reason: unknown) => {
        setPlayed(null);
        setFailure(reason instanceof Error ? reason.message : String(reason));
      });
  };

  const sendStop = () => {
    const shell = soundBridge();
    if (shell?.stop_sound === undefined) return;
    void shell.stop_sound();
  };

  return (
    <div className="mod">
      <header>
        <span className="t">SOUND</span>
      </header>
      <div className="body nt">
        {line !== null && <p className="nt-status">{line}</p>}

        <div className="nt-group">
          <span className="set-lab">SOUND CHOICES</span>
          <div className="nt-head">
            <Switch
              id="ch-mute"
              label="Mute the chime"
              checked={shown.muted}
              disabled={!ready}
              onChange={(on) => set({ muted: on })}
            />
            <div className="nt-inline">
              <button type="button" className="nt-test" disabled={!ready} onClick={sendTest}>
                TEST SOUND
              </button>
              <button type="button" className="nt-test" disabled={!ready} onClick={sendStop}>
                STOP SOUND
              </button>
            </div>
          </div>
          {sound !== null && <p className="nt-status">{sound.last_chime}</p>}
          {played !== null && <p className="nt-status">{played}</p>}
          {failure !== null && <p className="nt-status nt-fail">{failure}</p>}

          <div className="set-field">
            <span className="set-lab">SOUND CHOICE</span>
            <select
              className="nt-select"
              aria-label="Sound"
              value={shown.sound}
              disabled={!ready}
              onChange={(e) => set({ sound: e.target.value })}
            >
              {shown.choices.map((choice) => (
                <option key={choice} value={choice}>
                  {choice}
                </option>
              ))}
            </select>
          </div>
          {shown.sound === SYSTEM_SOUND_LABEL && (
            <div className="set-field">
              <span className="set-lab">SYSTEM SOUND</span>
              <select
                className="nt-select"
                aria-label="System sound"
                value={shown.system_sound}
                disabled={!ready}
                onChange={(e) => set({ system_sound: e.target.value })}
              >
                {shown.system_sounds.map((name) => (
                  <option key={name} value={name}>
                    {name}
                  </option>
                ))}
              </select>
            </div>
          )}
          {shown.sound === CUSTOM_WAV_LABEL && (
            <div className="set-field">
              <span className="set-lab">CUSTOM WAV PATH</span>
              <div className="nt-inline">
                <input
                  className="nt-wav"
                  aria-label="Custom WAV path"
                  type="text"
                  value={shown.custom_wav}
                  disabled={!ready}
                  onChange={(e) => set({ custom_wav: e.target.value })}
                />
                <button type="button" className="nt-test" disabled={!ready} onClick={() => set({ custom_wav: '' })}>
                  CLEAR
                </button>
              </div>
              <span className="seg-note">Paste the path; a missing file falls back to the chime sound.</span>
            </div>
          )}
          <div className="set-field">
            <span className="set-lab">TONE SHAPE</span>
            <Seg
              ariaLabel="Tone shape"
              value={shown.tone_shape}
              onChange={(v: string) => set({ tone_shape: v })}
              options={shown.shapes.map((shape) => ({ value: shape, label: shape.toUpperCase() }))}
            />
          </div>
          <div className="set-field">
            <span className="set-lab">REPEAT</span>
            <Seg
              ariaLabel="Repeat"
              value={String(shown.repeats)}
              onChange={(v: string) => set({ repeats: Number(v) })}
              options={REPEAT_CHOICES.map((n) => ({ value: n, label: n }))}
            />
          </div>
          <div className="set-field">
            <span className="set-lab">VOLUME</span>
            <div className="nt-inline">
              <input
                type="range"
                className="nt-vol"
                aria-label="Volume"
                min={0}
                max={100}
                step={1}
                value={shown.volume}
                disabled={!ready}
                onChange={(e) => set({ volume: Number(e.target.value) })}
              />
              <span className="seg-note">{shown.volume}%</span>
            </div>
          </div>
        </div>

        <div className="nt-group">
          <span className="set-lab">SCHEDULE</span>
          <div role="group" aria-label="Schedule">
            <Switch
              id="ch-on"
              label="Chime on schedule"
              checked={shown.chime_enabled}
              disabled={!ready}
              onChange={(on) => set({ chime_enabled: on })}
            />
            <div className="set-field">
              <span className="set-lab">CHIME EVERY</span>
              <div className="nt-inline nt-sub">
                <input
                  aria-label="Chime every"
                  type="number"
                  min={1}
                  max={720}
                  step={1}
                  inputMode="numeric"
                  value={shown.interval_minutes}
                  disabled={!ready}
                  onChange={(e) => set({ interval_minutes: Number(e.target.value) })}
                />
                <span className="set-lab">MINUTES</span>
              </div>
              <Seg
                ariaLabel="Interval presets"
                className="nt-sub"
                value={String(shown.interval_minutes)}
                onChange={(v: string) => set({ interval_minutes: Number(v) })}
                options={INTERVAL_PRESETS.map((p) => ({ value: p, label: `${p} MIN` }))}
              />
              <span className="seg-note">{shown.interval_hint}</span>
            </div>
            <Switch
              id="ch-quiet"
              label="Quiet hours"
              checked={shown.quiet_hours_enabled}
              disabled={!ready}
              onChange={(on) => set({ quiet_hours_enabled: on })}
            />
            {shown.quiet_hours_enabled && (
              <div className="nt-inline nt-sub">
                <label htmlFor="ch-quiet-from">FROM</label>
                <input
                  id="ch-quiet-from"
                  aria-label="Quiet from"
                  type="time"
                  value={shown.quiet_start}
                  disabled={!ready}
                  onChange={(e) => set({ quiet_start: e.target.value })}
                />
                <label htmlFor="ch-quiet-until">UNTIL</label>
                <input
                  id="ch-quiet-until"
                  aria-label="Quiet until"
                  type="time"
                  value={shown.quiet_end}
                  disabled={!ready}
                  onChange={(e) => set({ quiet_end: e.target.value })}
                />
              </div>
            )}
            <div className="nt-head">
              <button
                type="button"
                className="nt-test"
                disabled={!ready || shown.skip_next}
                onClick={() => set({ skip_next: true })}
              >
                SKIP NEXT
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
