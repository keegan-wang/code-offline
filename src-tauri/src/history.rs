//! Portable history export/import.
//!
//! The export format is keyed on problem `slug` (our stable, install-
//! independent identifier), so a JSON file exported on machine A can be
//! imported on machine B even though the problems' auto-increment ids
//! differ between installs.
//!
//! Import rules
//! ------------
//! * Submissions whose `problem_slug` isn't present locally are skipped
//!   (e.g. the new machine hasn't imported the Codeforces bundle yet).
//!   The count is reported back to the UI as `skipped_missing_problem`.
//! * Exact duplicates are skipped via a natural-key dedup on
//!   (problem_id, created_at, language, verdict, source). This makes
//!   re-importing idempotent and safe for merging two sources.
//! * The first-solve points invariant is preserved: if the local DB
//!   already has an Accepted submission for a problem, any incoming
//!   rows for that problem are forced to `points = 0` so the user can't
//!   double-count their tier progress by re-importing old history.

use anyhow::{anyhow, Context, Result};
use rusqlite::Connection;
use serde::{Deserialize, Serialize};

use crate::db;

pub const SCHEMA_ID: &str = "codeoff.history.v1";

#[derive(Debug, Serialize, Deserialize, Clone)]
pub struct ExportedSubmission {
    pub problem_slug: String,
    pub problem_title: String,
    pub difficulty: String,
    pub language: String,
    pub source: String,
    pub verdict: String,
    pub runtime_ms: i64,
    pub hints_used: i64,
    pub points: i64,
    pub created_at: String,
}

#[derive(Debug, Serialize, Deserialize, Clone)]
pub struct ExportFile {
    pub schema: String,
    pub exported_at: String,
    pub app_version: String,
    pub stats: db::Stats,
    pub submissions: Vec<ExportedSubmission>,
}

#[derive(Debug, Serialize, Deserialize, Clone, Default)]
pub struct ImportReport {
    pub imported: i64,
    pub skipped_duplicate: i64,
    pub skipped_missing_problem: i64,
    pub missing_slugs: Vec<String>,
    pub imported_points: i64,
    pub schema: String,
}

pub fn export_json(conn: &Connection) -> Result<String> {
    let submissions = db::list_all_submissions(conn)?
        .into_iter()
        .map(|r| ExportedSubmission {
            problem_slug: r.problem_slug,
            problem_title: r.problem_title,
            difficulty: r.difficulty,
            language: r.language,
            source: r.source,
            verdict: r.verdict,
            runtime_ms: r.runtime_ms,
            hints_used: r.hints_used,
            points: r.points,
            created_at: r.created_at,
        })
        .collect::<Vec<_>>();

    let file = ExportFile {
        schema: SCHEMA_ID.to_string(),
        exported_at: now_iso(),
        app_version: env!("CARGO_PKG_VERSION").to_string(),
        stats: db::get_stats(conn)?,
        submissions,
    };
    Ok(serde_json::to_string_pretty(&file)?)
}

pub fn import_json(conn: &mut Connection, raw: &str) -> Result<ImportReport> {
    let parsed: ExportFile = serde_json::from_str(raw).context("parse history JSON")?;
    if !parsed.schema.starts_with("codeoff.history.") {
        return Err(anyhow!(
            "unsupported history schema: {}",
            parsed.schema
        ));
    }

    let tx = conn.transaction()?;
    let mut report = ImportReport {
        schema: parsed.schema.clone(),
        ..Default::default()
    };
    let mut missing = std::collections::BTreeSet::<String>::new();

    // Apply in chronological order so the "already solved" check for
    // first-solve invariant sees history consistently.
    let mut subs = parsed.submissions;
    subs.sort_by(|a, b| a.created_at.cmp(&b.created_at));

    for s in subs {
        let pid = match db::problem_id_for_slug(&tx, &s.problem_slug)? {
            Some(id) => id,
            None => {
                report.skipped_missing_problem += 1;
                missing.insert(s.problem_slug);
                continue;
            }
        };

        if db::submission_exists(
            &tx,
            pid,
            &s.created_at,
            &s.language,
            &s.verdict,
            &s.source,
        )? {
            report.skipped_duplicate += 1;
            continue;
        }

        // First-solve invariant: if the user already has points for this
        // problem locally, don't let a re-import double-count them.
        let already = db::already_solved(&tx, pid)?;
        let points_to_credit = if already { 0 } else { s.points.max(0) };

        db::insert_submission_raw(
            &tx,
            pid,
            &s.language,
            &s.source,
            &s.verdict,
            s.runtime_ms,
            s.hints_used.max(0),
            points_to_credit,
            &s.created_at,
        )?;
        report.imported += 1;
        report.imported_points += points_to_credit;
    }

    report.missing_slugs = missing.into_iter().collect();
    tx.commit()?;
    Ok(report)
}

