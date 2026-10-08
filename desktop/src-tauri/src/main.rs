#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

mod chime;
mod config;
mod nav;
mod sound;
mod toast;
mod tray;

use std::net::TcpStream;
use std::path::PathBuf;
use std::process::Command;
use std::sync::RwLock;
use std::time::Duration;

use tauri::ipc::CapabilityBuilder;
use tauri::webview::NewWindowResponse;
use tauri::window::Color;
use tauri::{
    AppHandle, Manager, State, Url, WebviewUrl, WebviewWindow, WebviewWindowBuilder, WindowEvent,
};
use tauri_plugin_autostart::MacosLauncher;
use tauri_plugin_window_state::{AppHandleExt, StateFlags};

use nav::Decision;

pub const MAIN: &str = "main";
const WINDOW_STATE_FILE: &str = "window-state.json";
// WebView2 serves the bundled page from this host; `nav::is_local` names the same one.
const CHANGE_PAGE: &str = "http://tauri.localhost/index.html?change=1";
const CONNECT_TIMEOUT: Duration = Duration::from_secs(4);
const REFUSED: &str = "This page may not call that command.";

// This list replaces wry's defaults, which are the first three features. The rest keep
// timers and the renderer awake while the window sits in the tray, which is when a
// heads-up alert has to fire on time.
const BROWSER_ARGS: &str = "--disable-features=msWebOOUI,msPdfOOUI,msSmartScreenProtection,IntensiveWakeUpThrottling --disable-background-timer-throttling --disable-renderer-backgrounding --disable-backgrounding-occluded-windows";

pub struct Shell {
    config_path: PathBuf,
    server: RwLock<Option<Url>>,
}

impl Shell {
    fn server(&self) -> Option<Url> {
        self.server.read().ok().and_then(|server| server.clone())
    }
}

/// Brings the window back from the tray, or from behind other windows.
pub fn reveal(app: &AppHandle) {
    if let Some(window) = app.get_webview_window(MAIN) {
        let _ = window.show();
        let _ = window.unminimize();
        let _ = window.set_focus();
    }
}

/// Sends the window back to the connect page with the address field open.
pub fn change_server(app: &AppHandle) {
    let (Some(window), Ok(page)) = (app.get_webview_window(MAIN), Url::parse(CHANGE_PAGE)) else {
        return;
    };
    let _ = window.navigate(page);
    reveal(app);
}

// Tauri's own access list already limits each command to one kind of page. These two
// checks repeat that limit against the address the window is on, so a mistake in a
// capability file can't open a command to the wrong page.
fn require_connect_page(window: &WebviewWindow) -> Result<(), String> {
    match window.url() {
        Ok(url) if nav::is_local(&url) => Ok(()),
        _ => Err(REFUSED.to_string()),
    }
}

fn require_server_page(window: &WebviewWindow, shell: &Shell) -> Result<(), String> {
    match (window.url(), shell.server()) {
        (Ok(url), Some(server)) if nav::same_origin(&url, &server) => Ok(()),
        _ => Err(REFUSED.to_string()),
    }
}

#[tauri::command]
fn get_server(window: WebviewWindow, shell: State<Shell>) -> Result<Option<String>, String> {
    require_connect_page(&window)?;
    Ok(shell.server().map(|server| server.to_string()))
}

#[tauri::command]
fn set_server(
    app: AppHandle,
    window: WebviewWindow,
    shell: State<Shell>,
    address: String,
) -> Result<String, String> {
    require_connect_page(&window)?;
    let server = config::normalise_server(&address).map_err(|e| e.message().to_string())?;
    // The sound block rides along untouched: the shell's one file holds both halves.
    let sound = config::load_config(&shell.config_path).sound;
    config::save_config(&shell.config_path, Some(&server), &sound)
        .map_err(|_| "The address could not be saved.".to_string())?;
    allow_server(&app, &server).map_err(|e| e.to_string())?;
    if let Ok(mut current) = shell.server.write() {
        *current = Some(server.clone());
    }
    Ok(server.to_string())
}

/// Opens the terminal once the server answers. The connect page keeps calling this
/// until it does, so the window never lands on the browser's own error page.
#[tauri::command]
async fn connect(window: WebviewWindow, shell: State<'_, Shell>) -> Result<(), String> {
    require_connect_page(&window)?;
    let server = shell
        .server()
        .ok_or_else(|| "No server address is set.".to_string())?;
    let target = server.clone();
    let answered = tauri::async_runtime::spawn_blocking(move || reachable(&target))
        .await
        .unwrap_or(false);
    if !answered {
        return Err("The server did not answer.".to_string());
    }
    window.navigate(server).map_err(|e| e.to_string())
}

