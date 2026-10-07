//! The tray icon and its menu.

use tauri::menu::{CheckMenuItem, Menu, MenuItem, PredefinedMenuItem};
use tauri::tray::{MouseButton, MouseButtonState, TrayIconBuilder, TrayIconEvent};
use tauri::{AppHandle, Manager};
use tauri_plugin_autostart::ManagerExt;

use crate::toast::{self, Alert};

pub fn build(app: &AppHandle) -> tauri::Result<()> {
    let starts_with_windows = app.autolaunch().is_enabled().unwrap_or(false);

    let open = MenuItem::with_id(app, "open", "Open BookSmart", true, None::<&str>)?;
    let reload = MenuItem::with_id(app, "reload", "Reload", true, None::<&str>)?;
    let test = MenuItem::with_id(app, "test", "Send test notification", true, None::<&str>)?;
    let autostart = CheckMenuItem::with_id(
        app,
        "autostart",
        "Start with Windows",
        true,
        starts_with_windows,
        None::<&str>,
    )?;
    let server = MenuItem::with_id(app, "server", "Change server", true, None::<&str>)?;
    let quit = MenuItem::with_id(app, "quit", "Quit", true, None::<&str>)?;
    let menu = Menu::with_items(
        app,
        &[
            &open,
            &reload,
            &PredefinedMenuItem::separator(app)?,
            &test,
            &autostart,
            &server,
            &PredefinedMenuItem::separator(app)?,
            &quit,
        ],
    )?;

    let mut tray = TrayIconBuilder::with_id("main")
        .tooltip("BookSmart")
        .menu(&menu)
        .show_menu_on_left_click(false)
        .on_menu_event(move |app, event| match event.id().as_ref() {
            "open" => crate::reveal(app),
            "reload" => {
                if let Some(window) = app.get_webview_window(crate::MAIN) {
                    let _ = window.reload();
                }
            }
            "test" => {
                let _ = toast::show(app, Alert::test());
            }
            "autostart" => set_autostart(app, &autostart),
            "server" => crate::change_server(app),
            "quit" => app.exit(0),
            _ => {}
        })
        .on_tray_icon_event(|tray, event| {
            if let TrayIconEvent::Click {
                button: MouseButton::Left,
                button_state: MouseButtonState::Up,
                ..
            } = event
            {
                crate::reveal(tray.app_handle());
            }
        });
    if let Some(icon) = app.default_window_icon() {
        tray = tray.icon(icon.clone());
    }
    tray.build(app)?;
    Ok(())
}

// The click has already flipped the tick, so the tick is what the user asked for.
// When the registry write fails the tick goes back to what is true.
fn set_autostart(app: &AppHandle, item: &CheckMenuItem<tauri::Wry>) {
    let wanted = item.is_checked().unwrap_or(false);
    let manager = app.autolaunch();
    let done = if wanted {
        manager.enable()
    } else {
        manager.disable()
    };
    if done.is_err() {
        let _ = item.set_checked(!wanted);
    }
}
