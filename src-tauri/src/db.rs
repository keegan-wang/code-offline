use anyhow::{Context, Result};
use rusqlite::{params, Connection, OptionalExtension};
use serde::{Deserialize, Serialize};
use std::path::PathBuf;
use std::sync::Mutex;

pub struct DbState {
    pub conn: Mutex<Connection>,
}

#[derive(Debug, Serialize, Deserialize, Clone)]
pub struct Problem {
    pub id: i64,
    pub slug: String,
    pub title: String,
    pub difficulty: String,
    pub topics: Vec<String>,
    pub description: String,
    pub constraints: String,
    pub examples: String,
    pub starter_code: serde_json::Value,
    pub time_limit_ms: i64,
    pub memory_limit_mb: i64,
}

#[derive(Debug, Serialize, Deserialize, Clone)]
pub struct ProblemSummary {
    pub id: i64,
    pub slug: String,
    pub title: String,
    pub difficulty: String,
    pub topics: Vec<String>,
    pub company_tags: Vec<String>,
    pub solved: bool,
    pub attempted: bool,
}

#[derive(Debug, Serialize, Deserialize, Clone)]
pub struct TestCase {
    pub id: i64,
    pub problem_id: i64,
    pub input: String,
    pub expected_output: String,
    pub is_sample: bool,
    pub ordering: i64,
}

#[derive(Debug, Serialize, Deserialize, Clone)]
pub struct Submission {
    pub id: i64,
    pub problem_id: i64,
    pub language: String,
    pub source: String,
    pub verdict: String,
    pub runtime_ms: i64,
    pub created_at: String,
    pub hints_used: i64,
    pub points: i64,
}

pub fn open(app_data_dir: PathBuf) -> Result<Connection> {
    std::fs::create_dir_all(&app_data_dir).context("create app data dir")?;
    let db_path = app_data_dir.join("codeoff.db");
    let conn = Connection::open(&db_path).context("open sqlite")?;
    conn.execute_batch(
        r#"
        PRAGMA journal_mode = WAL;
        PRAGMA foreign_keys = ON;
        "#,
    )?;
    init_schema(&conn)?;
    migrate(&conn)?;
    Ok(conn)
}

fn migrate(conn: &Connection) -> Result<()> {
    // Idempotently add the scoring columns to `submissions` so upgrading
    // installs don't lose their submission history.
    let existing: Vec<String> = conn
        .prepare("PRAGMA table_info(submissions)")?
        .query_map([], |row| row.get::<_, String>(1))?
        .collect::<std::result::Result<Vec<_>, _>>()?;

    if !existing.iter().any(|c| c == "hints_used") {
        conn.execute(
            "ALTER TABLE submissions ADD COLUMN hints_used INTEGER NOT NULL DEFAULT 0",
            [],
        )?;
    }
    if !existing.iter().any(|c| c == "points") {
        conn.execute(
            "ALTER TABLE submissions ADD COLUMN points INTEGER NOT NULL DEFAULT 0",
            [],
        )?;
    }
    Ok(())
}

fn init_schema(conn: &Connection) -> Result<()> {
    conn.execute_batch(
        r#"
        CREATE TABLE IF NOT EXISTS problems (
            id              INTEGER PRIMARY KEY,
            slug            TEXT UNIQUE NOT NULL,
            title           TEXT NOT NULL,
            difficulty      TEXT NOT NULL,
            topics_json     TEXT NOT NULL DEFAULT '[]',
            description     TEXT NOT NULL,
            constraints     TEXT NOT NULL DEFAULT '',
            examples        TEXT NOT NULL DEFAULT '',
            starter_code    TEXT NOT NULL DEFAULT '{}',
            time_limit_ms   INTEGER NOT NULL DEFAULT 2000,
            memory_limit_mb INTEGER NOT NULL DEFAULT 256,
            source          TEXT NOT NULL DEFAULT 'builtin',
            license         TEXT NOT NULL DEFAULT 'original'
        );

        CREATE TABLE IF NOT EXISTS test_cases (
            id              INTEGER PRIMARY KEY,
            problem_id      INTEGER NOT NULL REFERENCES problems(id) ON DELETE CASCADE,
            input           TEXT NOT NULL,
            expected_output TEXT NOT NULL,
            is_sample       INTEGER NOT NULL DEFAULT 0,
            ordering        INTEGER NOT NULL DEFAULT 0
        );
        CREATE INDEX IF NOT EXISTS idx_tc_problem ON test_cases(problem_id);

        CREATE TABLE IF NOT EXISTS submissions (
            id          INTEGER PRIMARY KEY,
            problem_id  INTEGER NOT NULL REFERENCES problems(id) ON DELETE CASCADE,
            language    TEXT NOT NULL,
            source      TEXT NOT NULL,
            verdict     TEXT NOT NULL,
            runtime_ms  INTEGER NOT NULL DEFAULT 0,
            created_at  TEXT NOT NULL DEFAULT (datetime('now'))
        );
        CREATE INDEX IF NOT EXISTS idx_sub_problem ON submissions(problem_id);

        CREATE TABLE IF NOT EXISTS drafts (
            problem_id  INTEGER NOT NULL REFERENCES problems(id) ON DELETE CASCADE,
            language    TEXT NOT NULL,
            source      TEXT NOT NULL,
            updated_at  TEXT NOT NULL DEFAULT (datetime('now')),
            PRIMARY KEY (problem_id, language)
        );
        "#,
    )?;
    Ok(())
}

