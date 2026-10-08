//! The Watcher's sound system, ported: synthesis, cache, and playback.
//!
//! Sounds are generated as 16-bit PCM WAV data (no .wav assets ship with the
//! app), cached under the app's config directory and handed to the OS seam.
//! The cache matters because Windows playback cannot play an in-memory buffer
//! asynchronously, so playback always goes through a small file on disk; that
//! keeps chimes non-blocking and stoppable.

use std::collections::hash_map::DefaultHasher;
use std::hash::{Hash, Hasher};
use std::fs;
use std::io;
use std::path::{Path, PathBuf};
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::Arc;
use std::thread;
use std::thread::JoinHandle;

pub const SAMPLE_RATE: u32 = 44_100;
pub const CACHE_VERSION: u64 = 1;
pub const MAX_REPEATS: u32 = 5;
pub const REPEAT_GAP_SECONDS: f64 = 0.45;
pub const MIN_AMPLITUDE: f64 = 0.05;
pub const MAX_AMPLITUDE: f64 = 0.95;

pub const CHIME: &str = "Chime (ding-dong)";
pub const BELL: &str = "Bell (single strike)";
pub const CLOCK: &str = "Grandfather clock (3 bongs)";
pub const DOUBLE: &str = "Double beep";
pub const TRIPLE: &str = "Triple beep";
pub const SINGLE: &str = "Single beep";
pub const LONG: &str = "Long beep (1 second)";
pub const TWO_TONE: &str = "Alarm (two-tone)";
pub const SIREN: &str = "Alarm (siren)";
pub const SYSTEM_LABEL: &str = "Windows system sound";
pub const SOUND_CUSTOM: &str = "Custom WAV file...";

pub const SYSTEM_SOUNDS: [&str; 5] = [
    "Asterisk",
    "Exclamation",
    "Hand",
    "Question",
    "Default beep",
];

/// Every sound the shell synthesises itself, in the card's order.
pub const GENERATED_NAMES: [&str; 9] = [
    CHIME, BELL, CLOCK, DOUBLE, TRIPLE, SINGLE, LONG, TWO_TONE, SIREN,
];

pub const SOUND_CHOICES: [&str; 11] = [
    CHIME,
    BELL,
    CLOCK,
    DOUBLE,
    TRIPLE,
    SINGLE,
    LONG,
    TWO_TONE,
    SIREN,
    SYSTEM_LABEL,
    SOUND_CUSTOM,
];

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Shape {
    Sine,
    Square,
    Triangle,
}

impl Shape {
    /// The label the card shows and the description repeats.
    pub fn label(self) -> &'static str {
        match self {
            Self::Sine => "Sine (soft)",
            Self::Square => "Square (retro)",
            Self::Triangle => "Triangle",
        }
    }
}

pub const TONE_SHAPES: [Shape; 3] = [Shape::Sine, Shape::Square, Shape::Triangle];

#[derive(Clone, Debug)]
pub struct Tone {
    pub freq: Option<f64>,
    pub duration: f64,
    pub amplitude: f64,
    pub decay: f64,
    pub glide_to: Option<f64>,
    pub partials: Vec<f64>,
    pub attack: f64,
}

impl Tone {
    pub fn new(freq: f64, duration: f64) -> Self {
        Self {
            freq: Some(freq),
            duration,
            ..Default::default()
        }
    }
}

impl Default for Tone {
    fn default() -> Self {
        Self {
            freq: None,
            duration: 0.0,
            amplitude: 1.0,
            decay: 0.0,
            glide_to: None,
            partials: vec![1.0],
            attack: 0.005,
        }
    }
}

pub fn is_generated(name: &str) -> bool {
    GENERATED_NAMES.contains(&name)
}

pub fn is_system(name: &str) -> bool {
    SYSTEM_SOUNDS.contains(&name)
}

/// The shape a stored label names, None when it is not one of the three.
pub fn shape_of(label: &str) -> Option<Shape> {
    TONE_SHAPES
        .iter()
        .copied()
        .find(|shape| shape.label() == label)
}

fn silence(seconds: f64) -> Tone {
    Tone {
        duration: seconds,
        ..Default::default()
    }
}

fn cycle(tones: &[Tone], times: usize) -> Vec<Tone> {
    (0..times.max(1))
        .flat_map(|_| tones.to_vec())
        .collect()
}

