#[cfg(test)]
mod tests {
    use super::*;

    fn message(json: &str) -> NotifyMessage {
        serde_json::from_str(json).unwrap_or_else(|e| panic!("{json} did not parse: {e}"))
    }

    #[test]
    fn a_page_route_is_two_lowercase_segments() {
        for route in ["/gc/chart", "/es/intel", "/nq/settings"] {
            assert!(valid_route(route), "{route:?} should be a page route");
        }
    }

    #[test]
    fn anything_else_is_not_a_page_route() {
        for route in [
            "",
            "/",
            "/gc",
            "/gc/",
            "gc/chart",
            "/GC/chart",
            "/gcx/chart",
            "/g/chart",
            "/gc/ch4rt",
            "/gc/chart/",
            "/gc/chart/extra",
            "/gc/chart?x=1",
            "/gc/chart#a",
            "//evil.example/x",
            "https://evil.example/gc/chart",
            "/gc/chart');alert(1);('",
        ] {
            assert!(!valid_route(route), "{route:?} should be refused");
        }
    }

    #[test]
    fn short_text_is_left_alone() {
        assert_eq!(clip("GC bias changed", 80), "GC bias changed");
    }

    #[test]
    fn long_text_is_cut_to_the_limit_with_a_mark() {
        assert_eq!(clip("abcdefgh", 5), "ab...");
        assert_eq!(clip("abcde", 5), "abcde");
    }

    #[test]
    fn the_cut_counts_characters_not_bytes() {
        let accented = "\u{e9}".repeat(7);
        assert_eq!(clip(&accented, 5), format!("{}...", "\u{e9}".repeat(2)));
    }

    #[test]
    fn line_breaks_and_control_characters_become_spaces() {
        assert_eq!(clip("a\nb\tc\u{0}d", 20), "a b c d");
        assert_eq!(clip("  padded  ", 20), "padded");
    }

    #[test]
    fn the_page_message_parses_with_or_without_a_route() {
        let with_route =
            message(r#"{"title":"GC","body":"Large buy","silent":true,"route":"/gc/chart"}"#);
        assert_eq!(with_route.title, "GC");
        assert_eq!(with_route.body, "Large buy");
        assert!(with_route.silent);
        assert_eq!(with_route.route.as_deref(), Some("/gc/chart"));

        let without = message(r#"{"title":"BookSmart","body":"x","silent":false,"route":null}"#);
        assert_eq!(without.route, None);
    }

    #[test]
    fn an_alert_keeps_a_page_route_and_drops_any_other() {
        let kept = Alert::from(message(
            r#"{"title":"GC","body":"b","silent":false,"route":"/gc/chart"}"#,
        ));
        assert_eq!(kept.route.as_deref(), Some("/gc/chart"));

        let dropped = Alert::from(message(
            r#"{"title":"GC","body":"b","silent":false,"route":"/gc/chart');alert(1);('"}"#,
        ));
        assert_eq!(dropped.route, None);
    }

    #[test]
    fn an_alert_clips_its_title_and_body() {
        let long = "x".repeat(1_000);
        let alert = Alert::from(NotifyMessage {
            title: long.clone(),
            body: long,
            silent: true,
            route: None,
        });
        assert_eq!(alert.title.chars().count(), TITLE_MAX);
        assert_eq!(alert.body.chars().count(), BODY_MAX);
        assert!(alert.silent);
    }

    #[test]
    fn an_alert_with_an_empty_title_falls_back_to_the_app_name() {
        let alert = Alert::from(message(
            r#"{"title":"  ","body":"b","silent":false,"route":null}"#,
        ));
        assert_eq!(alert.title, "BookSmart");
    }
}
