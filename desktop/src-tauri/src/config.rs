#[cfg(test)]
mod tests {
    use super::*;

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
}