/// Every synthesised choice, rendered as tone patterns.
fn pattern(name: &str) -> Option<Vec<Tone>> {
    let pattern = match name {
        CHIME => vec![
            Tone {
                amplitude: 0.95,
                decay: 2.4,
                partials: vec![1.0, 2.01, 2.98],
                ..Tone::new(1174.66, 0.85)
            },
            Tone {
                amplitude: 0.90,
                decay: 1.7,
                partials: vec![1.0, 2.01, 2.98],
                ..Tone::new(783.99, 1.60)
            },
        ],
        BELL => vec![Tone {
            decay: 1.8,
            partials: vec![1.0, 2.01, 3.0, 4.13],
            ..Tone::new(880.00, 2.00)
        }],
        CLOCK => cycle(
            &[
                Tone {
                    decay: 1.5,
                    partials: vec![1.0, 2.02, 3.05],
                    ..Tone::new(130.81, 1.10)
                },
                silence(0.30),
            ],
            3,
        ),
        DOUBLE => vec![Tone::new(1046.50, 0.15), silence(0.10), Tone::new(1046.50, 0.15)],
        TRIPLE => vec![
            Tone::new(1046.50, 0.13),
            silence(0.09),
            Tone::new(1046.50, 0.13),
            silence(0.09),
            Tone::new(1046.50, 0.20),
        ],
        SINGLE => vec![Tone::new(1000.00, 0.25)],
        LONG => vec![Tone::new(1000.00, 1.00)],
        TWO_TONE => cycle(&[Tone::new(784.00, 0.16), Tone::new(1046.50, 0.16)], 4),
        SIREN => vec![
            Tone {
                glide_to: Some(1180.00),
                amplitude: 0.95,
                ..Tone::new(620.00, 0.50)
            },
            Tone {
                glide_to: Some(620.00),
                amplitude: 0.95,
                ..Tone::new(1180.00, 0.50)
            },
            Tone {
                glide_to: Some(1180.00),
                amplitude: 0.95,
                ..Tone::new(620.00, 0.50)
            },
            Tone {
                glide_to: Some(620.00),
                amplitude: 0.95,
                ..Tone::new(1180.00, 0.50)
            },
            Tone {
                glide_to: Some(1180.00),
                amplitude: 0.95,
                ..Tone::new(620.00, 0.50)
            },
            Tone {
                glide_to: Some(620.00),
                amplitude: 0.95,
                ..Tone::new(1180.00, 0.90)
            },
        ],
        _ => return None,
    };
    Some(pattern)
}

const RELEASE_SECONDS: f64 = 0.012;

fn waveform(shape: Shape, phase: f64) -> f64 {
    match shape {
        Shape::Square => {
            if phase.sin() >= 0.0 {
                1.0
            } else {
                -1.0
            }
        }
        Shape::Triangle => std::f64::consts::FRAC_2_PI * phase.sin().asin(),
        Shape::Sine => phase.sin(),
    }
}

pub fn amplitude_from_volume(volume: u32) -> f64 {
    let value = volume.min(100);
    if value == 0 {
        return MIN_AMPLITUDE;
    }
    MIN_AMPLITUDE + (MAX_AMPLITUDE - MIN_AMPLITUDE) * (value as f64 / 100.0)
}

pub fn normalize_repeats(repeats: u32) -> u32 {
    repeats.clamp(1, MAX_REPEATS)
}

/// Cycles the tones `repeats` times, separated by a short gap.
fn repeat_pattern(tones: &[Tone], repeats: u32, gap_seconds: f64) -> Vec<Tone> {
    let times = normalize_repeats(repeats);
    if times == 1 {
        return tones.to_vec();
    }
    let gap = silence(gap_seconds.max(0.0));
    let mut pattern: Vec<Tone> = Vec::new();
    for index in 0..times {
        if index > 0 {
            pattern.push(gap.clone());
        }
        pattern.extend_from_slice(tones);
    }
    pattern
}

fn wav_bytes(samples: &[i16], sample_rate: u32) -> Vec<u8> {
    let data_len = samples.len() * 2;
    let mut out = Vec::with_capacity(44 + data_len);
    out.extend_from_slice(b"RIFF");
    out.extend_from_slice(&((36 + data_len) as u32).to_le_bytes());
    out.extend_from_slice(b"WAVE");
    out.extend_from_slice(b"fmt ");
    out.extend_from_slice(&16_u32.to_le_bytes());
    out.extend_from_slice(&1_u16.to_le_bytes());
    out.extend_from_slice(&1_u16.to_le_bytes());
    out.extend_from_slice(&sample_rate.to_le_bytes());
    out.extend_from_slice(&(sample_rate * 2).to_le_bytes());
    out.extend_from_slice(&2_u16.to_le_bytes());
    out.extend_from_slice(&16_u16.to_le_bytes());
    out.extend_from_slice(b"data");
    out.extend_from_slice(&(data_len as u32).to_le_bytes());
    for sample in samples {
        out.extend_from_slice(&sample.to_le_bytes());
    }
    out
}