#[tauri::command]
fn notify(
    app: AppHandle,
    window: WebviewWindow,
    shell: State<Shell>,
    message: toast::NotifyMessage,
) -> Result<(), String> {
    require_server_page(&window, &shell)?;
    toast::show(&app, message.into())
}

fn reachable(server: &Url) -> bool {
    let Ok(addresses) = server.socket_addrs(|| None) else {
        return false;
    };
    addresses
        .iter()
        .any(|address| TcpStream::connect_timeout(address, CONNECT_TIMEOUT).is_ok())
}

/// Lets the terminal's own origin, and no other remote page, call `notify`.
fn allow_server(app: &AppHandle, server: &Url) -> tauri::Result<()> {
    app.add_capability(
        CapabilityBuilder::new("terminal-server")
            .local(false)
            .remote(server.origin().ascii_serialization())
            .window(MAIN)
            .permission("allow-notify"),
    )
}

// `nav::decide` marks only web and mail links as external, so nothing else reaches
// the system's protocol handler.
fn hand_off(url: &Url) {
    let _ = Command::new("rundll32")
        .args(["url.dll,FileProtocolHandler", url.as_str()])
        .spawn();
}

fn decide(app: &AppHandle, url: &Url) -> Decision {
    let server = app.state::<Shell>().server();
    nav::decide(url, server.as_ref())
}

fn window_flags() -> StateFlags {
    StateFlags::all() & !StateFlags::VISIBLE
}

// The plugin writes its file only when the app exits, and an app that lives in the
// tray usually ends with Windows instead, so the size and position are written here.
fn save_window(app: &AppHandle) {
    let _ = app.save_window_state(window_flags());
}

fn open_window(app: &AppHandle) -> tauri::Result<WebviewWindow> {
    let on_navigation = app.clone();
    let on_new_window = app.clone();
    let window = WebviewWindowBuilder::new(app, MAIN, WebviewUrl::App("index.html".into()))
        .title("BookSmart")
        .inner_size(1440.0, 900.0)
        .min_inner_size(960.0, 600.0)
        .center()
        .visible(false)
        .background_color(Color(10, 11, 13, 255))
        .additional_browser_args(BROWSER_ARGS)
        .zoom_hotkeys_enabled(true)
        .initialization_script(include_str!("bridge.js"))
        .on_navigation(move |url| match decide(&on_navigation, url) {
            Decision::Allow => true,
            Decision::External => {
                hand_off(url);
                false
            }
            Decision::Block => false,
        })
        .on_new_window(move |url, _features| {
            match decide(&on_new_window, &url) {
                Decision::Allow => {
                    if let Some(window) = on_new_window.get_webview_window(MAIN) {
                        let _ = window.navigate(url);
                    }
                }
                Decision::External => hand_off(&url),
                Decision::Block => {}
            }
            NewWindowResponse::Deny
        })
        .build()?;
    Ok(window)
}

fn main() {
    tauri::Builder::default()
        .plugin(tauri_plugin_single_instance::init(|app, _args, _cwd| {
            reveal(app)
        }))
        .plugin(tauri_plugin_autostart::init(
            MacosLauncher::LaunchAgent,
            None,
        ))
        .plugin(
            tauri_plugin_window_state::Builder::default()
                .with_filename(WINDOW_STATE_FILE)
                .with_state_flags(window_flags())
                .build(),
        )
        .invoke_handler(tauri::generate_handler![
            get_server, set_server, connect, notify
        ])
        .on_window_event(|window, event| match event {
            // Closing the window keeps the app, and its alerts, running in the tray.
            WindowEvent::CloseRequested { api, .. } => {
                api.prevent_close();
                save_window(window.app_handle());
                let _ = window.hide();
            }
            WindowEvent::Focused(false) if window.is_visible().unwrap_or(false) => {
                save_window(window.app_handle());
            }
            _ => {}
        })
        .setup(|app| {
            let handle = app.handle().clone();
            let config_dir = app.path().app_config_dir()?;
            let first_run = !config_dir.join(WINDOW_STATE_FILE).exists();
            let config_path = config_dir.join("config.json");
            let stored = config::load_config(&config_path);
            let server = stored.server;
            if let Some(server) = &server {
                allow_server(&handle, server)?;
            }
            app.manage(Shell {
                config_path,
                server: RwLock::new(server),
            });

            let window = open_window(&handle)?;
            if first_run {
                window.maximize()?;
            }
            window.show()?;
            tray::build(&handle)?;
            Ok(())
        })
        .run(tauri::generate_context!())
        .expect("the desktop shell failed to start");
}
