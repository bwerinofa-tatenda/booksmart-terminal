#[cfg(test)]
mod tests {
    use super::*;

    fn url(text: &str) -> Url {
        Url::parse(text).unwrap_or_else(|e| panic!("{text:?} is not a URL: {e}"))
    }

    fn decided(target: &str, server: Option<&str>) -> Decision {
        let server = server.map(url);
        decide(&url(target), server.as_ref())
    }

    const SERVER: Option<&str> = Some("https://example.com/");

    #[test]
    fn the_bundled_connect_page_is_local() {
        assert!(is_local(&url("http://tauri.localhost/index.html?change=1")));
        assert!(is_local(&url("https://tauri.localhost/")));
    }

    #[test]
    fn a_host_that_only_looks_like_the_connect_page_is_not_local() {
        assert!(!is_local(&url("https://tauri.localhost.example.com/")));
        assert!(!is_local(&url("https://example.com/tauri.localhost")));
        assert!(!is_local(&url("ftp://tauri.localhost/")));
    }

    #[test]
    fn same_origin_compares_scheme_host_and_port() {
        let server = url("https://example.com/");
        assert!(same_origin(&url("https://example.com/gc/chart?x=1"), &server));
        assert!(same_origin(&url("https://example.com:443/"), &server));
        assert!(!same_origin(&url("http://example.com/"), &server));
        assert!(!same_origin(&url("https://example.com:8443/"), &server));
        assert!(!same_origin(&url("https://www.example.com/"), &server));
        assert!(!same_origin(&url("https://example.com.evil.net/"), &server));
    }

    #[test]
    fn the_connect_page_and_the_server_load_in_the_window() {
        assert_eq!(
            decided("http://tauri.localhost/index.html", SERVER),
            Decision::Allow
        );
        assert_eq!(
            decided("https://example.com/gc/chart", SERVER),
            Decision::Allow
        );
        assert_eq!(decided("about:blank", SERVER), Decision::Allow);
    }

    #[test]
    fn another_site_opens_in_the_browser() {
        assert_eq!(
            decided("https://news.example.org/story", SERVER),
            Decision::External
        );
        assert_eq!(
            decided("https://example.com.evil.net/", SERVER),
            Decision::External
        );
        assert_eq!(decided("http://example.com/", SERVER), Decision::External);
        assert_eq!(
            decided("mailto:desk@example.com", SERVER),
            Decision::External
        );
    }

    #[test]
    fn with_no_server_set_every_site_is_another_site() {
        assert_eq!(decided("https://example.com/", None), Decision::External);
        assert_eq!(
            decided("http://tauri.localhost/index.html", None),
            Decision::Allow
        );
    }

    #[test]
    fn a_scheme_that_could_run_something_is_blocked() {
        assert_eq!(decided("file:///C:/Windows/", SERVER), Decision::Block);
        assert_eq!(decided("ms-settings:privacy", SERVER), Decision::Block);
        assert_eq!(decided("javascript:alert(1)", SERVER), Decision::Block);
        assert_eq!(
            decided("data:text/html,<p>x</p>", SERVER),
            Decision::Block
        );
    }
}
