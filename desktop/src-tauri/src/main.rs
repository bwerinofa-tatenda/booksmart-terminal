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
use std::sync::{Arc, RwLock};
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

use chrono::Local;

pub const MAIN: &str = "main";

/// The last-chime line before the first chime, the Watcher's own words.
pub const NO_CHIMES_YET: &str = "no chimes yet";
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
    sound: RwLock<config::SoundSettings>,
    last_chime: RwLock<String>,
    player: sound::Player,
}

impl Shell {
    fn server(&self) -> Option<Url> {
        self.server.read().ok().and_then(|server| server.clone())
    }

    fn sound(&self) -> config::SoundSettings {
        self.sound
            .read()
            .map(|sound| sound.clone())
            .unwrap_or_else(|_| config::SoundSettings::defaults())
    }

    fn last_chime(&self) -> String {
        self.last_chime.read().map(|last| last.clone()).unwrap_or_default()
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
    let alert: toast::Alert = message.into();
    // The toast never speaks on its own: when the alert is not marked silent the
    // shell plays the chosen sound, so the chime settings govern every noise.
    if alert.silent {
        return toast::show(&app, alert);
    }
    let settings = shell.sound();
    let _ = shell.player.play(sound::PlayArgs {
        sound: &settings.sound,
        shape: sound::shape_of(&settings.tone_shape).unwrap_or(sound::TONE_SHAPES[0]),
        volume: settings.volume,
        repeats: settings.repeats,
        custom_wav: &settings.custom_wav,
        system_sound: &settings.system_sound,
    });
    // A silent flag on the toast, not the alert: the tray's test item keeps its
    // own sound, while the page's alert hears only the shell's chosen one.
    let mut silenced = alert;
    silenced.silent = true;
    toast::show(&app, silenced)
}

#[tauri::command]
fn get_sound(window: WebviewWindow, shell: State<Shell>) -> Result<serde_json::Value, String> {
    require_server_page(&window, &shell)?;
    let settings = shell.sound();
    sound_answer(shell, &settings)
}

/// One answer shape for both sound commands: the settings, the skip tick, the
/// last-chime line, and the vocabulary the card builds its pickers from.
fn sound_answer(shell: State<Shell>, settings: &config::SoundSettings) -> Result<serde_json::Value, String> {
    let mut answer = serde_json::to_value(settings).map_err(|e| e.to_string())?;
    if let Some(object) = answer.as_object_mut() {
        object.insert("skip_next".into(), serde_json::json!(settings.skip_next));
        object.insert("last_chime".into(), serde_json::json!(shell.last_chime()));
        object.insert(
            "choices".into(),
            serde_json::json!(sound::SOUND_CHOICES),
        );
        object.insert(
            "shapes".into(),
            serde_json::json!(sound::TONE_SHAPES.iter().map(|shape| shape.label()).collect::<Vec<_>>()),
        );
        object.insert(
            "system_sounds".into(),
            serde_json::json!(sound::SYSTEM_SOUNDS),
        );
        object.insert(
            "interval_hint".into(),
            serde_json::json!(interval_hint(settings.interval_minutes)),
        );
    }
    Ok(answer)
}

/// The Watcher's hint wording for the schedule: what the grid does and the
/// three bell times coming next.
fn interval_hint(minutes: u32) -> String {
    let next = chime::preview_boundaries(Local::now().naive_local(), minutes, 3)
        .map(|moments| {
            moments
                .iter()
                .map(|moment| chime::format_hhmm(moment.time()))
                .collect::<Vec<_>>()
                .join(", ")
        })
        .unwrap_or_default();
    format!("{} - next: {}", chime::describe_interval(minutes), next)
}

#[tauri::command]
fn set_sound(
    window: WebviewWindow,
    shell: State<Shell>,
    sound: serde_json::Value,
) -> Result<serde_json::Value, String> {
    require_server_page(&window, &shell)?;
    let blended = config::SoundSettings::blend(&sound, &shell.sound());
    config::save_config(
        &shell.config_path,
        shell.server().as_ref(),
        &blended.persisted(),
    )
    .map_err(|_| "The sound settings could not be saved.".to_string())?;
    if let Ok(mut current) = shell.sound.write() {
        *current = blended.clone();
    }
    // The next chime of this choice starts instantly, the way the Watcher
    // renders ahead when its settings change.
    if sound::is_generated(&blended.sound) {
        shell.player.prewarm(
            &blended.sound,
            sound::shape_of(&blended.tone_shape).unwrap_or(sound::TONE_SHAPES[0]),
            blended.volume,
            blended.repeats,
        );
    }
    sound_answer(shell, &blended)
}

/// A test of the chosen sound, which respects mute but not quiet hours, the
/// way the Watcher does.
#[tauri::command]
fn test_sound(window: WebviewWindow, shell: State<Shell>) -> Result<String, String> {
    require_server_page(&window, &shell)?;
    let settings = shell.sound();
    if settings.muted {
        return Err("The sound is muted, so the test played nothing.".to_string());
    }
    let args = sound::PlayArgs {
        sound: &settings.sound,
        shape: sound::shape_of(&settings.tone_shape).unwrap_or(sound::TONE_SHAPES[0]),
        volume: settings.volume,
        repeats: settings.repeats,
        custom_wav: &settings.custom_wav,
        system_sound: &settings.system_sound,
    };
    shell
        .player
        .play(args)
        .map_err(|e| format!("could not play the sound: {e}"))
}

#[tauri::command]
fn stop_sound(window: WebviewWindow, shell: State<Shell>) -> Result<(), String> {
    require_server_page(&window, &shell)?;
    shell.player.stop();
    Ok(())
}

// --- the chime thread -----------------------------------------------------

/// Runs the bell grid: every bell time on the interval grid, the shell decides
/// whether the sound plays and folds the notes into the one last-chime line.
struct ShellDue {
    app: AppHandle,
}

impl chime::OnDue for ShellDue {
    fn on_due(&self, due: chrono::NaiveDateTime, missed: u32, late_seconds: f64) {
        let shell = self.app.state::<Shell>();
        let mut settings = shell.sound.write().expect("the sound lock");
        if !settings.chime_enabled {
            return;
        }
        let skip = std::mem::take(&mut settings.skip_next);
        let quiet_until = if settings.quiet_hours_enabled {
            let now = Local::now().naive_local();
            if chime::in_quiet_hours(
                now.time(),
                chime::parse_hhmm(&settings.quiet_start).unwrap_or(chime::DEFAULT_QUIET_START),
                chime::parse_hhmm(&settings.quiet_end).unwrap_or(chime::DEFAULT_QUIET_END),
            ) {
                Some(settings.quiet_end.clone())
            } else {
                None
            }
        } else {
            None
        };
        let outcome = chime::decide_due(skip, settings.muted, quiet_until.as_deref());
        let description = if outcome == chime::DueOutcome::Play {
            let args = sound::PlayArgs {
                sound: &settings.sound,
                shape: sound::shape_of(&settings.tone_shape).unwrap_or(sound::TONE_SHAPES[0]),
                volume: settings.volume,
                repeats: settings.repeats,
                custom_wav: &settings.custom_wav,
                system_sound: &settings.system_sound,
            };
            match shell.player.play(args) {
                Ok(description) => Some(description),
                // A sound that fails to render leaves the last-chime line
                // standing, the way the Watcher's failed chime only logged.
                Err(_) => return,
            }
        } else {
            None
        };
        let line = chime::due_line(
            due,
            missed,
            late_seconds,
            outcome,
            description.as_deref(),
            quiet_until.as_deref(),
        );
        let mut last = shell.last_chime.write().expect("the last-chime lock");
        *last = line;
    }
}

/// Reads the interval off the shell, so a changed setting rebuilds the grid.
struct ShellInterval {
    app: AppHandle,
}

impl chime::IntervalSource for ShellInterval {
    fn interval(&self) -> u32 {
        self.app.state::<Shell>().sound.read().map(|s| s.interval_minutes).unwrap_or_default()
    }
}

/// Starts the polling loop once; the app lives in the tray, so the chime keeps
/// running with the window closed.
fn start_chime(app: &AppHandle) -> tauri::Result<()> {
    let scheduler = Arc::new(chime::Scheduler::new(
        ShellDue {
            app: app.clone(),
        },
        ShellInterval {
            app: app.clone(),
        },
    ));
    std::thread::Builder::new()
        .name("booksmart-chime".to_string())
        .spawn(move || scheduler.run())
        .map_err(|e| tauri::Error::Anyhow(e.into()))?;
    Ok(())
}

fn reachable(server: &Url) -> bool {
    let Ok(addresses) = server.socket_addrs(|| None) else {
        return false;
    };
    addresses
        .iter()
        .any(|address| TcpStream::connect_timeout(address, CONNECT_TIMEOUT).is_ok())
}

/// Lets the terminal's own origin, and no other remote page, call `notify` or
/// read and edit the sound.
fn allow_server(app: &AppHandle, server: &Url) -> tauri::Result<()> {
    app.add_capability(
        CapabilityBuilder::new("terminal-server")
            .local(false)
            .remote(server.origin().ascii_serialization())
            .window(MAIN)
            .permission("allow-notify")
            .permission("allow-get-sound")
            .permission("allow-set-sound")
            .permission("allow-test-sound")
            .permission("allow-stop-sound"),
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
    // TEMP instrumentation: a windows-subsystem binary has no stderr, so the
    // hook drops the panic text into a file for diagnosis. Removed after the
    // startup defect is found.
    let default_hook = std::panic::take_hook();
    std::panic::set_hook(Box::new(move |info| {
        let _ = std::fs::write(
            "D:\\rust\\target\\booksmart-panic.log",
            format!("{info}\n"),
        );
        default_hook(info);
    }));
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
            get_server, set_server, connect, notify, get_sound, set_sound, test_sound, stop_sound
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
            let player = sound::Player::new(
                &config_dir.join("cache"),
                Arc::new(sound::WindowsBackend),
            );
            player.prewarm(
                &stored.sound.sound,
                sound::shape_of(&stored.sound.tone_shape).unwrap_or(sound::TONE_SHAPES[0]),
                stored.sound.volume,
                stored.sound.repeats,
            );
            app.manage(Shell {
                config_path,
                server: RwLock::new(server),
                sound: RwLock::new(stored.sound),
                last_chime: RwLock::new(NO_CHIMES_YET.to_string()),
                player,
            });
            start_chime(app.handle())?;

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
