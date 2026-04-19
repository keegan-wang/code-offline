use crate::db::{self, DbState};
use crate::importer;
use crate::runner::{self, CaseInput, Language, RunReport, ToolchainStatus};
use crate::hints;
use crate::history::{self, ImportReport};
use crate::problem_sets::{self, ProblemSet};
use crate::scoring;
use crate::solutions;
use serde::Serialize;
use std::collections::HashMap;
use std::path::PathBuf;
use tauri::{AppHandle, Manager, State};

#[derive(Serialize)]
pub struct ImportResult {
    pub inserted: usize,
    pub skipped_duplicates: usize,
}

#[tauri::command]
pub fn import_bundle(
    state: State<DbState>,
    path: String,
) -> Result<ImportResult, String> {
    let mut conn = state.conn.lock().map_err(|e| e.to_string())?;
    let stats = importer::import_bundle(&mut conn, &PathBuf::from(path))
        .map_err(|e| e.to_string())?;
    Ok(ImportResult {
        inserted: stats.inserted,
        skipped_duplicates: stats.skipped_duplicates,
    })
}

fn map_err<E: std::fmt::Display>(e: E) -> String {
    e.to_string()
}

#[tauri::command]
pub fn list_problems(state: State<DbState>) -> Result<Vec<db::ProblemSummary>, String> {
    let conn = state.conn.lock().map_err(|e| e.to_string())?;
    db::list_problems(&conn).map_err(map_err)
}

#[tauri::command]
pub fn get_problem(state: State<DbState>, slug: String) -> Result<Option<db::Problem>, String> {
    let conn = state.conn.lock().map_err(|e| e.to_string())?;
    db::get_problem(&conn, &slug).map_err(map_err)
}

#[tauri::command]
pub fn get_sample_tests(
    state: State<DbState>,
    problem_id: i64,
) -> Result<Vec<db::TestCase>, String> {
    let conn = state.conn.lock().map_err(|e| e.to_string())?;
    db::get_test_cases(&conn, problem_id, true).map_err(map_err)
}

#[tauri::command]
pub fn save_draft(
    state: State<DbState>,
    problem_id: i64,
    language: String,
    source: String,
) -> Result<(), String> {
    let conn = state.conn.lock().map_err(|e| e.to_string())?;
    db::save_draft(&conn, problem_id, &language, &source).map_err(map_err)
}

#[tauri::command]
pub fn load_draft(
    state: State<DbState>,
    problem_id: i64,
    language: String,
) -> Result<Option<String>, String> {
    let conn = state.conn.lock().map_err(|e| e.to_string())?;
    db::load_draft(&conn, problem_id, &language).map_err(map_err)
}

#[tauri::command]
pub fn list_submissions(
    state: State<DbState>,
    problem_id: i64,
) -> Result<Vec<db::Submission>, String> {
    let conn = state.conn.lock().map_err(|e| e.to_string())?;
    db::list_submissions(&conn, problem_id).map_err(map_err)
}

#[tauri::command]
pub fn detect_toolchains() -> ToolchainStatus {
    runner::detect_toolchains()
}

#[tauri::command]
pub fn run_code(
    app: AppHandle,
    state: State<DbState>,
    problem_id: i64,
    language: String,
    source: String,
    run_all_tests: bool,
    custom_input: Option<String>,
    hints_used: Option<i64>,
) -> Result<RunReport, String> {
    let lang = Language::from_str(&language).ok_or_else(|| format!("unknown language {language}"))?;

    let (cases, time_limit, difficulty) = {
        let conn = state.conn.lock().map_err(|e| e.to_string())?;
        let problem = db::get_problem(&conn, &slug_from_id(&conn, problem_id)?)
            .map_err(map_err)?
            .ok_or_else(|| "problem not found".to_string())?;
        let time_limit = problem.time_limit_ms as u64;
        let difficulty = problem.difficulty.clone();
        let pair = if let Some(custom) = custom_input {
            (
                vec![CaseInput {
                    input: custom,
                    expected: String::new(),
                }],
                time_limit,
            )
        } else {
            let cases = db::get_test_cases(&conn, problem_id, !run_all_tests).map_err(map_err)?;
            let mapped = cases
                .into_iter()
                .map(|c| CaseInput {
                    input: c.input,
                    expected: c.expected_output,
                })
                .collect();
            (mapped, time_limit)
        };
        (pair.0, pair.1, difficulty)
    };

    let workdir = app
        .path()
        .app_cache_dir()
        .map_err(|e| e.to_string())?
        .join("runs")
        .join(format!("p{problem_id}_{}", std::process::id()));

    let mut report = runner::run_all(lang, &source, &cases, time_limit, &workdir).map_err(map_err)?;

    if run_all_tests {
        let conn = state.conn.lock().map_err(|e| e.to_string())?;
        let hints_used = hints_used.unwrap_or(0).max(0);
        let is_accepted = report.verdict == "Accepted";
        let first_accept = is_accepted
            && !db::already_solved(&conn, problem_id).unwrap_or(true);
        let points = if first_accept {
            scoring::award(&difficulty, hints_used)
        } else {
            0
        };
        let _ = db::record_submission(
            &conn,
            problem_id,
            &language,
            &source,
            &report.verdict,
            report.total_runtime_ms as i64,
            hints_used,
            points,
        );
        report.points_awarded = points;
        report.total_points = db::get_stats(&conn).map(|s| s.total_points).unwrap_or(0);
    }

    Ok(report)
}

