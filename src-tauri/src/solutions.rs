//! Reference solutions for built-in problems.
//!
//! The JSON is generated offline by `tools/gen_solutions.py`, which also
//! verifies the Python versions against the test suite. Imported
//! problems (Codeforces, etc.) do not ship with solutions because we
//! cannot redistribute them; the UI handles the empty case gracefully.

use std::collections::HashMap;
use std::sync::OnceLock;

static SOLUTIONS: OnceLock<HashMap<String, HashMap<String, String>>> = OnceLock::new();

fn table() -> &'static HashMap<String, HashMap<String, String>> {
    SOLUTIONS.get_or_init(|| {
        const JSON: &str = include_str!("builtin_solutions.json");
        serde_json::from_str(JSON).expect("builtin_solutions.json is malformed")
    })
}

/// Return the reference solutions keyed by language for a problem slug,
/// or `None` if we don't have any on file.
pub fn for_slug(slug: &str) -> Option<HashMap<String, String>> {
    table().get(slug).map(|m| {
        m.iter()
            .filter(|(_, v)| !v.is_empty())
            .map(|(k, v)| (k.clone(), v.clone()))
            .collect()
    })
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn builtins_have_solutions_in_every_language() {
        for p in crate::seed::PROBLEMS {
            let sols =
                for_slug(p.slug).unwrap_or_else(|| panic!("no solutions for {}", p.slug));
            for lang in &["python", "c", "cpp", "java"] {
                assert!(
                    sols.contains_key(*lang),
                    "{} missing {lang} solution",
                    p.slug
                );
            }
        }
    }
}
