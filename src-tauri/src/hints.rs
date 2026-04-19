//! Progressive hints for built-in problems.
//!
//! The JSON bundle is generated offline by `tools/gen_hints.py` and embedded
//! into the binary via `include_str!`. Each problem has an ordered list of
//! hints from least to most specific; the UI reveals them one at a time.
//!
//! Imported problems (Codeforces, etc.) do not ship with hints because we
//! cannot redistribute editorial content — the UI surfaces a friendly
//! message in that case.

use std::collections::HashMap;
use std::sync::OnceLock;

static HINTS: OnceLock<HashMap<String, Vec<String>>> = OnceLock::new();

fn table() -> &'static HashMap<String, Vec<String>> {
    HINTS.get_or_init(|| {
        const JSON: &str = include_str!("builtin_hints.json");
        serde_json::from_str(JSON).expect("builtin_hints.json is malformed")
    })
}

/// Return the ordered hint list for a problem slug, or `None` if we have
/// nothing on file.
pub fn for_slug(slug: &str) -> Option<Vec<String>> {
    table().get(slug).map(|v| v.clone())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn every_builtin_has_at_least_two_hints() {
        for p in crate::seed::PROBLEMS {
            let hints =
                for_slug(p.slug).unwrap_or_else(|| panic!("no hints for {}", p.slug));
            assert!(
                hints.len() >= 2,
                "{} has only {} hint(s); need at least 2 for a meaningful progression",
                p.slug,
                hints.len(),
            );
            for (i, h) in hints.iter().enumerate() {
                assert!(
                    !h.trim().is_empty(),
                    "{} hint #{} is empty",
                    p.slug,
                    i + 1
                );
            }
        }
    }

    #[test]
    fn unknown_slug_returns_none() {
        assert!(for_slug("definitely-not-a-real-slug").is_none());
    }
}