#[derive(Serialize)]
pub struct SolutionBundle {
    pub solutions: HashMap<String, String>,
    pub available: bool,
    pub note: String,
}

#[tauri::command]
pub fn get_solution(
    state: State<DbState>,
    slug: String,
) -> Result<SolutionBundle, String> {
    let source = {
        let conn = state.conn.lock().map_err(|e| e.to_string())?;
        conn.query_row(
            "SELECT source FROM problems WHERE slug = ?1",
            [&slug],
            |row| row.get::<_, String>(0),
        )
        .map_err(|e| e.to_string())?
    };

    match solutions::for_slug(&slug) {
        Some(sols) if !sols.is_empty() => Ok(SolutionBundle {
            solutions: sols,
            available: true,
            note: "Reference implementation. Try solving it yourself first.".to_string(),
        }),
        _ => {
            let note = if source == "builtin" {
                "No reference solution is bundled for this problem yet."
                    .to_string()
            } else {
                format!(
                    "No reference solution is bundled for problems imported from '{}'. \
                     Only the built-in problems ship with answer keys.",
                    source
                )
            };
            Ok(SolutionBundle {
                solutions: HashMap::new(),
                available: false,
                note,
            })
        }
    }
}

#[derive(Serialize)]
pub struct HintBundle {
    pub hints: Vec<String>,
    pub available: bool,
    pub note: String,
}

#[tauri::command]
pub fn get_hints(state: State<DbState>, slug: String) -> Result<HintBundle, String> {
    let source = {
        let conn = state.conn.lock().map_err(|e| e.to_string())?;
        conn.query_row(
            "SELECT source FROM problems WHERE slug = ?1",
            [&slug],
            |row| row.get::<_, String>(0),
        )
        .map_err(|e| e.to_string())?
    };

    match hints::for_slug(&slug) {
        Some(hs) if !hs.is_empty() => Ok(HintBundle {
            hints: hs,
            available: true,
            note: "Hints are revealed one at a time. Try the next step yourself before peeking."
                .to_string(),
        }),
        _ => {
            let note = if source == "builtin" {
                "No hints are bundled for this problem yet.".to_string()
            } else {
                format!(
                    "No hints are bundled for problems imported from '{}'. \
                     Only the built-in problems ship with progressive hints.",
                    source
                )
            };
            Ok(HintBundle {
                hints: Vec::new(),
                available: false,
                note,
            })
        }
    }
}

#[derive(Serialize)]
pub struct ProblemSetSummary {
    pub slug: String,
    pub name: String,
    pub description: String,
    pub category: String,
    pub icon: String,
    /// How many problems in the set are actually available in the local DB.
    pub available_count: usize,
    pub total_count: usize,
    /// How many of the available problems the user has solved.
    pub solved_count: usize,
}

fn available_slugs(conn: &rusqlite::Connection) -> Result<std::collections::HashSet<String>, String> {
    let mut stmt = conn
        .prepare("SELECT slug FROM problems")
        .map_err(|e| e.to_string())?;
    let rows = stmt
        .query_map([], |row| row.get::<_, String>(0))
        .map_err(|e| e.to_string())?;
    let mut set = std::collections::HashSet::new();
    for r in rows {
        set.insert(r.map_err(|e| e.to_string())?);
    }
    Ok(set)
}

