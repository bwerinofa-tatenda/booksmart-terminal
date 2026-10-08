//! The server address the window opens, kept in one small JSON file.

use std::fs;
use std::io;
use std::path::Path;

use serde::{Deserialize, Serialize};
use tauri::Url;

#[derive(Debug, PartialEq, Eq)]
pub enum AddressError {
    Empty,
    Invalid,
    NotHttps,
    HasCredentials,
}

impl AddressError {
    /// The sentence the connect page shows under the field.
    pub fn message(&self) -> &'static str {
        match self {
            Self::Empty => "Enter the server address.",
            Self::Invalid => "That is not a valid address.",
            Self::NotHttps => "The address must start with https://",
            Self::HasCredentials => "Remove the user name and password from the address.",
        }
    }
}

/// Reduces what was typed or pasted to the one origin the window may open.
pub fn normalise_server(input: &str) -> Result<Url, AddressError> {
    let text = input.trim();
    if text.is_empty() {
        return Err(AddressError::Empty);
    }
    // "host:8443" alone parses as a URL whose scheme is "host", so the scheme is
    // decided by the separator and not by the parser.
    let with_scheme = if text.contains("://") {
        text.to_string()
    } else {
        format!("https://{text}")
    };
    let mut url = Url::parse(&with_scheme).map_err(|_| AddressError::Invalid)?;

    let loopback = matches!(url.host_str(), Some("localhost" | "127.0.0.1"));
    match url.scheme() {
        "https" => {}
        "http" if loopback => {}
        _ => return Err(AddressError::NotHttps),
    }
    if !url.username().is_empty() || url.password().is_some() {
        return Err(AddressError::HasCredentials);
    }
    // The origin becomes a URL pattern in the capability that lets the page raise a
    // toast, so a host may hold nothing a pattern could read as a wildcard.
    let plain_host = url.host_str().is_some_and(|host| {
        host.bytes()
            .all(|b| b.is_ascii_lowercase() || b.is_ascii_digit() || b == b'.' || b == b'-')
    });
    if !plain_host {
        return Err(AddressError::Invalid);
    }

    url.set_path("/");
    url.set_query(None);
    url.set_fragment(None);
    Ok(url)
}

/// What the shell starts with: the server address half and the sound half of
/// the one config file.
#[derive(Debug, PartialEq, Clone)]
pub struct Config {
    pub server: Option<Url>,
    pub sound: SoundSettings,
}

/// The sound settings, one object shared by the chime and the alerts. The
/// card edits it through the shell commands and shows the shell's coerced
/// answer, the way the Watcher tolerates a hand-edited file.
#[derive(Debug, PartialEq, Clone, Serialize, Deserialize)]
pub struct SoundSettings {
    pub chime_enabled: bool,
    pub interval_minutes: u32,
    pub sound: String,
    pub tone_shape: String,
    pub volume: u32,
    pub repeats: u32,
    pub system_sound: String,
    pub custom_wav: String,
    pub quiet_hours_enabled: bool,
    pub quiet_start: String,
    pub quiet_end: String,
    pub muted: bool,
    #[serde(skip)]
    pub skip_next: bool,
}

impl SoundSettings {
    /// The operator's own Watcher settings, so the installed chime takes over
    /// seamlessly. Nothing reads the Watcher's file at runtime.
    pub fn defaults() -> Self {
        Self {
            chime_enabled: true,
            interval_minutes: crate::chime::DEFAULT_INTERVAL_MINUTES,
            sound: crate::sound::BELL.to_string(),
            tone_shape: "Sine (soft)".to_string(),
            volume: 46,
            repeats: 1,
            system_sound: "Asterisk".to_string(),
            custom_wav: String::new(),
            quiet_hours_enabled: false,
            quiet_start: "22:00".to_string(),
            quiet_end: "07:00".to_string(),
            muted: false,
            skip_next: false,
        }
    }

    /// What the live in-memory state becomes from a page's edit: the supplied
    /// pairs are coerced as a hand-edited file would be, and a Skip next tick
    /// without an explicit value survives the edit.
    pub fn blend(supplied: &serde_json::Value, current: &Self) -> Self {
        let mut blended = Self::from_stored(Some(supplied));
        match supplied.get("skip_next") {
            Some(serde_json::Value::Bool(skip)) => blended.skip_next = *skip,
            _ => blended.skip_next = current.skip_next,
        }
        blended
    }