pub fn list_problems(conn: &Connection) -> Result<Vec<ProblemSummary>> {
    let mut stmt = conn.prepare(
        r#"
        SELECT p.id, p.slug, p.title, p.difficulty, p.topics_json,
            EXISTS(SELECT 1 FROM submissions s WHERE s.problem_id = p.id AND s.verdict = 'Accepted') AS solved,
            EXISTS(SELECT 1 FROM submissions s WHERE s.problem_id = p.id) AS attempted
        FROM problems p
        ORDER BY p.id
        "#,
    )?;
    let rows = stmt
        .query_map([], |row| {
            let slug: String = row.get(1)?;
            let topics_json: String = row.get(4)?;
            let topics: Vec<String> = serde_json::from_str(&topics_json).unwrap_or_default();
            let company_tags = crate::company_tags::for_slug(&slug);
            Ok(ProblemSummary {
                id: row.get(0)?,
                slug,
                title: row.get(2)?,
                difficulty: row.get(3)?,
                topics,
                company_tags,
                solved: row.get::<_, i64>(5)? != 0,
                attempted: row.get::<_, i64>(6)? != 0,
            })
        })?
        .collect::<std::result::Result<Vec<_>, _>>()?;
    Ok(rows)
}

pub fn get_problem(conn: &Connection, slug: &str) -> Result<Option<Problem>> {
    let mut stmt = conn.prepare(
        "SELECT id, slug, title, difficulty, topics_json, description, constraints, examples, starter_code, time_limit_ms, memory_limit_mb FROM problems WHERE slug = ?1",
    )?;
    let mut rows = stmt.query(params![slug])?;
    if let Some(row) = rows.next()? {
        let topics_json: String = row.get(4)?;
        let topics: Vec<String> = serde_json::from_str(&topics_json).unwrap_or_default();
        let starter_code_str: String = row.get(8)?;
        let starter_code: serde_json::Value =
            serde_json::from_str(&starter_code_str).unwrap_or(serde_json::json!({}));
        Ok(Some(Problem {
            id: row.get(0)?,
            slug: row.get(1)?,
            title: row.get(2)?,
            difficulty: row.get(3)?,
            topics,
            description: row.get(5)?,
            constraints: row.get(6)?,
            examples: row.get(7)?,
            starter_code,
            time_limit_ms: row.get(9)?,
            memory_limit_mb: row.get(10)?,
        }))
    } else {
        Ok(None)
    }
}

pub fn get_test_cases(conn: &Connection, problem_id: i64, only_samples: bool) -> Result<Vec<TestCase>> {
    let sql = if only_samples {
        "SELECT id, problem_id, input, expected_output, is_sample, ordering FROM test_cases WHERE problem_id = ?1 AND is_sample = 1 ORDER BY ordering"
    } else {
        "SELECT id, problem_id, input, expected_output, is_sample, ordering FROM test_cases WHERE problem_id = ?1 ORDER BY ordering"
    };
    let mut stmt = conn.prepare(sql)?;
    let rows = stmt
        .query_map(params![problem_id], |row| {
            Ok(TestCase {
                id: row.get(0)?,
                problem_id: row.get(1)?,
                input: row.get(2)?,
                expected_output: row.get(3)?,
                is_sample: row.get::<_, i64>(4)? != 0,
                ordering: row.get(5)?,
            })
        })?
        .collect::<std::result::Result<Vec<_>, _>>()?;
    Ok(rows)
}

