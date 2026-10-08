//! The Watcher's sound system, ported: synthesis, cache, and playback.
//!
//! The OS calls sit behind one seam (play a file, beep, purge) so tests record
//! instead of play, the way the Watcher's suite stubs `winsound`.

#[cfg(test)]
mod tests {
    use super::*;
    use std::collections::HashSet;
    use std::path::{Path, PathBuf};
    use std::sync::{Arc, Mutex};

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
        player.play(PlayArgs {
            sound: spec.sound,
            shape: spec.shape,
            volume: spec.volume,
            repeats: spec.repeats,
            custom_wav: &spec.custom_wav,
            system_sound: spec.system_sound,
        })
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
            .map(|s| s.unsigned_abs())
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
        dir
    }

    // --- synthesis --------------------------------------------------------------

    #[test]
    fn synthesize_builds_a_mono_16_bit_wav() {
        let data = synthesize(&[sine(1000.0, 0.5)], TONE_SHAPES[0], DEFAULT_VOLUME);

        let (channels, width, rate, samples) = decode(&data);
        assert_eq!(channels, 1, "the wav must be mono");
        assert_eq!(width, 2, "the wav must be 16-bit");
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
        assert!(
            !dir.exists(),
            "a sound the synthesiser cannot render must not reach the cache"
        );
        let _ = std::fs::remove_dir_all(&dir);
    }
}
