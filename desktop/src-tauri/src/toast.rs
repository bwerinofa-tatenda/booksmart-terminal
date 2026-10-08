//! Native toasts for the alerts the terminal page raises, and the click that opens one.

use serde::Deserialize;
use tauri::{AppHandle, Manager};
use tauri_winrt_notification::Toast;

pub const TITLE_MAX: usize = 80;
pub const BODY_MAX: usize = 240;
const APP_NAME: &str = "BookSmart";
const CUT_MARK: &str = "...";

/// What the page sends through `window.__BOOKSMART_DESKTOP__.notify`.
#[derive(Debug, Deserialize)]
pub struct NotifyMessage {
    pub title: String,
    pub body: String,
    pub silent: bool,
    pub route: Option<String>,
}

/// A message made safe to show: clipped text, and a route only when it is a page route.
#[derive(Debug)]
pub struct Alert {
    pub title: String,
    pub body: String,
    pub silent: bool,
    pub route: Option<String>,
}

impl Alert {
    /// The alert the tray's test item sends. The page's own test uses the same words.
    pub fn test() -> Self {
        Self {
            title: APP_NAME.to_string(),
            body: "Notifications are working.".to_string(),
            silent: false,
            route: None,
        }
    }
}

impl From<NotifyMessage> for Alert {
    fn from(message: NotifyMessage) -> Self {
        let title = clip(&message.title, TITLE_MAX);
        Self {
            title: if title.is_empty() {
                APP_NAME.to_string()
            } else {
                title
            },
            body: clip(&message.body, BODY_MAX),
            silent: message.silent,
            route: message.route.filter(|route| valid_route(route)),
        }
    }
}

/// True for `/<two letters>/<page>`, the only shape the page's router accepts from a click.
pub fn valid_route(route: &str) -> bool {
    let lower = |part: &str| !part.is_empty() && part.bytes().all(|b| b.is_ascii_lowercase());
    let mut parts = route.split('/');
    parts.next() == Some("")
        && parts.next().is_some_and(|part| part.len() == 2 && lower(part))
        && parts.next().is_some_and(lower)
        && parts.next().is_none()
}

/// Turns control characters into spaces, trims, and cuts to `max` characters.
pub fn clip(text: &str, max: usize) -> String {
    let flat: String = text
        .chars()
        .map(|c| if c.is_control() { ' ' } else { c })
        .collect();
    let flat = flat.trim();
    if flat.chars().count() <= max {
        return flat.to_string();
    }
    let kept: String = flat
        .chars()
        .take(max.saturating_sub(CUT_MARK.len()))
        .collect();
    format!("{kept}{CUT_MARK}")
}

/// Shows the toast. A click brings the window forward and, when the alert carries a
/// route, tells the page to open it.
pub fn show(app: &AppHandle, alert: Alert) -> Result<(), String> {
    let handle = app.clone();
    let route = alert.route;
    let mut toast = Toast::new(&app_id(app))
        .title(&alert.title)
        .on_activated(move |_| {
            crate::reveal(&handle);
            if let Some(route) = &route {
                open_route(&handle, route);
            }
            Ok(())
        });
    if !alert.body.is_empty() {
        toast = toast.text1(&alert.body);
    }
    // A toast never speaks on its own; the shell plays the chosen sound when
    // the alert is not marked silent, so the two never stack.
    toast = toast.sound(None);
    toast.show().map_err(|e| e.to_string())
}

fn open_route(app: &AppHandle, route: &str) {
    let Some(window) = app.get_webview_window(crate::MAIN) else {
        return;
    };
    let detail = serde_json::json!({ "route": route });
    let _ = window.eval(format!(
        "window.dispatchEvent(new CustomEvent('booksmart:open', {{ detail: {detail} }}))"
    ));
}

// Windows shows a toast only for an app id it knows. The installer registers the
// bundle identifier on the Start menu shortcut; a dev build has no shortcut.
fn app_id(app: &AppHandle) -> String {
    if cfg!(debug_assertions) {
        Toast::POWERSHELL_APP_ID.to_string()
    } else {
        app.config().identifier.clone()
    }
}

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
