import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, screen, within } from '@testing-library/react';
import { createFakeDataSource, renderShell } from '../../test/shellHarness';
import { ChimeCard } from './ChimeCard';

/** What get_sound returns: the shell's coerced settings plus what the card needs. */
function shellSound(patch: Record<string, unknown> = {}) {
  return {
    chime_enabled: true,
    interval_minutes: 30,
    sound: 'Bell (single strike)',
    tone_shape: 'Sine (soft)',
    volume: 46,
    repeats: 1,
    system_sound: 'Asterisk',
    custom_wav: '',
    quiet_hours_enabled: false,
    quiet_start: '22:00',
    quiet_end: '07:00',
    muted: false,
    skip_next: false,
    last_chime: 'no chimes yet',
    choices: [
      'Chime (ding-dong)',
      'Bell (single strike)',
      'Grandfather clock (3 bongs)',
      'Double beep',
      'Triple beep',
      'Single beep',
      'Long beep (1 second)',
      'Alarm (two-tone)',
      'Alarm (siren)',
      'Windows system sound',
      'Custom WAV file...',
    ],
    shapes: ['Sine (soft)', 'Square (retro)', 'Triangle'],
    system_sounds: ['Asterisk', 'Exclamation', 'Hand', 'Question', 'Default beep'],
    interval_hint: 'on the hour and half hour - next: 14:30, 15:00, 15:30',
    ...patch,
  };
}

interface SoundCalls {
  get: ReturnType<typeof vi.fn>;
  set: ReturnType<typeof vi.fn>;
  test: ReturnType<typeof vi.fn>;
  stop: ReturnType<typeof vi.fn>;
}

function stubShellSound(patch: Record<string, unknown> = {}): SoundCalls {
  const calls: SoundCalls = {
    get: vi.fn(() => Promise.resolve(shellSound(patch))),
    set: vi.fn((sound: Record<string, unknown>) => Promise.resolve({ ...sound })),
    test: vi.fn(() => Promise.resolve('Bell (single strike), sine (soft), volume 46%')),
    stop: vi.fn(() => Promise.resolve()),
  };
  window.__BOOKSMART_DESKTOP__ = {
    version: 1,
    notify: vi.fn(),
    get_sound: calls.get,
    set_sound: calls.set,
    test_sound: calls.test,
    stop_sound: calls.stop,
  };
  return calls;
}

function renderCard() {
  return renderShell(<ChimeCard />, { ds: createFakeDataSource() });
}

const schedule = () => screen.getByRole('group', { name: 'Schedule' });

beforeEach(() => {
  stubShellSound();
});

afterEach(() => {
  delete window.__BOOKSMART_DESKTOP__;
  vi.unstubAllGlobals();
});

