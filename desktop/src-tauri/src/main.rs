#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

mod config;
mod nav;
mod toast;

fn main() {
    tauri::Builder::default()
        .run(tauri::generate_context!())
        .expect("the desktop shell failed to start");
}
