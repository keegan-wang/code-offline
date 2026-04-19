use anyhow::{Context, Result};
use rusqlite::{params, Connection};
use serde::Deserialize;
use std::path::Path;

#[derive(Debug, Deserialize)]
pub struct Bundle {
    #[allow(dead_code)]
    pub version: u32,
    #[allow(dead_code)]
    pub generated_at: Option<String>,
    pub problems: Vec<ImportedProblem>,
}

#[derive(Debug, Deserialize)]
pub struct ImportedProblem {
    pub slug: String,
    pub title: String,
    pub difficulty: String,
    pub topics: Vec<String>,
    pub description: String,
    #[serde(default)]
    pub constraints: String,
    #[serde(default)]
    pub examples: String,
    #[serde(default)]
    pub starter_code: std::collections::HashMap<String, String>,
    #[serde(default = "default_time")]
    pub time_limit_ms: i64,
    #[serde(default = "default_mem")]
    pub memory_limit_mb: i64,
    #[serde(default)]
    pub source: String,
    #[serde(default)]
    #[allow(dead_code)]
    pub source_url: String,
    #[serde(default)]
    pub license: String,
    pub test_cases: Vec<ImportedTestCase>,
}

fn default_time() -> i64 {
    2000
}
fn default_mem() -> i64 {
    256
}

#[derive(Debug, Deserialize)]
pub struct ImportedTestCase {
    pub input: String,
    pub expected_output: String,
    #[serde(default)]
    pub is_sample: bool,
    #[serde(default)]
    pub ordering: i64,
}

pub struct ImportStats {
    pub inserted: usize,
    pub skipped_duplicates: usize,
}

pub fn import_bundle(conn: &mut Connection, path: &Path) -> Result<ImportStats> {
    let data = std::fs::read_to_string(path).context("read bundle")?;
    import_bundle_str(conn, &data)
}

pub fn import_bundle_str(conn: &mut Connection, data: &str) -> Result<ImportStats> {
    let bundle: Bundle = serde_json::from_str(data).context("parse bundle")?;
    let tx = conn.transaction()?;
    let mut inserted = 0usize;
    let mut skipped = 0usize;
    for p in &bundle.problems {
        let exists: i64 = tx.query_row(
            "SELECT COUNT(*) FROM problems WHERE slug = ?1",
            [&p.slug],
            |r| r.get(0),
        )?;
        if exists > 0 {
            skipped += 1;
            continue;
        }
        let topics_json = serde_json::to_string(&p.topics)?;
        let starter_json = serde_json::to_string(&p.starter_code)?;
        tx.execute(
            "INSERT INTO problems(slug, title, difficulty, topics_json, description, constraints, examples, starter_code, time_limit_ms, memory_limit_mb, source, license)
             VALUES(?1, ?2, ?3, ?4, ?5, ?6, ?7, ?8, ?9, ?10, ?11, ?12)",
            params![
                p.slug,
                p.title,
                p.difficulty,
                topics_json,
                p.description,
                p.constraints,
                p.examples,
                starter_json,
                p.time_limit_ms,
                p.memory_limit_mb,
                p.source,
                p.license,
            ],
        )?;
        let problem_id = tx.last_insert_rowid();
        for (i, tc) in p.test_cases.iter().enumerate() {
            tx.execute(
                "INSERT INTO test_cases(problem_id, input, expected_output, is_sample, ordering) VALUES(?1, ?2, ?3, ?4, ?5)",
                params![
                    problem_id,
                    tc.input,
                    tc.expected_output,
                    if tc.is_sample { 1 } else { 0 },
                    if tc.ordering == 0 { i as i64 } else { tc.ordering },
                ],
            )?;
        }
        inserted += 1;
    }
    tx.commit()?;
    Ok(ImportStats {
        inserted,
        skipped_duplicates: skipped,
    })
}