pub fn save_draft(conn: &Connection, problem_id: i64, language: &str, source: &str) -> Result<()> {
    conn.execute(
        "INSERT INTO drafts(problem_id, language, source) VALUES(?1, ?2, ?3)
         ON CONFLICT(problem_id, language) DO UPDATE SET source = excluded.source, updated_at = datetime('now')",
        params![problem_id, language, source],
    )?;
    Ok(())
}

pub fn load_draft(conn: &Connection, problem_id: i64, language: &str) -> Result<Option<String>> {
    let mut stmt = conn
        .prepare("SELECT source FROM drafts WHERE problem_id = ?1 AND language = ?2")?;
    let mut rows = stmt.query(params![problem_id, language])?;
    if let Some(row) = rows.next()? {
        Ok(Some(row.get(0)?))
    } else {
        Ok(None)
    }
}

pub fn record_submission(
    conn: &Connection,
    problem_id: i64,
    language: &str,
    source: &str,
    verdict: &str,
    runtime_ms: i64,
    hints_used: i64,
    points: i64,
) -> Result<i64> {
    conn.execute(
        "INSERT INTO submissions(problem_id, language, source, verdict, runtime_ms, hints_used, points) \
         VALUES(?1, ?2, ?3, ?4, ?5, ?6, ?7)",
        params![problem_id, language, source, verdict, runtime_ms, hints_used, points],
    )?;
    Ok(conn.last_insert_rowid())
}

/// Has this user already earned points on this problem? (i.e. is there at
/// least one prior Accepted submission?)
pub fn already_solved(conn: &Connection, problem_id: i64) -> Result<bool> {
    let n: i64 = conn.query_row(
        "SELECT COUNT(*) FROM submissions WHERE problem_id = ?1 AND verdict = 'Accepted'",
        params![problem_id],
        |row| row.get(0),
    )?;
    Ok(n > 0)
}

/// Insert a submission while preserving an externally-provided timestamp.
/// Used by the history importer. Returns the new row id.
pub fn insert_submission_raw(
    conn: &Connection,
    problem_id: i64,
    language: &str,
    source: &str,
    verdict: &str,
    runtime_ms: i64,
    hints_used: i64,
    points: i64,
    created_at: &str,
) -> Result<i64> {
    conn.execute(
        "INSERT INTO submissions(problem_id, language, source, verdict, runtime_ms, hints_used, points, created_at) \
         VALUES(?1, ?2, ?3, ?4, ?5, ?6, ?7, ?8)",
        params![problem_id, language, source, verdict, runtime_ms, hints_used, points, created_at],
    )?;
    Ok(conn.last_insert_rowid())
}

/// Has an identical submission row already been imported? We treat the
/// combination of (problem, created_at, language, verdict, source) as the
/// natural key for dedup during import.
pub fn submission_exists(
    conn: &Connection,
    problem_id: i64,
    created_at: &str,
    language: &str,
    verdict: &str,
    source: &str,
) -> Result<bool> {
    let n: i64 = conn.query_row(
        "SELECT COUNT(*) FROM submissions \
         WHERE problem_id = ?1 AND created_at = ?2 AND language = ?3 AND verdict = ?4 AND source = ?5",
        params![problem_id, created_at, language, verdict, source],
        |row| row.get(0),
    )?;
    Ok(n > 0)
}

