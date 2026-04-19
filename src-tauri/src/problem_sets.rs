//! Curated problem sets (company lists, patterns, ML/AI, competitive, etc.).
//!
//! Bundled as `problem_sets.json` and embedded at compile time. The set
//! definitions are static — they reference problem slugs which may or may
//! not be present in a given user's database (e.g. if they skipped the
//! imported bundle). Callers are responsible for filtering the returned
//! slugs against what's actually in their local DB.

use serde::{Deserialize, Serialize};
use std::sync::OnceLock;

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ProblemSet {
    pub slug: String,
    pub name: String,
    pub description: String,
    pub category: String,
    pub icon: String,
    pub problem_slugs: Vec<String>,
}

static SETS: OnceLock<Vec<ProblemSet>> = OnceLock::new();

fn table() -> &'static Vec<ProblemSet> {
    SETS.get_or_init(|| {
        const JSON: &str = include_str!("problem_sets.json");
        serde_json::from_str(JSON).expect("problem_sets.json is malformed")
    })
}

pub fn all() -> Vec<ProblemSet> {
    table().clone()
}

pub fn get(slug: &str) -> Option<ProblemSet> {
    table().iter().find(|s| s.slug == slug).cloned()
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::collections::HashSet;

    #[test]
    fn every_set_has_non_empty_slug_list() {
        for s in table() {
            assert!(
                !s.problem_slugs.is_empty(),
                "set {} has no problems",
                s.slug
            );
            assert!(!s.name.trim().is_empty(), "set {} has empty name", s.slug);
        }
    }

    #[test]
    fn set_slugs_are_unique() {
        let mut seen: HashSet<&str> = HashSet::new();
        for s in table() {
            assert!(
                seen.insert(s.slug.as_str()),
                "duplicate set slug: {}",
                s.slug
            );
        }
    }

    #[test]
    fn every_category_referenced_by_frontend_is_present() {
        let cats: HashSet<&str> = table().iter().map(|s| s.category.as_str()).collect();
        for expected in &[
            "Curated", "Pattern", "Company", "ML/AI", "Competitive", "Difficulty",
        ] {
            assert!(
                cats.contains(expected),
                "no sets exist for category '{expected}'"
            );
        }
    }
}