fn now_iso() -> String {
    // SQLite-style UTC timestamp keeps formats consistent with stored
    // created_at values.
    let now = std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .unwrap_or_default();
    let secs = now.as_secs() as i64;
    format_iso_utc(secs)
}

fn format_iso_utc(secs: i64) -> String {
    // Minimal dependency-free UTC ISO-ish formatter: YYYY-MM-DDTHH:MM:SSZ.
    // This is plenty for a human-readable timestamp in the export header;
    // the stored `created_at` on each row preserves whatever SQLite wrote.
    const SECS_PER_DAY: i64 = 86_400;
    let days = secs.div_euclid(SECS_PER_DAY);
    let tod = secs.rem_euclid(SECS_PER_DAY);
    let hh = tod / 3600;
    let mm = (tod % 3600) / 60;
    let ss = tod % 60;
    let (y, mo, d) = civil_from_days(days);
    format!("{y:04}-{mo:02}-{d:02}T{hh:02}:{mm:02}:{ss:02}Z")
}

// Howard Hinnant's date algorithm (public domain) — converts a day count
// since the UNIX epoch into (year, month, day). Avoids pulling in chrono
// for a single timestamp.
fn civil_from_days(z: i64) -> (i64, u32, u32) {
    let z = z + 719_468;
    let era = z.div_euclid(146_097);
    let doe = z.rem_euclid(146_097) as u64;
    let yoe = (doe - doe / 1460 + doe / 36_524 - doe / 146_096) / 365;
    let y = yoe as i64 + era * 400;
    let doy = doe - (365 * yoe + yoe / 4 - yoe / 100);
    let mp = (5 * doy + 2) / 153;
    let d = (doy - (153 * mp + 2) / 5 + 1) as u32;
    let m = if mp < 10 { mp + 3 } else { mp - 9 } as u32;
    let y = if m <= 2 { y + 1 } else { y };
    (y, m, d)
}

#[cfg(test)]
mod tests {
    use super::*;

    fn test_conn() -> Connection {
        let conn = Connection::open_in_memory().unwrap();
        conn.execute_batch(
            r#"
            CREATE TABLE problems (
                id INTEGER PRIMARY KEY, slug TEXT UNIQUE NOT NULL,
                title TEXT NOT NULL, difficulty TEXT NOT NULL,
                topics_json TEXT NOT NULL DEFAULT '[]',
                description TEXT NOT NULL DEFAULT '',
                constraints TEXT NOT NULL DEFAULT '',
                examples TEXT NOT NULL DEFAULT '',
                starter_code TEXT NOT NULL DEFAULT '{}',
                time_limit_ms INTEGER NOT NULL DEFAULT 2000,
                memory_limit_mb INTEGER NOT NULL DEFAULT 256,
                source TEXT NOT NULL DEFAULT 'builtin',
                license TEXT NOT NULL DEFAULT 'original'
            );
            CREATE TABLE submissions (
                id INTEGER PRIMARY KEY,
                problem_id INTEGER NOT NULL REFERENCES problems(id),
                language TEXT NOT NULL, source TEXT NOT NULL,
                verdict TEXT NOT NULL, runtime_ms INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL,
                hints_used INTEGER NOT NULL DEFAULT 0,
                points INTEGER NOT NULL DEFAULT 0
            );
            INSERT INTO problems(id, slug, title, difficulty)
                VALUES (1, 'two-sum', 'Two Sum', 'Easy'),
                       (2, 'softmax', 'Softmax', 'Medium');
            "#,
        )
        .unwrap();
        conn
    }