    /// A copy that is safe to store: Skip next is in-memory state, never
    /// written to config.json.
    pub fn persisted(&self) -> Self {
        let mut copy = self.clone();
        copy.skip_next = false;
        copy
    }

    /// Reads the `sound` block out of a stored file, merging with the defaults
    /// and coercing hand-edited values back into range: numbers clamp, numeric
    /// strings parse the way the Watcher's loader does, and a wrongly typed or
    /// unknown value falls back to that key's default.
    fn from_stored(stored: Option<&serde_json::Value>) -> Self {
        let defaults = Self::defaults();
        let empty = serde_json::json!({});
        let block = match stored {
            Some(serde_json::Value::Object(_)) => stored.unwrap(),
            _ => &empty,
        };
        let key = |name: &str| block.get(name);
        let is_shape = |label: &str| crate::sound::TONE_SHAPES.iter().any(|s| s.label() == label);
        let tone_shape = match key("tone_shape").and_then(|v| v.as_str()) {
            Some(shape) if is_shape(shape) => shape.to_string(),
            Some(_) => defaults.tone_shape,
            None => defaults.tone_shape,
        };
        let sound = match key("sound") {
            Some(serde_json::Value::String(name)) if is_known_sound(name) => name.clone(),
            Some(_) => defaults.sound,
            None => defaults.sound,
        };
        let system_sound = match key("system_sound").and_then(|v| v.as_str()) {
            Some(name) if crate::sound::is_system(name) => name.to_string(),
            Some(_) => defaults.system_sound,
            None => defaults.system_sound,
        };
        let quiet_time = |key_name: &str, default: chrono::NaiveTime| -> String {
            match key(key_name).and_then(|v| v.as_str()) {
                Some(text) => match crate::chime::parse_hhmm(text) {
                    Some(time) => crate::chime::format_hhmm(time),
                    None => crate::chime::format_hhmm(default),
                },
                None => crate::chime::format_hhmm(default),
            }
        };
        Self {
            chime_enabled: stored_bool(key("chime_enabled"), defaults.chime_enabled),
            interval_minutes: stored_u32(
                key("interval_minutes"),
                defaults.interval_minutes,
                crate::chime::MIN_INTERVAL_MINUTES,
                crate::chime::MAX_INTERVAL_MINUTES,
            ),
            sound,
            tone_shape,
            volume: stored_u32(key("volume"), defaults.volume, 0, 100),
            repeats: stored_u32(key("repeats"), defaults.repeats, 1, crate::sound::MAX_REPEATS),
            system_sound,
            custom_wav: stored_string(key("custom_wav"), &defaults.custom_wav),
            quiet_hours_enabled: stored_bool(
                key("quiet_hours_enabled"),
                defaults.quiet_hours_enabled,
            ),
            quiet_start: quiet_time("quiet_start", crate::chime::DEFAULT_QUIET_START),
            quiet_end: quiet_time("quiet_end", crate::chime::DEFAULT_QUIET_END),
            muted: stored_bool(key("muted"), defaults.muted),
            skip_next: false,
        }
    }
}

fn is_known_sound(name: &str) -> bool {
    crate::sound::is_generated(name)
        || crate::sound::is_system(name)
        || name == crate::sound::SYSTEM_LABEL
        || name == crate::sound::SOUND_CUSTOM
}

/// The Watcher coerces ints through `int(value)`, which reads digits out of
/// a string and truncates a float; anything else keeps the default.
fn stored_u32(value: Option<&serde_json::Value>, default: u32, min: u32, max: u32) -> u32 {
    let parsed = match value {
        Some(serde_json::Value::Number(n)) => n
            .as_i64()
            .or_else(|| n.as_f64().map(|f| f as i64)),
        Some(serde_json::Value::String(text)) => text.trim().parse::<i64>().ok(),
        _ => None,
    };
    parsed
        .map(|n| n.clamp(i64::from(min), i64::from(max)) as u32)
        .unwrap_or(default)
}

fn stored_bool(value: Option<&serde_json::Value>, default: bool) -> bool {
    match value {
        Some(serde_json::Value::Bool(flag)) => *flag,
        _ => default,
    }
}