fn solved_slugs(conn: &rusqlite::Connection) -> Result<std::collections::HashSet<String>, String> {
    let mut stmt = conn
        .prepare(
            "SELECT p.slug FROM problems p WHERE EXISTS \
             (SELECT 1 FROM submissions s WHERE s.problem_id = p.id AND s.verdict = 'Accepted')",
        )
        .map_err(|e| e.to_string())?;
    let rows = stmt
        .query_map([], |row| row.get::<_, String>(0))
        .map_err(|e| e.to_string())?;
    let mut set = std::collections::HashSet::new();
    for r in rows {
        set.insert(r.map_err(|e| e.to_string())?);
    }
    Ok(set)
}

#[tauri::command]
pub fn list_problem_sets(state: State<DbState>) -> Result<Vec<ProblemSetSummary>, String> {
    let conn = state.conn.lock().map_err(|e| e.to_string())?;
    let available = available_slugs(&conn)?;
    let solved = solved_slugs(&conn)?;
    drop(conn);

    let sets = problem_sets::all();
    let mut out = Vec::with_capacity(sets.len());
    for s in sets {
        let total = s.problem_slugs.len();
        let present: Vec<&String> = s
            .problem_slugs
            .iter()
            .filter(|sl| available.contains(sl.as_str()))
            .collect();
        let available_count = present.len();
        let solved_count = present
            .iter()
            .filter(|sl| solved.contains(sl.as_str()))
            .count();
        if available_count == 0 {
            // Suppress sets whose problems aren't in the DB at all.
            continue;
        }
        out.push(ProblemSetSummary {
            slug: s.slug,
            name: s.name,
            description: s.description,
            category: s.category,
            icon: s.icon,
            available_count,
            total_count: total,
            solved_count,
        });
    }
    Ok(out)
}

#[derive(Serialize)]
pub struct ProblemSetDetail {
    #[serde(flatten)]
    pub summary: ProblemSetSummary,
    /// Only slugs that actually exist in the local DB, preserving original order.
    pub problem_slugs: Vec<String>,
}

#[tauri::command]
pub fn get_problem_set(
    state: State<DbState>,
    slug: String,
) -> Result<Option<ProblemSetDetail>, String> {
    let set: Option<ProblemSet> = problem_sets::get(&slug);
    let Some(set) = set else {
        return Ok(None);
    };
    let conn = state.conn.lock().map_err(|e| e.to_string())?;
    let available = available_slugs(&conn)?;
    let solved = solved_slugs(&conn)?;
    drop(conn);

    let total = set.problem_slugs.len();
    let slugs: Vec<String> = set
        .problem_slugs
        .into_iter()
        .filter(|s| available.contains(s))
        .collect();
    let available_count = slugs.len();
    let solved_count = slugs.iter().filter(|s| solved.contains(s.as_str())).count();

    Ok(Some(ProblemSetDetail {
        summary: ProblemSetSummary {
            slug: set.slug,
            name: set.name,
            description: set.description,
            category: set.category,
            icon: set.icon,
            available_count,
            total_count: total,
            solved_count,
        },
        problem_slugs: slugs,
    }))
}

#[tauri::command]
pub fn get_stats(state: State<DbState>) -> Result<db::Stats, String> {
    let conn = state.conn.lock().map_err(|e| e.to_string())?;
    db::get_stats(&conn).map_err(map_err)
}

#[tauri::command]
pub fn list_all_submissions(state: State<DbState>) -> Result<Vec<db::SubmissionRecord>, String> {
    let conn = state.conn.lock().map_err(|e| e.to_string())?;
    db::list_all_submissions(&conn).map_err(map_err)
}

#[tauri::command]
pub fn export_history(state: State<DbState>) -> Result<String, String> {
    let conn = state.conn.lock().map_err(|e| e.to_string())?;
    history::export_json(&conn).map_err(map_err)
}

#[tauri::command]
pub fn import_history(state: State<DbState>, json: String) -> Result<ImportReport, String> {
    let mut conn = state.conn.lock().map_err(|e| e.to_string())?;
    history::import_json(&mut conn, &json).map_err(map_err)
}

fn slug_from_id(conn: &rusqlite::Connection, id: i64) -> Result<String, String> {
    conn.query_row("SELECT slug FROM problems WHERE id = ?1", [id], |row| {
        row.get::<_, String>(0)
    })
    .map_err(|e| e.to_string())
}