    fn make_export(subs: Vec<ExportedSubmission>) -> String {
        serde_json::to_string(&ExportFile {
            schema: SCHEMA_ID.to_string(),
            exported_at: "2026-04-16T00:00:00Z".into(),
            app_version: "test".into(),
            stats: db::Stats {
                total_points: 0,
                solved_easy: 0,
                solved_medium: 0,
                solved_hard: 0,
                solved_total: 0,
                tier: "Bronze".into(),
                next_tier: None,
                next_tier_at: None,
                progress_pct: 0.0,
            },
            submissions: subs,
        })
        .unwrap()
    }

    #[test]
    fn import_dedup_is_idempotent() {
        let mut conn = test_conn();
        let raw = make_export(vec![ExportedSubmission {
            problem_slug: "two-sum".into(),
            problem_title: "Two Sum".into(),
            difficulty: "Easy".into(),
            language: "python".into(),
            source: "print(0)".into(),
            verdict: "Accepted".into(),
            runtime_ms: 5,
            hints_used: 0,
            points: 10,
            created_at: "2026-04-16T12:00:00".into(),
        }]);

        let r1 = import_json(&mut conn, &raw).unwrap();
        assert_eq!(r1.imported, 1);
        assert_eq!(r1.imported_points, 10);

        // Re-importing the same payload must not double-count.
        let r2 = import_json(&mut conn, &raw).unwrap();
        assert_eq!(r2.imported, 0);
        assert_eq!(r2.skipped_duplicate, 1);
        assert_eq!(r2.imported_points, 0);
    }

    #[test]
    fn import_skips_unknown_slugs() {
        let mut conn = test_conn();
        let raw = make_export(vec![ExportedSubmission {
            problem_slug: "ghost-problem".into(),
            problem_title: "Ghost".into(),
            difficulty: "Hard".into(),
            language: "python".into(),
            source: "".into(),
            verdict: "Accepted".into(),
            runtime_ms: 1,
            hints_used: 0,
            points: 100,
            created_at: "2026-04-16T12:00:00".into(),
        }]);
        let r = import_json(&mut conn, &raw).unwrap();
        assert_eq!(r.imported, 0);
        assert_eq!(r.skipped_missing_problem, 1);
        assert_eq!(r.missing_slugs, vec!["ghost-problem".to_string()]);
        assert_eq!(r.imported_points, 0);
    }

    #[test]
    fn first_solve_points_not_double_credited() {
        let mut conn = test_conn();
        // Pre-seed a local Accepted for two-sum (10 points already credited).
        db::insert_submission_raw(
            &conn,
            1,
            "python",
            "local",
            "Accepted",
            5,
            0,
            10,
            "2026-04-15T00:00:00",
        )
        .unwrap();

        // Incoming export from another machine also has an Accepted
        // with 10 points for the same problem at a different time.
        let raw = make_export(vec![ExportedSubmission {
            problem_slug: "two-sum".into(),
            problem_title: "Two Sum".into(),
            difficulty: "Easy".into(),
            language: "cpp".into(),
            source: "int main(){return 0;}".into(),
            verdict: "Accepted".into(),
            runtime_ms: 1,
            hints_used: 0,
            points: 10,
            created_at: "2026-04-16T12:00:00".into(),
        }]);

        let r = import_json(&mut conn, &raw).unwrap();
        assert_eq!(r.imported, 1);
        // Points must be forced to 0 because the user has already been
        // credited for this problem locally.
        assert_eq!(r.imported_points, 0);
    }

    #[test]
    fn rejects_wrong_schema() {
        let mut conn = test_conn();
        let raw = r#"{"schema":"somethingelse","exported_at":"","app_version":"",
                     "stats":{"total_points":0,"solved_easy":0,"solved_medium":0,
                     "solved_hard":0,"solved_total":0,"tier":"Bronze",
                     "next_tier":null,"next_tier_at":null,"progress_pct":0.0},
                     "submissions":[]}"#;
        let err = import_json(&mut conn, raw).unwrap_err();
        assert!(err.to_string().contains("unsupported"));
    }
}