fn stored_string(value: Option<&serde_json::Value>, default: &str) -> String {
    match value {
        Some(serde_json::Value::String(text)) => text.clone(),
        _ => default.to_string(),
    }
}

/// Reads the saved config. A missing, damaged or refused file reads as
/// defaults, so the window opens the connect page instead of failing to start
/// and the chime runs at the shipped settings.
pub fn load_config(path: &Path) -> Config {
    let stored = fs::read_to_string(path)
        .ok()
        .and_then(|text| serde_json::from_str::<serde_json::Value>(&text).ok());
    let server = stored
        .as_ref()
        .and_then(|value| value.get("server"))
        .and_then(|value| value.as_str())
        .and_then(|text| normalise_server(text).ok());
    let sound = SoundSettings::from_stored(stored.as_ref().and_then(|value| value.get("sound")));
    Config { server, sound }
}

/// Writes both halves of the config file atomically: a temporary file first,
/// then a rename, the way the Watcher saves its settings.
pub fn save_config(path: &Path, server: Option<&Url>, sound: &SoundSettings) -> io::Result<()> {
    if let Some(dir) = path.parent() {
        fs::create_dir_all(dir)?;
    }
    let stored = serde_json::json!({
        "server": server.map(|server| server.to_string()),
        "sound": sound,
    });
    let temporary = path.with_extension("json.tmp");
    fs::write(&temporary, serde_json::to_string_pretty(&stored)?)?;
    fs::rename(&temporary, path)
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::path::PathBuf;

    fn origin(input: &str) -> String {
        normalise_server(input)
            .unwrap_or_else(|e| panic!("{input:?} was refused as {e:?}, expected an address"))
            .to_string()
    }

    fn refusal(input: &str) -> AddressError {
        match normalise_server(input) {
            Ok(url) => panic!("{input:?} was accepted as {url}, expected a refusal"),
            Err(e) => e,
        }
    }

    #[test]
    fn a_bare_host_becomes_an_https_origin() {
        assert_eq!(origin("example.com"), "https://example.com/");
    }

    #[test]
    fn a_pasted_page_address_keeps_only_its_origin() {
        assert_eq!(
            origin("  https://example.com/gc/chart?x=1#y  "),
            "https://example.com/"
        );
    }

    #[test]
    fn a_port_survives() {
        assert_eq!(
            origin("https://example.com:8443/x"),
            "https://example.com:8443/"
        );
    }

    #[test]
    fn a_host_and_port_with_no_scheme_is_not_read_as_a_scheme() {
        assert_eq!(origin("example.com:8443"), "https://example.com:8443/");
    }

    #[test]
    fn the_host_is_lowercased() {
        assert_eq!(origin("EXAMPLE.com"), "https://example.com/");
    }

    #[test]
    fn plain_http_is_allowed_on_this_machine_only() {
        assert_eq!(origin("http://localhost:5173/gc"), "http://localhost:5173/");
        assert_eq!(origin("http://127.0.0.1:5173"), "http://127.0.0.1:5173/");
        assert_eq!(refusal("http://example.com"), AddressError::NotHttps);
        assert_eq!(
            refusal("http://localhost.example.com"),
            AddressError::NotHttps
        );
    }

    #[test]
    fn another_scheme_is_refused() {
        assert_eq!(refusal("ftp://example.com"), AddressError::NotHttps);
        assert_eq!(refusal("file:///C:/Windows"), AddressError::NotHttps);
    }

    #[test]
    fn an_address_with_credentials_is_refused() {
        assert_eq!(
            refusal("https://user:secret@example.com"),
            AddressError::HasCredentials
        );
        assert_eq!(
            refusal("https://user@example.com"),
            AddressError::HasCredentials
        );
    }

    #[test]
    fn an_empty_address_is_refused() {
        assert_eq!(refusal(""), AddressError::Empty);
        assert_eq!(refusal("   "), AddressError::Empty);
    }

    #[test]
    fn text_that_is_not_an_address_is_refused() {
        assert_eq!(refusal("https://"), AddressError::Invalid);
        assert_eq!(refusal("exa mple.com"), AddressError::Invalid);
        assert_eq!(refusal("javascript:alert(1)"), AddressError::Invalid);
    }

    #[test]
    fn a_host_that_is_a_pattern_or_an_ipv6_literal_is_refused() {
        assert_eq!(refusal("https://*.example.com"), AddressError::Invalid);
        assert_eq!(refusal("https://[::1]:8443"), AddressError::Invalid);
    }

    #[test]
    fn a_saved_address_reads_back_and_a_damaged_file_reads_as_none() {
        let dir = std::env::temp_dir().join(format!("bs-desktop-config-{}", std::process::id()));
        let _ = std::fs::remove_dir_all(&dir);
        let path = dir.join("nested").join("config.json");

        assert_eq!(
            load_config(&path).server,
            None,
            "a missing file must read as no server"
        );

        let server = normalise_server("https://example.com:8443").unwrap();
        save_config(&path, Some(&server), &SoundSettings::defaults())
            .expect("the address should save into a directory it creates");
        assert_eq!(load_config(&path).server, Some(server));

        std::fs::write(&path, b"{ not json").unwrap();
        let config = load_config(&path);
        assert_eq!(
            config.server,
            None,
            "a damaged file must read as no server"
        );
        assert_eq!(
            config.sound,
            SoundSettings::defaults(),
            "a damaged file must read as the default sound settings"
        );

        std::fs::write(&path, br#"{"server":"http://example.com"}"#).unwrap();
        assert_eq!(
            load_config(&path).server,
            None,
            "a stored address that the rules refuse must read as no server"
        );

        let _ = std::fs::remove_dir_all(&dir);
    }

    // --- the sound block ----------------------------------------------------

    fn sound_dir(name: &str) -> PathBuf {
        let dir = std::env::temp_dir().join(format!("{name}-{}", std::process::id()));
        let _ = std::fs::remove_dir_all(&dir);
        dir
    }

    #[test]
    fn the_shipped_sound_defaults_are_the_operators_watcher_settings() {
        let defaults = SoundSettings::defaults();

        assert!(defaults.chime_enabled);
        assert_eq!(defaults.interval_minutes, 30);
        assert_eq!(defaults.sound, "Bell (single strike)");
        assert_eq!(defaults.tone_shape, "Sine (soft)");
        assert_eq!(defaults.volume, 46);
        assert_eq!(defaults.repeats, 1);
        assert_eq!(defaults.system_sound, "Asterisk");
        assert_eq!(defaults.custom_wav, "");
        assert!(!defaults.quiet_hours_enabled);
        assert_eq!(defaults.quiet_start, "22:00");
        assert_eq!(defaults.quiet_end, "07:00");
        assert!(!defaults.muted);
    }

    #[test]
    fn a_hand_edited_sound_block_is_coerced_back_into_range() {
        let dir = sound_dir("bs-config-sound-coerce");
        let path = dir.join("config.json");
        std::fs::create_dir_all(&dir).unwrap();
        std::fs::write(
            &path,
            br#"{"server":"https://example.com","sound":{
                "interval_minutes": 0,
                "volume": 400,
                "repeats": 99,
                "tone_shape": "chopped",
                "sound": 123,
                "quiet_hours_enabled": "yes",
                "custom_wav": 7
            }}"#,
        )
        .unwrap();

        let config = load_config(&path);
        assert_eq!(
            config.server.as_ref().and_then(|s| s.host_str()),
            Some("example.com"),
            "the server half must survive a bad sound block"
        );
        let sound = &config.sound;
        assert_eq!(sound.interval_minutes, 1, "below the range clamps up");
        assert_eq!(sound.volume, 100, "above the range clamps down");
        assert_eq!(sound.repeats, 5, "repeats clamp to the supported range");
        assert_eq!(
            sound.tone_shape, "Sine (soft)",
            "an unknown shape falls back to the default"
        );
        assert_eq!(
            sound.sound, "Bell (single strike)",
            "a wrongly typed sound name falls back to the default"
        );
        assert!(
            !sound.quiet_hours_enabled,
            "a non-boolean flag keeps the default"
        );
        assert_eq!(
            sound.custom_wav, "",
            "a non-string path keeps the default"
        );

        let _ = std::fs::remove_dir_all(&dir);
    }

    #[test]
    fn a_partial_sound_block_merges_with_the_defaults() {
        let dir = sound_dir("bs-config-sound-partial");
        let path = dir.join("config.json");
        std::fs::create_dir_all(&dir).unwrap();
        std::fs::write(
            &path,
            br#"{"server":"https://example.com","sound":{"volume": 46}}"#,
        )
        .unwrap();

        let config = load_config(&path);
        assert_eq!(config.sound.volume, 46);
        assert_eq!(
            config.sound,
            {
                let mut defaults = SoundSettings::defaults();
                defaults.volume = 46;
                defaults
            },
            "every unset key reads as its default"
        );

        let _ = std::fs::remove_dir_all(&dir);
    }

    #[test]
    fn a_config_file_without_a_sound_block_reads_the_defaults() {
        let dir = sound_dir("bs-config-sound-old");
        let path = dir.join("config.json");
        std::fs::create_dir_all(&dir).unwrap();
        std::fs::write(&path, br#"{"server":"https://localhost/"}"#).unwrap();

        let config = load_config(&path);
        assert_eq!(
            config.server.as_ref().map(|s| s.to_string()),
            Some("https://localhost/".to_string())
        );
        assert_eq!(config.sound, SoundSettings::defaults());

        let _ = std::fs::remove_dir_all(&dir);
    }

    #[test]
    fn the_sound_settings_round_trip_through_the_config_file() {
        let dir = sound_dir("bs-config-sound-roundtrip");
        let path = dir.join("nested").join("config.json");
        let server = normalise_server("https://example.com:8443").unwrap();

        let mut sound = SoundSettings::defaults();
        sound.sound = "Chime (ding-dong)".to_string();
        sound.volume = 60;
        sound.repeats = 3;
        sound.quiet_hours_enabled = true;
        sound.muted = true;
        save_config(&path, Some(&server), &sound)
            .expect("the sound block saves into a directory it creates");

        let config = load_config(&path);
        assert_eq!(config.server.as_ref(), Some(&server));
        assert_eq!(config.sound, sound);

        let leftovers: Vec<String> = std::fs::read_dir(path.parent().unwrap())
            .unwrap()
            .map(|entry| entry.unwrap().file_name().to_string_lossy().to_string())
            .collect();
        assert_eq!(
            leftovers,
            vec!["config.json".to_string()],
            "the atomic save must leave no temporary file behind"
        );

        std::fs::write(&path, b"{ not json").unwrap();
        let config = load_config(&path);
        assert_eq!(
            config.sound,
            SoundSettings::defaults(),
            "a damaged file must read as the defaults"
        );
        assert_eq!(config.server, None);

        let _ = std::fs::remove_dir_all(&dir);
    }

    // --- what an edit through the page becomes -------------------------------

    fn blend_payload(json: &str) -> SoundSettings {
        let current = SoundSettings::defaults();
        let value: serde_json::Value = serde_json::from_str(json).unwrap();
        SoundSettings::blend(&value, &current)
    }

    #[test]
    fn an_edit_coerces_the_supplied_pairs() {
        let blended = blend_payload(r#"{"volume": 500, "repeats": 0, "tone_shape": "chopped"}"#);
        assert_eq!(blended.volume, 100);
        assert_eq!(blended.repeats, 1);
        assert_eq!(blended.tone_shape, "Sine (soft)");
    }

    #[test]
    fn a_pending_skip_survives_an_edit_that_does_not_mention_it() {
        let current = {
            let mut settings = SoundSettings::defaults();
            settings.skip_next = true;
            settings
        };

        let blended = SoundSettings::blend(&serde_json::json!({"volume": 60}), &current);

        assert!(blended.skip_next, "the Skip next button does not lose its tick");
        assert_eq!(blended.volume, 60);
    }

    #[test]
    fn the_payloads_skip_value_wins_when_present() {
        let current = SoundSettings::defaults();

        let cleared = SoundSettings::blend(&serde_json::json!({"skip_next": false}), &current);
        assert!(!cleared.skip_next);

        let set = SoundSettings::blend(&serde_json::json!({"skip_next": true}), &current);
        assert!(set.skip_next);
    }

    #[test]
    fn a_copy_of_the_settings_never_carries_the_skip_into_the_file() {
        let mut current = SoundSettings::defaults();
        current.skip_next = true;

        let persisted = current.persisted();

        assert!(!persisted.skip_next, "skip next is in-memory state only");
        assert_eq!(persisted.volume, current.volume, "the real settings ride along");
    }
}
