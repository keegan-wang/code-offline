//! Company-tag lookup for built-in problems.
//!
//! The JSON bundle is generated offline by `tools/gen_problem_sets.py` and
//! embedded into the binary via `include_str!`. Imported problems do not
//! carry company tags (we cannot redistribute the LC-derived data that
//! drives those lists), so this table is keyed by built-in slugs.

use std::collections::HashMap;
use std::sync::OnceLock;

static TAGS: OnceLock<HashMap<String, Vec<String>>> = OnceLock::new();

fn table() -> &'static HashMap<String, Vec<String>> {
    TAGS.get_or_init(|| {
        const JSON: &str = include_str!("company_tags.json");
        serde_json::from_str(JSON).expect("company_tags.json is malformed")
    })
}

/// Return the companies that commonly ask the problem with the given slug,
/// or an empty vec if no tags are on file.
pub fn for_slug(slug: &str) -> Vec<String> {
    table().get(slug).cloned().unwrap_or_default()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn every_tag_entry_is_non_empty() {
        for (slug, tags) in table().iter() {
            assert!(
                !tags.is_empty(),
                "empty company tag list for slug {slug}"
            );
            for t in tags {
                assert!(!t.trim().is_empty(), "empty company tag on {slug}");
            }
        }
    }

    #[test]
    fn unknown_slug_returns_empty_vec() {
        assert!(for_slug("definitely-not-real").is_empty());
    }
}