describe('the SOUND card', () => {
  it('shows the card locked under a line that says why, in a browser', () => {
    delete window.__BOOKSMART_DESKTOP__;
    renderCard();
    expect(screen.getByText('SOUND')).toBeInTheDocument();
    expect(
      screen.getByText('The sound runs in the desktop app; a browser page alone cannot set or hear it.'),
    ).toBeInTheDocument();
    expect(screen.getByRole('combobox', { name: 'Sound' })).toBeDisabled();
    expect(screen.getByRole('button', { name: 'TEST SOUND' })).toBeDisabled();
    expect(screen.getByRole('button', { name: 'STOP SOUND' })).toBeDisabled();
  });

  it("shows the shell's coerced answer and the last-chime line", async () => {
    stubShellSound({
      last_chime: '14:30 chime played - Bell (single strike), sine (soft), volume 46%',
    });
    renderCard();
    const picker = await screen.findByRole('combobox', { name: 'Sound' });
    expect((picker as HTMLSelectElement).value).toBe('Bell (single strike)');
    expect((screen.getByRole('slider', { name: 'Volume' }) as HTMLInputElement).value).toBe('46');
    expect(screen.getByText('on the hour and half hour - next: 14:30, 15:00, 15:30')).toBeInTheDocument();
    expect(
      screen.getByText('14:30 chime played - Bell (single strike), sine (soft), volume 46%'),
    ).toBeInTheDocument();
  });

  it('sends edits through set_sound and shows the coerced answer back', async () => {
    const calls = stubShellSound();
    calls.set.mockImplementation((sound: Record<string, unknown>) =>
      Promise.resolve({ ...sound, interval_minutes: 720 }),
    );
    renderCard();
    await screen.findByRole('slider', { name: 'Volume' });
    fireEvent.change(screen.getByLabelText('Chime every'), { target: { value: '2000' } });
    expect(calls.set).toHaveBeenCalledTimes(1);
    expect(calls.set.mock.calls[0][0]).toMatchObject({
      interval_minutes: 2000,
      sound: 'Bell (single strike)',
    });
    await screen.findByDisplayValue('720');
    expect((screen.getByLabelText('Chime every') as HTMLInputElement).value).toBe('720');
  });

  it('keeps editing from the answer, not from the typed buffer', async () => {
    const calls = stubShellSound();
    calls.set.mockImplementation((sound: Record<string, unknown>) =>
      Promise.resolve({ ...sound, interval_minutes: 720 }),
    );
    renderCard();
    await screen.findByRole('slider', { name: 'Volume' });
    fireEvent.change(screen.getByLabelText('Chime every'), { target: { value: '2000' } });
    await screen.findByDisplayValue('720');
    fireEvent.change(screen.getByLabelText('Chime every'), { target: { value: '45' } });
    expect(calls.set.mock.calls[1][0]).toMatchObject({ interval_minutes: 45 });
  });

  it('sends the Skip next tick through set_sound', async () => {
    const calls = stubShellSound();
    renderCard();
    await screen.findByRole('combobox', { name: 'Sound' });
    fireEvent.click(screen.getByRole('button', { name: 'SKIP NEXT' }));
    expect(calls.set.mock.calls[0][0]).toMatchObject({ skip_next: true });
  });

  it('carries both edits when a second change lands before the first answer', async () => {
    const calls = stubShellSound();
    calls.set.mockImplementation(() => new Promise(() => {})); // neither answer lands
    renderCard();
    await screen.findByRole('slider', { name: 'Volume' });
    fireEvent.change(screen.getByLabelText('Chime every'), { target: { value: '15' } });
    fireEvent.change(screen.getByRole('slider', { name: 'Volume' }), { target: { value: '20' } });
    expect(calls.set.mock.calls[0][0]).toMatchObject({ interval_minutes: 15, volume: 46 });
    expect(calls.set.mock.calls[1][0]).toMatchObject({
      interval_minutes: 15,
      volume: 20,
      sound: 'Bell (single strike)',
    });
  });

  it('calls test_sound and shows what it played, and stop_sound on stop', async () => {
    const calls = stubShellSound();
    renderCard();
    await screen.findByRole('combobox', { name: 'Sound' });
    fireEvent.click(screen.getByRole('button', { name: 'TEST SOUND' }));
    expect(calls.test).toHaveBeenCalledTimes(1);
    expect(await screen.findByText('Bell (single strike), sine (soft), volume 46%')).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'STOP SOUND' }));
    expect(calls.stop).toHaveBeenCalledTimes(1);
  });

  it('shows the system-sound picker only for the Windows system sound', async () => {
    stubShellSound({ sound: 'Windows system sound', system_sound: 'Exclamation' });
    renderCard();
    const picker = await screen.findByRole('combobox', { name: 'System sound' });
    expect((picker as HTMLSelectElement).value).toBe('Exclamation');
    expect(screen.queryByLabelText('Custom WAV path')).not.toBeInTheDocument();
  });

  it('shows the custom WAV row only for the custom choice', async () => {
    stubShellSound({ sound: 'Custom WAV file...', custom_wav: 'C:/sounds/mine.wav' });
    renderCard();
    const path = (await screen.findByLabelText('Custom WAV path')) as HTMLInputElement;
    expect(path.value).toBe('C:/sounds/mine.wav');
    expect(screen.queryByRole('combobox', { name: 'System sound' })).not.toBeInTheDocument();
  });
});

describe("the SOUND card's schedule", () => {
  it('writes the schedule: on, the interval with its presets, and the quiet hours', async () => {
    const calls = stubShellSound({
      quiet_hours_enabled: true,
      quiet_start: '23:00',
    });
    renderCard();
    await screen.findByRole('combobox', { name: 'Sound' });
    expect((screen.getByLabelText('Chime on schedule') as HTMLInputElement).checked).toBe(true);
    expect(((within(schedule()).getByLabelText('Chime every') as unknown) as HTMLInputElement).value).toBe('30');
    expect(within(schedule()).getByRole('button', { name: '30 MIN' })).toHaveAttribute('aria-pressed', 'true');
    expect((screen.getByLabelText('Quiet hours') as HTMLInputElement).checked).toBe(true);
    expect((screen.getByLabelText('Quiet from') as HTMLInputElement).value).toBe('23:00');
    expect((screen.getByLabelText('Quiet until') as HTMLInputElement).value).toBe('07:00');

    fireEvent.click(within(schedule()).getByRole('button', { name: '15 MIN' }));
    expect(calls.set.mock.calls.at(-1)?.[0]).toMatchObject({ interval_minutes: 15 });
    fireEvent.change(within(schedule()).getByLabelText('Chime every'), { target: { value: '45' } });
    expect(calls.set.mock.calls.at(-1)?.[0]).toMatchObject({ interval_minutes: 45 });
  });

  it('refreshes the last-chime line from the shell between fetches', async () => {
    const calls = stubShellSound();
    renderCard();
    await screen.findByText('no chimes yet');
    calls.get.mockImplementation(() =>
      Promise.resolve(shellSound({ last_chime: '15:00 chime played - Bell (single strike)' })),
    );
    await screen.findByText('15:00 chime played - Bell (single strike)', undefined, {
      timeout: 3_000,
    });
  });
});
