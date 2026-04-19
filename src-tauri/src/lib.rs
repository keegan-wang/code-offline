mod commands;
mod company_tags;
mod db;
mod hints;
mod history;
mod importer;
mod problem_sets;
mod runner;
mod scoring;
mod seed;
mod solutions;

use std::sync::Mutex;
use tauri::Manager;

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
    tauri::Builder::default()
        .plugin(tauri_plugin_opener::init())
        .setup(|app| {
            let data_dir = app
                .path()
                .app_data_dir()
                .expect("failed to resolve app data dir");
            let mut conn = db::open(data_dir).expect("open db");
            seed::seed_if_empty(&conn).expect("seed db");

            const BUNDLE_JSON: &str = include_str!("imported_bundle.json");
            match importer::import_bundle_str(&mut conn, BUNDLE_JSON) {
                Ok(stats) => {
                    if stats.inserted > 0 {
                        eprintln!(
                            "codeoff: imported {} new problems from embedded bundle ({} already present)",
                            stats.inserted, stats.skipped_duplicates
                        );
                    }
                }
                Err(e) => eprintln!("codeoff: embedded bundle import failed: {e}"),
            }

            app.manage(db::DbState {
                conn: Mutex::new(conn),
            });
            Ok(())
        })
        .invoke_handler(tauri::generate_handler![
            commands::list_problems,
            commands::get_problem,
            commands::get_sample_tests,
            commands::save_draft,
            commands::load_draft,
            commands::list_submissions,
            commands::detect_toolchains,
            commands::run_code,
            commands::import_bundle,
            commands::get_solution,
            commands::get_hints,
            commands::list_problem_sets,
            commands::get_problem_set,
            commands::get_stats,
            commands::list_all_submissions,
            commands::export_history,
            commands::import_history,
        ])
        .run(tauri::generate_context!())
        .expect("error while running tauri application");
}