/// Submission enriched with the problem's stable slug/title/difficulty.
/// This is what the history view and the export format use.
#[derive(Debug, Serialize, Deserialize, Clone)]
pub struct SubmissionRecord {
    pub id: i64,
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

pub fn list_all_submissions(conn: &Connection) -> Result<Vec<SubmissionRecord>> {
    let mut stmt = conn.prepare(
        "SELECT s.id, p.slug, p.title, p.difficulty, s.language, s.source, s.verdict, \
                s.runtime_ms, s.hints_used, s.points, s.created_at \
         FROM submissions s JOIN problems p ON p.id = s.problem_id \
         ORDER BY s.id DESC",
    )?;
    let rows = stmt
        .query_map([], |row| {
            Ok(SubmissionRecord {
                id: row.get(0)?,
                problem_slug: row.get(1)?,
                problem_title: row.get(2)?,
                difficulty: row.get(3)?,
                language: row.get(4)?,
                source: row.get(5)?,
                verdict: row.get(6)?,
                runtime_ms: row.get(7)?,
                hints_used: row.get(8)?,
                points: row.get(9)?,
                created_at: row.get(10)?,
            })
        })?
        .collect::<std::result::Result<Vec<_>, _>>()?;
    Ok(rows)
}

/// Look up a problem's row id from its slug.
pub fn problem_id_for_slug(conn: &Connection, slug: &str) -> Result<Option<i64>> {
    let r = conn
        .query_row(
            "SELECT id FROM problems WHERE slug = ?1",
            params![slug],
            |row| row.get::<_, i64>(0),
        )
        .optional()?;
    Ok(r)
}

pub fn list_submissions(conn: &Connection, problem_id: i64) -> Result<Vec<Submission>> {
    let mut stmt = conn.prepare(
        "SELECT id, problem_id, language, source, verdict, runtime_ms, created_at, hints_used, points \
         FROM submissions WHERE problem_id = ?1 ORDER BY id DESC LIMIT 50",
    )?;
    let rows = stmt
        .query_map(params![problem_id], |row| {
            Ok(Submission {
                id: row.get(0)?,
                problem_id: row.get(1)?,
                language: row.get(2)?,
                source: row.get(3)?,
                verdict: row.get(4)?,
                runtime_ms: row.get(5)?,
                created_at: row.get(6)?,
                hints_used: row.get(7)?,
                points: row.get(8)?,
            })
        })?
        .collect::<std::result::Result<Vec<_>, _>>()?;
    Ok(rows)
}

/// Aggregate per-user stats derived entirely from the submissions table.
#[derive(Debug, Serialize, Deserialize, Clone)]
pub struct Stats {
    pub total_points: i64,
    pub solved_easy: i64,
    pub solved_medium: i64,
    pub solved_hard: i64,
    pub solved_total: i64,
    pub tier: String,
    pub next_tier: Option<String>,
    pub next_tier_at: Option<i64>,
    pub progress_pct: f64,
}

pub fn get_stats(conn: &Connection) -> Result<Stats> {
    // Sum of points (one row per first-Accepted since points are only set on that row).
    let total_points: i64 = conn
        .query_row(
            "SELECT COALESCE(SUM(points), 0) FROM submissions",
            [],
            |row| row.get(0),
        )
        .unwrap_or(0);

    // Solved counts by difficulty: one problem counted once regardless of
    // how many Accepted submissions it has.
    let mut stmt = conn.prepare(
        "SELECT p.difficulty, COUNT(DISTINCT s.problem_id) \
         FROM submissions s JOIN problems p ON p.id = s.problem_id \
         WHERE s.verdict = 'Accepted' \
         GROUP BY p.difficulty",
    )?;
    let mut easy = 0i64;
    let mut medium = 0i64;
    let mut hard = 0i64;
    for row in stmt.query_map([], |row| {
        Ok((row.get::<_, String>(0)?, row.get::<_, i64>(1)?))
    })? {
        let (diff, n) = row?;
        match diff.as_str() {
            "Easy" => easy = n,
            "Medium" => medium = n,
            "Hard" => hard = n,
            _ => {}
        }
    }
    let solved_total = easy + medium + hard;

    let (tier, next_tier, next_tier_at) = tier_for(total_points);
    let progress_pct = match next_tier_at {
        Some(threshold) => {
            let base = tier_lower_bound(&tier);
            let span = (threshold - base).max(1);
            ((total_points - base) as f64 / span as f64 * 100.0).clamp(0.0, 100.0)
        }
        None => 100.0,
    };

    Ok(Stats {
        total_points,
        solved_easy: easy,
        solved_medium: medium,
        solved_hard: hard,
        solved_total,
        tier,
        next_tier,
        next_tier_at,
        progress_pct,
    })
}

const TIERS: &[(i64, &str)] = &[
    (0, "Bronze"),
    (100, "Silver"),
    (500, "Gold"),
    (1500, "Platinum"),
    (4000, "Diamond"),
];

fn tier_for(pts: i64) -> (String, Option<String>, Option<i64>) {
    let mut current = TIERS[0];
    let mut next: Option<&(i64, &str)> = None;
    for t in TIERS {
        if pts >= t.0 {
            current = *t;
        } else {
            next = Some(t);
            break;
        }
    }
    (
        current.1.to_string(),
        next.map(|t| t.1.to_string()),
        next.map(|t| t.0),
    )
}

fn tier_lower_bound(name: &str) -> i64 {
    TIERS
        .iter()
        .find(|(_, n)| *n == name)
        .map(|(v, _)| *v)
        .unwrap_or(0)
}