/// Renders the tones into a complete mono 16-bit WAV byte string.
pub fn synthesize(tones: &[Tone], shape: Shape, volume: u32) -> Vec<u8> {
    let scale = amplitude_from_volume(volume);
    let rate = SAMPLE_RATE as f64;
    let mut samples: Vec<i16> = Vec::new();
    for tone in tones {
        let count = (tone.duration * rate).round().max(0.0) as usize;
        if count == 0 {
            continue;
        }
        if tone.freq.is_none() {
            samples.extend(std::iter::repeat(0).take(count));
            continue;
        }
        let base_frequency = tone.freq.unwrap_or(0.0);
        let attack_frames = (tone.attack * rate) as usize;
        let attack_frames = attack_frames.max(1).min(count / 2).max(1);
        let release_frames = (RELEASE_SECONDS * rate) as usize;
        let release_frames = release_frames.max(1).min(count / 2).max(1);
        let partials: &[f64] = if tone.partials.is_empty() {
            &[1.0]
        } else {
            &tone.partials
        };
        let normaliser = 1.0
            / partials
                .iter()
                .enumerate()
                .map(|(index, _)| 1.0 / (index as f64 + 1.35))
                .sum::<f64>();
        let step = 1.0 / (count.saturating_sub(1)).max(1) as f64;
        let mut phase = 0.0_f64;
        for index in 0..count {
            let ratio = index as f64 * step;
            let frequency = match tone.glide_to {
                None => base_frequency,
                Some(to) => base_frequency + (to - base_frequency) * ratio,
            };
            phase += 2.0 * std::f64::consts::PI * frequency / rate;

            let mut value = waveform(shape, phase);
            for (partial_index, partial) in partials.iter().enumerate().skip(1) {
                value += (phase * partial).sin() / (partial_index as f64 + 1.35);
            }
            value *= normaliser;

            let mut envelope = tone.amplitude;
            if tone.decay > 0.0 {
                envelope *= (-(tone.decay * index as f64) / rate).exp();
            }
            if index < attack_frames {
                envelope *= (index + 1) as f64 / attack_frames as f64;
            }
            let remaining = count - index;
            if remaining <= release_frames {
                envelope *= remaining as f64 / release_frames as f64;
            }

            let scaled = (value * envelope * scale).clamp(-1.0, 1.0) * 32767.0;
            samples.push(scaled as i16);
        }
    }
    wav_bytes(&samples, SAMPLE_RATE)
}

/// Renders a named synthesised sound; unknown names fall back to the chime.
pub fn build_wav(sound: &str, shape: Shape, volume: u32, repeats: u32) -> Vec<u8> {
    let tones = pattern(sound).unwrap_or_else(|| pattern(CHIME).expect("the chime exists"));
    let repeated = repeat_pattern(&tones, repeats, REPEAT_GAP_SECONDS);
    synthesize(&repeated, shape, volume)
}

/// Stable file name for a (sound, shape, volume, repeats) combination.
pub fn cache_key(sound: &str, shape: Shape, volume: u32, repeats: u32) -> String {
    let raw = format!(
        "v{}|{}|{}|{}|{}",
        CACHE_VERSION,
        sound,
        shape.label(),
        volume,
        normalize_repeats(repeats)
    );
    let mut hasher = DefaultHasher::new();
    raw.hash(&mut hasher);
    format!("{:016x}", hasher.finish())
}

/// Returns a cached WAV path, rendering it once if it is missing.
pub fn ensure_wav_file(
    cache_dir: &Path,
    sound: &str,
    shape: Shape,
    volume: u32,
    repeats: u32,
) -> io::Result<PathBuf> {
    fs::create_dir_all(cache_dir)?;
    let path = cache_dir.join(format!("{}.wav", cache_key(sound, shape, volume, repeats)));
    if !path.exists() {
        fs::write(&path, build_wav(sound, shape, volume, repeats))?;
    }
    Ok(path)
}

// --- the OS seam --------------------------------------------------------

pub const SND_FILENAME: u32 = 0x0002_0000;
pub const SND_ASYNC: u32 = 0x0001;
pub const SND_NODEFAULT: u32 = 0x0002;
pub const SND_PURGE: u32 = 0x0040;

pub const PLAY_FILE_FLAGS: u32 = SND_FILENAME | SND_ASYNC | SND_NODEFAULT;

pub const MB_ICONASTERISK: u32 = 0x40;
pub const MB_ICONEXCLAMATION: u32 = 0x30;
pub const MB_ICONHAND: u32 = 0x10;
pub const MB_ICONQUESTION: u32 = 0x20;
pub const MB_OK: u32 = 0x00;

pub fn system_flags(name: &str) -> u32 {
    match name {
        "Asterisk" => MB_ICONASTERISK,
        "Exclamation" => MB_ICONEXCLAMATION,
        "Hand" => MB_ICONHAND,
        "Question" => MB_ICONQUESTION,
        _ => MB_OK,
    }
}

pub trait Backend: Send + Sync {
    fn play_file(&self, path: &str, flags: u32);
    fn beep(&self, flags: u32);
    fn purge(&self);
}

/// The real seam: `PlaySoundW` from a file on disk for synthesised choices
/// and a custom WAV, `MessageBeep` for the Windows sound scheme.
pub struct WindowsBackend;

