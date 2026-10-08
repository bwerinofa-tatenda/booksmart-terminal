/**
 * The shell's sound settings as the card sees them.
 *
 * The shell owns the sound (synthesis, cache, playback, the schedule): the
 * card never plays audio, it edits through the shell commands and shows the
 * shell's coerced answer. One object serves the chime and the alerts.
 */

export interface ShellSound {
  chime_enabled: boolean;
  interval_minutes: number;
  sound: string;
  tone_shape: string;
  volume: number;
  repeats: number;
  system_sound: string;
  custom_wav: string;
  quiet_hours_enabled: boolean;
  quiet_start: string;
  quiet_end: string;
  muted: boolean;
  /** In-memory only: the next scheduled bell is skipped once and the tick clears. */
  skip_next: boolean;
  last_chime: string;
  /** The sound vocabulary the pickers are built from, served by the shell. */
  choices: string[];
  shapes: string[];
  system_sounds: string[];
  interval_hint: string;
}

export const SYSTEM_SOUND_LABEL = 'Windows system sound';
export const CUSTOM_WAV_LABEL = 'Custom WAV file...';

/** The object the desktop shell injects; the sound methods are optional, so a
 * card running against an older shell locks instead of failing. */
export type SoundBridge = {
  get_sound?: () => Promise<ShellSound>;
  set_sound?: (sound: Partial<ShellSound>) => Promise<ShellSound>;
  test_sound?: () => Promise<string>;
  stop_sound?: () => Promise<void>;
};

/**
 * The sound bridge of this device. `null` means no desktop shell: a browser
 * page alone plays neither the chime nor the alert sound, and stays silent.
 */
export function soundBridge(): SoundBridge | null {
  const shell = window.__BOOKSMART_DESKTOP__;
  if (shell === undefined || shell.version !== 1) return null;
  return shell as unknown as SoundBridge;
}
