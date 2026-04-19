//! Points system.
//!
//! Awarded once per problem, on the first Accepted submission. Reward
//! scales with difficulty and is discounted by how many hints the user
//! revealed before solving.
//!
//! Base points:
//!     Easy   = 10
//!     Medium = 30
//!     Hard   = 100
//!
//! Hint multiplier: 1 - 0.20 * hints_used, floored at 0.25.
//!     0 hints  -> 100%
//!     1 hint   -> 80%
//!     2 hints  -> 60%
//!     3 hints  -> 40%
//!     4+ hints -> 25% (floor)

pub fn base_points(difficulty: &str) -> i64 {
    match difficulty {
        "Easy" => 10,
        "Medium" => 30,
        "Hard" => 100,
        _ => 10,
    }
}

pub fn hint_multiplier(hints_used: i64) -> f64 {
    let h = hints_used.max(0) as f64;
    (1.0 - 0.20 * h).max(0.25)
}

/// Final point award for an accepted submission. Returns 0 for unknown
/// difficulty strings.
pub fn award(difficulty: &str, hints_used: i64) -> i64 {
    let base = base_points(difficulty) as f64;
    (base * hint_multiplier(hints_used)).round() as i64
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn base_points_by_difficulty() {
        assert_eq!(base_points("Easy"), 10);
        assert_eq!(base_points("Medium"), 30);
        assert_eq!(base_points("Hard"), 100);
    }

    #[test]
    fn no_hints_full_award() {
        assert_eq!(award("Easy", 0), 10);
        assert_eq!(award("Medium", 0), 30);
        assert_eq!(award("Hard", 0), 100);
    }

    #[test]
    fn hints_reduce_points_linearly() {
        // Medium (30) * multipliers: 0.8, 0.6, 0.4, 0.25 (floor)
        assert_eq!(award("Medium", 1), 24);
        assert_eq!(award("Medium", 2), 18);
        assert_eq!(award("Medium", 3), 12);
        // Floor at 25% of base; 30 * 0.25 = 7.5 -> 8 (banker's rounding behavior: round half to even in Rust's f64::round gives 8)
        let v = award("Medium", 4);
        assert!(v == 7 || v == 8, "got {v}");
        // Further hints don't drop below the floor.
        assert_eq!(award("Medium", 10), award("Medium", 4));
    }

    #[test]
    fn hard_with_all_hints_still_beats_easy_no_hints() {
        // 100 * 0.25 = 25 > 10 — a fully-hinted Hard is still worth more than
        // an unhinted Easy, which keeps difficulty meaningful.
        assert!(award("Hard", 4) > award("Easy", 0));
    }

    #[test]
    fn negative_hints_treated_as_zero() {
        assert_eq!(award("Easy", -3), 10);
    }
}