impl Backend for WindowsBackend {
    fn play_file(&self, path: &str, flags: u32) {
        let name = windows::core::HSTRING::from(path);
        unsafe {
            let _ = windows::Win32::Media::Audio::PlaySoundW(
                windows::core::PCWSTR::from_raw(name.as_ptr()),
                None,
                windows::Win32::Media::Audio::SND_FLAGS(flags),
            );
        }
    }

    fn beep(&self, flags: u32) {
        unsafe {
            let _ = windows::Win32::System::Diagnostics::Debug::MessageBeep(
                windows::Win32::UI::WindowsAndMessaging::MESSAGEBOX_STYLE(flags),
            );
        }
    }

    fn purge(&self) {
        unsafe {
            let _ = windows::Win32::Media::Audio::PlaySoundW(
                windows::core::PCWSTR::null(),
                None,
                windows::Win32::Media::Audio::SND_FLAGS(SND_PURGE),
            );
        }
    }
}

/// What the shell plays for one request: the sound choice plus its driver picks.
pub struct PlayArgs<'a> {
    pub sound: &'a str,
    pub shape: Shape,
    pub volume: u32,
    pub repeats: u32,
    pub custom_wav: &'a str,
    pub system_sound: &'a str,
}

pub struct Player {
    cache_dir: PathBuf,
    backend: Arc<dyn Backend + Send + Sync>,
    prewarming: Arc<AtomicBool>,
}

impl Player {
    pub fn new(cache_dir: &Path, backend: Arc<dyn Backend + Send + Sync>) -> Self {
        Self {
            cache_dir: cache_dir.to_path_buf(),
            backend,
            prewarming: Arc::new(AtomicBool::new(false)),
        }
    }

    /// Renders the WAV on a background thread so the next chime starts instantly.
    pub fn prewarm(
        &self,
        sound: &str,
        shape: Shape,
        volume: u32,
        repeats: u32,
    ) -> Option<JoinHandle<()>> {
        if !is_generated(sound) {
            return None;
        }
        if self
            .prewarming
            .compare_exchange(false, true, Ordering::SeqCst, Ordering::SeqCst)
            .is_err()
        {
            return None;
        }
        let dir = self.cache_dir.clone();
        let flag = self.prewarming.clone();
        let sound = sound.to_string();
        Some(thread::spawn(move || {
            let _ = ensure_wav_file(&dir, &sound, shape, volume, normalize_repeats(repeats));
            flag.store(false, Ordering::SeqCst);
        }))
    }

    /// Plays the chosen sound, returning the description the last-chime line folds in.
    pub fn play(&self, args: PlayArgs) -> Result<String, String> {
        let cycles = normalize_repeats(args.repeats);
        let mut sound = args.sound;
        let mut fallback_note = String::new();

        if sound == SOUND_CUSTOM {
            let candidate: Option<PathBuf> = if args.custom_wav.is_empty() {
                None
            } else {
                Some(PathBuf::from(args.custom_wav))
            };
            if candidate.as_ref().is_some_and(|c| c.is_file()) {
                let path = candidate.unwrap();
                self.backend
                    .play_file(&path.to_string_lossy(), PLAY_FILE_FLAGS);
                return Ok(format!(
                    "your WAV file {} (system volume)",
                    path.file_name()
                        .map(|n| n.to_string_lossy().to_string())
                        .unwrap_or_default()
                ));
            }
            fallback_note = format!(
                " - custom WAV not found: {}",
                if args.custom_wav.is_empty() {
                    "not chosen"
                } else {
                    args.custom_wav
                }
            );
            sound = CHIME;
        }

        if sound == SYSTEM_LABEL || is_system(sound) {
            let chosen = if is_system(args.system_sound) {
                args.system_sound
            } else {
                SYSTEM_SOUNDS[0]
            };
            self.backend.beep(system_flags(chosen));
            return Ok(format!(
                "Windows system sound '{}' (system volume){fallback_note}",
                chosen
            ));
        }

        if !is_generated(sound) {
            fallback_note = format!(" - unknown sound '{sound}'{fallback_note}");
            sound = CHIME;
        }

        let path = ensure_wav_file(&self.cache_dir, sound, args.shape, args.volume, cycles)
            .map_err(|e| format!("could not render the sound: {e}"))?;
        self.backend.play_file(&path.to_string_lossy(), PLAY_FILE_FLAGS);
        let times = if cycles > 1 {
            format!(" x{cycles}")
        } else {
            String::new()
        };
        Ok(format!(
            "{sound}{times}, {}, volume {}%{fallback_note}",
            args.shape.label().to_lowercase(),
            args.volume
        ))
    }

