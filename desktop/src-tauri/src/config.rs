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

#[derive(Serialize, Deserialize)]
struct Stored {
    server: String,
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

/// Reads the saved address. A missing, damaged or refused file reads as none, so the
/// window opens the connect page instead of failing to start.
pub fn load(path: &Path) -> Option<Url> {
    let text = fs::read_to_string(path).ok()?;
    let stored: Stored = serde_json::from_str(&text).ok()?;
    normalise_server(&stored.server).ok()
}

pub fn save(path: &Path, server: &Url) -> io::Result<()> {
    if let Some(dir) = path.parent() {
        fs::create_dir_all(dir)?;
    }
    let stored = Stored {
        server: server.to_string(),
    };
    fs::write(path, serde_json::to_string_pretty(&stored)?)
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

        assert_eq!(load(&path), None, "a missing file must read as no server");

        let server = normalise_server("https://example.com:8443").unwrap();
        save(&path, &server).expect("the address should save into a directory it creates");
        assert_eq!(load(&path), Some(server));

        std::fs::write(&path, b"{ not json").unwrap();
        assert_eq!(load(&path), None, "a damaged file must read as no server");

        std::fs::write(&path, br#"{"server":"http://example.com"}"#).unwrap();
        assert_eq!(
            load(&path),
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
}