    /// Cuts off any sound that is still playing.
    pub fn stop(&self) {
        self.backend.purge();
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::path::{Path, PathBuf};
    use std::sync::{Arc, Mutex};

    // The lab volume: the plain baseline the synthesis assertions compare against.
    const DEFAULT_VOLUME: u32 = 80;

    // --- the seam -----------------------------------------------------------

    struct Recording {
        played: Mutex<Vec<(String, u32)>>,
        beeps: Mutex<Vec<u32>>,
        purges: Mutex<Vec<()>>,
    }

    impl Backend for Recording {
        fn play_file(&self, path: &str, flags: u32) {
            self.played.lock().unwrap().push((path.to_string(), flags));
        }

        fn beep(&self, flags: u32) {
            self.beeps.lock().unwrap().push(flags);
        }

        fn purge(&self) {
            self.purges.lock().unwrap().push(());
        }
    }

    fn player(dir: &Path) -> (Player, Arc<Recording>) {
        let recording = Arc::new(Recording {
            played: Mutex::default(),
            beeps: Mutex::default(),
            purges: Mutex::default(),
        });
        (
            Player::new(dir, recording.clone()),
            recording,
        )
    }

    struct PlaySpec {
        sound: &'static str,
        shape: Shape,
        volume: u32,
        repeats: u32,
        custom_wav: String,
        system_sound: &'static str,
    }

    fn spec(sound: &'static str) -> PlaySpec {
        PlaySpec {
            sound,
            shape: TONE_SHAPES[0],
            volume: DEFAULT_VOLUME,
            repeats: 1,
            custom_wav: String::new(),
            system_sound: SYSTEM_SOUNDS[0],
        }
    }

    fn play(player: &Player, spec: PlaySpec) -> String {
        player
            .play(PlayArgs {
                sound: spec.sound,
                shape: spec.shape,
                volume: spec.volume,
                repeats: spec.repeats,
                custom_wav: &spec.custom_wav,
                system_sound: spec.system_sound,
            })
            .expect("the recording backend cannot fail to play")
    }

    // --- decoding helpers -----------------------------------------------------

    /// Decodes a rendered WAV byte string into (channels, width, rate, samples).
    fn decode(data: &[u8]) -> (u16, u16, u32, Vec<i16>) {
        assert!(
            data.len() > 44,
            "a rendered wav must carry a header and samples, got {} bytes",
            data.len()
        );
        assert_eq!(&data[0..4], b"RIFF", "the wav must start with RIFF");
        assert_eq!(&data[8..12], b"WAVE", "the wav must carry the WAVE mark");
        let u16_at = |at: usize| u16::from_le_bytes([data[at], data[at + 1]]);
        let u32_at = |at: usize| {
            u32::from_le_bytes([data[at], data[at + 1], data[at + 2], data[at + 3]])
        };
        let channels = u16_at(22);
        let rate = u32_at(24);
        let width = u16_at(34);
        let frames = (data.len() - 44) / 2;
        let samples: Vec<i16> = (0..frames)
            .map(|i| {
                let at = 44 + i * 2;
                i16::from_le_bytes([data[at], data[at + 1]])
            })
            .collect();
        (channels, width, rate, samples)
    }

    fn duration_of(data: &[u8]) -> f64 {
        let (_, _, rate, samples) = decode(data);
        samples.len() as f64 / rate as f64
    }

    fn peak_of(data: &[u8]) -> u32 {
        decode(data)
            .3
            .iter()
            .map(|s| (*s as i32).unsigned_abs())
            .max()
            .expect("a rendered wav must hold samples")
    }

    fn tone(freq: Option<f64>, duration: f64) -> Tone {
        Tone {
            freq,
            duration,
            ..Tone::default()
        }
    }

    fn sine(freq: f64, duration: f64) -> Tone {
        tone(Some(freq), duration)
    }

    fn scratch(name: &str) -> PathBuf {
        let dir = std::env::temp_dir().join(format!("{name}-{}", std::process::id()));
        let _ = std::fs::remove_dir_all(&dir);
        std::fs::create_dir_all(&dir).expect("the test directory creates");
        dir
    }

    // --- synthesis --------------------------------------------------------------

    #[test]
    fn synthesize_builds_a_mono_16_bit_wav() {
        let data = synthesize(&[sine(1000.0, 0.5)], TONE_SHAPES[0], DEFAULT_VOLUME);

        let (channels, width, rate, samples) = decode(&data);
        assert_eq!(channels, 1, "the wav must be mono");
        assert_eq!(width, 16, "the wav must be 16-bit");
        assert_eq!(rate, SAMPLE_RATE);
        assert_eq!(
            samples.len(),
            (0.5 * SAMPLE_RATE as f64) as usize,
            "half a second renders the matching frame count"
        );
    }

    #[test]
    fn silent_gaps_render_silence() {
        let data = synthesize(&[tone(None, 0.05)], TONE_SHAPES[0], DEFAULT_VOLUME);

        assert!(
            decode(&data).3.iter().all(|s| *s == 0),
            "a tone without a frequency must render silence"
        );
    }

    #[test]
    fn tones_are_audible_but_click_free() {
        let samples = decode(&synthesize(&[sine(1000.0, 0.3)], TONE_SHAPES[0], DEFAULT_VOLUME)).3;

        let peak = samples.iter().map(|s| s.unsigned_abs()).max().unwrap();
        assert!(peak > 10_000, "the tone must be clearly audible, peak {peak}");
        let first = samples[0].unsigned_abs();
        let last = samples[samples.len() - 1].unsigned_abs();
        assert!(first < 500, "the attack ramp stops the first click, got {first}");
        assert!(last < 500, "the release ramp stops the last click, got {last}");
    }

    #[test]
    fn volume_scales_the_peak() {
        let peak = |volume: u32| {
            decode(&synthesize(&[sine(1000.0, 0.3)], TONE_SHAPES[0], volume))
                .3
                .iter()
                .map(|s| s.unsigned_abs())
                .max()
                .unwrap()
        };
        let loud = peak(100);
        let quiet = peak(20);

        assert!(quiet > 0, "volume 20 must not silence the tone");
        assert!(quiet < loud / 2, "volume 20 must sit under half of volume 100");
    }

    #[test]
    fn tone_shapes_change_the_samples_but_not_the_length() {
        let render = |shape: Shape| synthesize(&[sine(1000.0, 0.2)], shape, DEFAULT_VOLUME);
        let sine_wav = render(TONE_SHAPES[0]);
        let square_wav = render(TONE_SHAPES[1]);
        let triangle_wav = render(TONE_SHAPES[2]);

        assert_eq!(
            sine_wav.len(),
            square_wav.len(),
            "shapes must not change the length"
        );
        assert_eq!(
            sine_wav.len(),
            triangle_wav.len(),
            "shapes must not change the length"
        );
        assert_ne!(sine_wav, square_wav, "square must sound different from sine");
        assert_ne!(sine_wav, triangle_wav, "triangle must sound different from sine");
    }

    #[test]
    fn a_glide_sweeps_through_more_than_one_frequency() {
        let sweep = synthesize(
            &[Tone {
                glide_to: Some(1200.0),
                ..sine(600.0, 0.3)
            }],
            TONE_SHAPES[0],
            DEFAULT_VOLUME,
        );
        let steady = synthesize(&[sine(600.0, 0.3)], TONE_SHAPES[0], DEFAULT_VOLUME);

        assert_ne!(sweep, steady, "a glide must sound different from a steady tone");
        assert_eq!(sweep.len(), steady.len(), "a glide must not change the length");
    }

    #[test]
    fn every_generated_choice_renders() {
        for name in GENERATED_NAMES {
            let data = build_wav(name, TONE_SHAPES[0], DEFAULT_VOLUME, 1);
            assert!(duration_of(&data) > 0.1, "{name} must last over a tenth");
            let peak = peak_of(&data);
            assert!(peak > 5_000, "{name} must be audible, peak {peak}");
        }
    }

    #[test]
    fn the_long_alarm_outlasts_a_plain_beep() {
        let alarm = duration_of(&build_wav(TWO_TONE, TONE_SHAPES[0], DEFAULT_VOLUME, 1));
        let chime = duration_of(&build_wav(CHIME, TONE_SHAPES[0], DEFAULT_VOLUME, 1));
        let single = duration_of(&build_wav(SINGLE, TONE_SHAPES[0], DEFAULT_VOLUME, 1));

        assert!(alarm > single, "the two-tone alarm must outlast the single beep");
        assert!(chime > single, "the chime must outlast the single beep");
    }

    #[test]
    fn repeats_extend_the_sound_by_the_gap_once_each_time() {
        let once = duration_of(&build_wav(SINGLE, TONE_SHAPES[0], DEFAULT_VOLUME, 1));
        let thrice = duration_of(&build_wav(SINGLE, TONE_SHAPES[0], DEFAULT_VOLUME, 3));

        let expected = 3.0 * once + 2.0 * REPEAT_GAP_SECONDS;
        assert!(
            (thrice - expected).abs() < 0.01,
            "three repeats must take 3x the single plus two gaps: {thrice} vs {expected}"
        );
    }

    #[test]
    fn repeat_count_is_clamped_into_range() {
        assert_eq!(normalize_repeats(3), 3);
        assert_eq!(normalize_repeats(0), 1);
        assert_eq!(normalize_repeats(u32::MAX), MAX_REPEATS);
        assert_eq!(
            build_wav(SINGLE, TONE_SHAPES[0], DEFAULT_VOLUME, 99),
            build_wav(SINGLE, TONE_SHAPES[0], DEFAULT_VOLUME, MAX_REPEATS),
            "an out-of-range repeat must land on the clamped one"
        );
    }

    #[test]
    fn unknown_sounds_fall_back_to_the_chime() {
        assert_eq!(
            build_wav("not a sound at all", TONE_SHAPES[0], DEFAULT_VOLUME, 1),
            build_wav(CHIME, TONE_SHAPES[0], DEFAULT_VOLUME, 1),
            "an unknown name must render the chime"
        );
    }

    #[test]
    fn every_dropdown_entry_is_handled() {
        for name in SOUND_CHOICES {
            let handled = is_generated(name)
                || is_system(name)
                || name == SYSTEM_LABEL
                || name == SOUND_CUSTOM;
            assert!(handled, "{name} is offered in the UI but has no implementation");
        }
        assert!(
            !is_generated(SYSTEM_LABEL),
            "Windows plays the system sound itself"
        );
    }

    #[test]
    fn amplitude_from_volume_clamps_and_never_silences() {
        assert!((amplitude_from_volume(0) - MIN_AMPLITUDE).abs() < 1e-9);
        assert!((amplitude_from_volume(100) - MAX_AMPLITUDE).abs() < 1e-9);
        assert!((amplitude_from_volume(u32::MAX) - MAX_AMPLITUDE).abs() < 1e-9);
        let middle = amplitude_from_volume(50);
        assert!(MIN_AMPLITUDE < middle && middle < MAX_AMPLITUDE);
    }

    #[test]
    fn a_shape_label_maps_back_to_its_shape() {
        for shape in TONE_SHAPES {
            assert_eq!(shape_of(shape.label()), Some(shape));
        }
        assert_eq!(shape_of("chopped"), None);
    }

    #[test]
    fn cache_key_tracks_every_setting() {
        let base = cache_key(CHIME, TONE_SHAPES[0], 80, 1);

        assert_eq!(base.len(), 16, "the key is the 16 hex characters the cache names files by");
        assert_eq!(base, cache_key(CHIME, TONE_SHAPES[0], 80, 1), "same picks, same key");
        assert_ne!(base, cache_key(CHIME, TONE_SHAPES[0], 81, 1), "volume moves the key");
        assert_ne!(base, cache_key(CHIME, TONE_SHAPES[1], 80, 1), "shape moves the key");
        assert_ne!(base, cache_key(SINGLE, TONE_SHAPES[0], 80, 1), "sound moves the key");
        assert_ne!(base, cache_key(CHIME, TONE_SHAPES[0], 80, 3), "repeats move the key");
    }

    #[test]
    fn ensure_wav_file_renders_once_and_reuses_the_cache() {
        let dir = scratch("bs-sound-reuse");

        let first = ensure_wav_file(&dir, SINGLE, TONE_SHAPES[0], 80, 1)
            .expect("the wav renders into the cache");
        let stamp = std::fs::metadata(&first)
            .expect("the wav was written")
            .modified()
            .unwrap();
        let second = ensure_wav_file(&dir, SINGLE, TONE_SHAPES[0], 80, 1)
            .expect("the cached wav is reused");

        assert_eq!(first, second, "the same settings must reuse one path");
        assert_eq!(first.parent(), Some(dir.as_path()));
        assert!(
            std::fs::metadata(&first).expect("the wav was written").len() > 44,
            "the file must carry a header plus samples"
        );
        assert_eq!(
            stamp,
            std::fs::metadata(&second)
                .expect("the wav is still there")
                .modified()
                .unwrap(),
            "the cached file must not be rewritten"
        );
        let _ = std::fs::remove_dir_all(&dir);
    }

    #[test]
    fn cache_separates_different_settings() {
        let dir = scratch("bs-sound-sep");

        let quiet = ensure_wav_file(&dir, SINGLE, TONE_SHAPES[0], 20, 1).unwrap();
        let loud = ensure_wav_file(&dir, SINGLE, TONE_SHAPES[0], 100, 1).unwrap();
        let repeated = ensure_wav_file(&dir, SINGLE, TONE_SHAPES[0], 20, 3).unwrap();

        let unique: std::collections::HashSet<_> = [&quiet, &loud, &repeated]
            .iter()
            .map(|path| path.file_name().unwrap().to_owned())
            .collect();
        assert_eq!(
            unique.len(),
            3,
            "different settings must land in different cache files, got {unique:?}"
        );
        let _ = std::fs::remove_dir_all(&dir);
    }

    #[test]
    fn the_system_flags_match_the_watcher_mapping() {
        assert_eq!(system_flags("Exclamation"), MB_ICONEXCLAMATION);
        assert_eq!(system_flags("Asterisk"), MB_ICONASTERISK);
        assert_eq!(system_flags("Hand"), MB_ICONHAND);
        assert_eq!(system_flags("Question"), MB_ICONQUESTION);
        assert_eq!(system_flags("not a real entry"), MB_OK);
    }

    #[test]
    fn play_writes_a_cached_file_and_plays_it() {
        let dir = scratch("bs-sound-play");
        let (player, recording) = player(&dir);

        let mut spec = spec_of(SINGLE);
        spec.volume = 50;
        let description = played(&player, spec);

        assert!(
            description.contains("Single beep"),
            "the description names the sound: {description}"
        );
        let (path, flags) = recording.played.lock().unwrap()[0].clone();
        assert!(
            Path::new(&path).is_file(),
            "the played path must be a cached file on disk: {path}"
        );
        assert_eq!(flags, PLAY_FILE_FLAGS);
        let _ = std::fs::remove_dir_all(&dir);
    }

    fn spec_of(sound: &'static str) -> PlaySpec {
        spec(sound)
    }

    fn played(player: &Player, spec: PlaySpec) -> String {
        play(player, spec)
    }

    #[test]
    fn play_mentions_the_repeat_count() {
        let dir = scratch("bs-sound-repeats");
        let (player, _) = player(&dir);

        let mut three = spec_of(SINGLE);
        three.repeats = 3;
        let mut once = spec_of(SINGLE);
        once.repeats = 1;

        assert!(
            played(&player, three).contains("x3"),
            "three repeats are named"
        );
        assert!(
            !played(&player, once).contains("x1"),
            "a single play is not numbered"
        );
        let _ = std::fs::remove_dir_all(&dir);
    }

    #[test]
    fn play_falls_back_when_the_custom_wav_is_missing() {
        let dir = scratch("bs-sound-custom-missing");
        let (player, recording) = player(&dir);

        let mut spec = spec_of(SOUND_CUSTOM);
        spec.volume = 60;
        spec.custom_wav = "nowhere.wav".to_string();
        let description = played(&player, spec);

        assert!(
            description.contains("custom WAV not found"),
            "{description}"
        );
        assert!(description.contains(CHIME), "the fallback is named: {description}");
        let (path, _) = recording.played.lock().unwrap()[0].clone();
        assert!(Path::new(&path).is_file(), "{path}");
        let _ = std::fs::remove_dir_all(&dir);
    }

    #[test]
    fn play_uses_a_custom_wav_when_it_exists() {
        let dir = scratch("bs-sound-custom-present");
        let (player, recording) = player(&dir);
        let custom = dir.join("mine.wav");
        std::fs::write(&custom, build_wav(SINGLE, TONE_SHAPES[0], 40, 1)).unwrap();

        let mut spec = spec_of(SOUND_CUSTOM);
        spec.custom_wav = custom_str(&custom);
        let description = played(&player, spec);

        assert!(description.contains("mine.wav"), "{description}");
        assert_eq!(
            recording.played.lock().unwrap()[0],
            (custom_str(&custom), PLAY_FILE_FLAGS)
        );
        let _ = std::fs::remove_dir_all(&dir);
    }

    fn custom_str(path: &Path) -> String {
        path.to_string_lossy().to_string()
    }

    #[test]
    fn play_routes_system_sounds_through_a_beep() {
        let dir = scratch("bs-sound-system");
        let (player, recording) = player(&dir);

        let mut spec = spec_of(SYSTEM_LABEL);
        spec.system_sound = "Exclamation";
        let description = played(&player, spec);

        assert!(description.contains("Exclamation"), "{description}");
        assert_eq!(
            *recording.beeps.lock().unwrap(),
            vec![MB_ICONEXCLAMATION],
            "the system sound asks Windows to beep"
        );
        assert!(
            recording.played.lock().unwrap().is_empty(),
            "no wav file is played for a system sound"
        );
        let _ = std::fs::remove_dir_all(&dir);
    }

    #[test]
    fn stop_purges_whatever_is_playing() {
        let dir = scratch("bs-sound-stop");
        let (player, recording) = player(&dir);
        played(&player, spec_of(SINGLE));

        player.stop();

        assert_eq!(
            recording.purges.lock().unwrap().len(),
            1,
            "stop must cut off the sound still playing"
        );
        let _ = std::fs::remove_dir_all(&dir);
    }

    #[test]
    fn prewarm_renders_the_wav_in_the_background() {
        let dir = scratch("bs-sound-prewarm");
        let (player, _) = player(&dir);

        player.prewarm(SINGLE, TONE_SHAPES[0], 80, 2);

        let expected = dir.join(format!(
            "{}.wav",
            cache_key(SINGLE, TONE_SHAPES[0], 80, 2)
        ));
        std::thread::sleep(std::time::Duration::from_millis(300));
        assert!(
            expected.is_file(),
            "the prewarm thread must have rendered the wav"
        );
        let _ = std::fs::remove_dir_all(&dir);
    }

    #[test]
    fn prewarm_ignores_sounds_it_cannot_render() {
        let dir = scratch("bs-sound-prewarm-skip");
        let (player, _) = player(&dir);

        player.prewarm(SYSTEM_LABEL, TONE_SHAPES[0], DEFAULT_VOLUME, 1);

        std::thread::sleep(std::time::Duration::from_millis(200));
        let entries: Vec<_> = std::fs::read_dir(&dir)
            .expect("the test directory exists")
            .map(|entry| entry.unwrap().file_name())
            .collect();
        assert!(
            entries.is_empty(),
            "a sound the synthesiser cannot render must not reach the cache"
        );
        let _ = std::fs::remove_dir_all(&dir);
    }
}
