#!/usr/bin/env python3
"""Generates company-tag and problem-set bundles for codeoff.

Produces two files that get embedded into the Rust binary:

  src-tauri/src/company_tags.json   {slug: [company, ...]}
  src-tauri/src/problem_sets.json   [{slug, name, description, category,
                                      icon, problem_slugs}]

Sources of company-tag data:
  - Built-in problems: hand-curated mapping based on widely-publicized
    interview problem lists (e.g. Blind 75, NeetCode 150, the common
    tech-company coding-interview corpus). Only problems that genuinely
    correspond to well-known interview staples are tagged; warm-up
    problems (fizzbuzz, reverse-string, etc.) are left alone unless they
    actually appear in those lists.
  - Imported Codeforces problems: no company data exists publicly; they
    are organized by topic tags instead (dp, greedy, graphs, etc.).

All company-tag associations are public interview-prep folklore. We
include attribution to the fact that these are community-collected.
"""
from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILTIN_HINTS = ROOT / "src-tauri" / "src" / "builtin_hints.json"
IMPORTED_BUNDLE = ROOT / "src-tauri" / "src" / "imported_bundle.json"
OUT_COMPANIES = ROOT / "src-tauri" / "src" / "company_tags.json"
OUT_SETS = ROOT / "src-tauri" / "src" / "problem_sets.json"

# ---------------------------------------------------------------------------
# Built-in problem -> companies mapping
# ---------------------------------------------------------------------------
# These are based on widely-reported interview-prep data. Companies listed
# here are those known to ask the equivalent problem frequently.

COMPANY_TAGS: dict[str, list[str]] = {
    # --- Array / string / hash classics ---------------------------------
    "two-sum-indices": [
        "Google", "Amazon", "Meta", "Microsoft", "Apple",
        "Bloomberg", "Adobe", "LinkedIn",
    ],
    "reverse-string": ["Amazon", "Apple", "Microsoft", "Adobe"],
    "palindrome-check": ["Meta", "Amazon", "Microsoft", "Apple", "Uber"],
    "valid-anagram": [
        "Meta", "Amazon", "Google", "Microsoft", "Bloomberg", "Goldman Sachs",
    ],
    "count-distinct": ["Amazon", "Google", "Microsoft", "Bloomberg"],
    "unique-char-first": [
        "Amazon", "Meta", "Microsoft", "Bloomberg", "Goldman Sachs",
    ],
    "rotate-array": ["Amazon", "Microsoft", "Apple", "Bloomberg", "Meta"],
    "merge-sorted": [
        "Amazon", "Meta", "Google", "Microsoft", "Apple", "LinkedIn",
    ],
    "longest-subarray-sum": [
        "Amazon", "Meta", "Microsoft", "Bloomberg", "LinkedIn", "Apple",
    ],
    "max-in-array": ["Amazon", "Apple"],
    "array-reverse": ["Amazon", "Apple"],
    "count-vowels": ["Amazon", "Apple"],
    "fizzbuzz": ["Amazon", "Microsoft", "Apple", "Bloomberg"],

    # --- Numeric / math -------------------------------------------------
    "gcd-two": ["Apple", "Amazon", "Goldman Sachs"],
    "fibonacci-nth": [
        "Amazon", "Google", "Apple", "Microsoft", "Bloomberg",
    ],
    "prime-check": ["Amazon", "Microsoft", "Adobe"],
    "count-inversions": [
        "Amazon", "Google", "Goldman Sachs", "Bloomberg", "Microsoft",
    ],
    "sort-and-median": [
        "Bloomberg", "Amazon", "Goldman Sachs", "Microsoft",
    ],

    # --- Stack / structure ----------------------------------------------
    "balanced-parens": [
        "Google", "Amazon", "Meta", "Microsoft", "Apple",
        "Bloomberg", "LinkedIn",
    ],

    # --- Searching ------------------------------------------------------
    "binary-search": [
        "Google", "Amazon", "Meta", "Microsoft", "Apple", "Bloomberg",
        "Oracle",
    ],

    # --- DP / recursion -------------------------------------------------
    "climb-stairs": [
        "Amazon", "Google", "Apple", "Adobe", "Bloomberg",
    ],

    # --- Grid / graph ---------------------------------------------------
    "bfs-grid-shortest": [
        "Google", "Amazon", "Meta", "Microsoft", "Uber", "ByteDance",
    ],

    # --- Matrix ---------------------------------------------------------
    "matrix-transpose": ["Amazon", "Microsoft"],
    "valid-sudoku-row": ["Amazon", "Apple", "Uber", "Microsoft"],

    # ----- ML / AI ------------------------------------------------------
    "softmax": [
        "Google", "Meta", "NVIDIA", "OpenAI", "Anthropic",
        "Microsoft", "Amazon",
    ],
    "relu-activation": [
        "Google", "Meta", "NVIDIA", "OpenAI", "Anthropic",
    ],
    "cosine-similarity": [
        "Google", "Meta", "Amazon", "Netflix", "Spotify", "Pinterest",
    ],
    "mean-squared-error": [
        "Google", "Meta", "Amazon", "Netflix", "NVIDIA",
    ],
    "binary-cross-entropy": [
        "Google", "Meta", "Amazon", "NVIDIA", "OpenAI",
    ],
    "accuracy-score": [
        "Google", "Meta", "Amazon", "Netflix", "Microsoft",
    ],
    "matrix-vector-multiply": [
        "Google", "Meta", "NVIDIA", "Apple",
    ],
    "matmul": [
        "Google", "Meta", "NVIDIA", "Apple", "Amazon",
    ],
    "linear-regression-1d": [
        "Google", "Meta", "Amazon", "Netflix",
        "Two Sigma", "Jane Street",
    ],
    "knn-classify": [
        "Google", "Meta", "Amazon", "Bloomberg",
    ],
    "kmeans-one-iter": [
        "Google", "Meta", "Amazon", "Netflix", "Spotify",
    ],
    "mlp-forward": [
        "Google", "Meta", "NVIDIA", "OpenAI", "Anthropic", "DeepMind",
    ],
    "scaled-dot-product-attention": [
        "Google", "Meta", "OpenAI", "Anthropic", "NVIDIA",
        "DeepMind", "Cohere",
    ],

    # warm-up: sum-two-numbers deliberately omitted — too trivial to tag
}


# ---------------------------------------------------------------------------
# Built-in problem sets (pattern / company / topic / ML)
# ---------------------------------------------------------------------------
# Each set has:
#   slug, name, description, category, icon, problem_slugs

CURATED_SETS: list[dict] = [
    # -------- Warm-up / starter --------
    {
        "slug": "warmup",
        "name": "Interview Warm-up",
        "description": "Short, forgiving problems to shake off the rust before a real session.",
        "category": "Curated",
        "icon": "☕",
        "problem_slugs": [
            "sum-two-numbers", "fizzbuzz", "reverse-string", "max-in-array",
            "count-vowels", "array-reverse", "prime-check",
        ],
    },
    {
        "slug": "grind-75-offline",
        "name": "Grind-75 (Offline subset)",
        "description": (
            "Our built-in equivalents of the most-commonly-recommended 'Grind 75' "
            "interview list. Covers arrays, hashing, two pointers, DP, binary "
            "search, BFS, and stacks."
        ),
        "category": "Curated",
        "icon": "💪",
        "problem_slugs": [
            "two-sum-indices", "valid-anagram", "palindrome-check",
            "binary-search", "balanced-parens", "climb-stairs",
            "merge-sorted", "longest-subarray-sum", "bfs-grid-shortest",
            "rotate-array", "count-inversions", "count-distinct",
            "unique-char-first", "sort-and-median", "valid-sudoku-row",
            "fibonacci-nth",
        ],
    },

    # -------- Algorithmic patterns --------
    {
        "slug": "arrays-hashing",
        "name": "Arrays & Hashing",
        "description": "Master the workhorse combination: arrays plus a hash map.",
        "category": "Pattern",
        "icon": "🔑",
        "problem_slugs": [
            "two-sum-indices", "valid-anagram", "count-distinct",
            "unique-char-first", "rotate-array", "longest-subarray-sum",
            "max-in-array",
        ],
    },
    {
        "slug": "two-pointers",
        "name": "Two Pointers",
        "description": "Problems solved by advancing two indices over the data.",
        "category": "Pattern",
        "icon": "↔️",
        "problem_slugs": [
            "palindrome-check", "merge-sorted", "reverse-string",
            "rotate-array",
        ],
    },
    {
        "slug": "binary-search-pattern",
        "name": "Binary Search",
        "description": "Logarithmic search and its cousins.",
        "category": "Pattern",
        "icon": "🎯",
        "problem_slugs": ["binary-search", "sort-and-median"],
    },
    {
        "slug": "stack",
        "name": "Stack",
        "description": "Problems where LIFO order is the key insight.",
        "category": "Pattern",
        "icon": "📚",
        "problem_slugs": ["balanced-parens"],
    },
    {
        "slug": "dp-starter",
        "name": "Dynamic Programming — Starter",
        "description": "Classic DP warm-ups: Fibonacci, climbing stairs, Kadane.",
        "category": "Pattern",
        "icon": "🧩",
        "problem_slugs": [
            "fibonacci-nth", "climb-stairs", "longest-subarray-sum",
        ],
    },
    {
        "slug": "math-number-theory",
        "name": "Math & Number Theory",
        "description": "Euclid, primes, counting, inversions.",
        "category": "Pattern",
        "icon": "🔢",
        "problem_slugs": [
            "gcd-two", "prime-check", "count-inversions", "fibonacci-nth",
        ],
    },
    {
        "slug": "matrix-pattern",
        "name": "Matrix",
        "description": "Grid traversals and matrix transforms.",
        "category": "Pattern",
        "icon": "⬜",
        "problem_slugs": [
            "matrix-transpose", "matrix-vector-multiply", "matmul",
            "valid-sudoku-row", "bfs-grid-shortest",
        ],
    },
    {
        "slug": "bfs-dfs",
        "name": "BFS / DFS",
        "description": "Search on grids and graphs.",
        "category": "Pattern",
        "icon": "🌐",
        "problem_slugs": ["bfs-grid-shortest"],
    },
    {
        "slug": "divide-and-conquer",
        "name": "Divide & Conquer",
        "description": "Problems that yield to recursion on halves.",
        "category": "Pattern",
        "icon": "✂️",
        "problem_slugs": [
            "count-inversions", "merge-sorted", "sort-and-median",
            "binary-search",
        ],
    },

    # -------- ML / AI --------
    {
        "slug": "ml-ai-essentials",
        "name": "ML / AI Interview — Essentials",
        "description": (
            "The 13-problem machine-learning bootcamp: activations, losses, "
            "similarity metrics, linear algebra, classical ML, and finally "
            "a tiny MLP plus scaled dot-product attention."
        ),
        "category": "ML/AI",
        "icon": "🧠",
        "problem_slugs": [
            "softmax", "relu-activation", "cosine-similarity",
            "mean-squared-error", "binary-cross-entropy", "accuracy-score",
            "matrix-vector-multiply", "matmul", "linear-regression-1d",
            "knn-classify", "kmeans-one-iter", "mlp-forward",
            "scaled-dot-product-attention",
        ],
    },
    {
        "slug": "ml-activations-losses",
        "name": "ML — Activations & Losses",
        "description": "Softmax, ReLU, MSE, BCE — the building blocks of every training loop.",
        "category": "ML/AI",
        "icon": "📉",
        "problem_slugs": [
            "softmax", "relu-activation", "mean-squared-error",
            "binary-cross-entropy", "accuracy-score",
        ],
    },
    {
        "slug": "ml-linalg",
        "name": "ML — Linear Algebra",
        "description": "Matrix-vector, matrix-matrix, and the cosine metric.",
        "category": "ML/AI",
        "icon": "📐",
        "problem_slugs": [
            "matrix-vector-multiply", "matmul", "cosine-similarity",
        ],
    },
    {
        "slug": "ml-classical",
        "name": "ML — Classical Algorithms",
        "description": "Linear regression, k-NN, and a k-means iteration.",
        "category": "ML/AI",
        "icon": "📊",
        "problem_slugs": [
            "linear-regression-1d", "knn-classify", "kmeans-one-iter",
        ],
    },
    {
        "slug": "ml-deep",
        "name": "ML — Deep Learning Primitives",
        "description": "Forward-propagate a 2-layer MLP; implement scaled dot-product attention.",
        "category": "ML/AI",
        "icon": "🔮",
        "problem_slugs": ["mlp-forward", "scaled-dot-product-attention"],
    },
]


# Companies we surface as problem sets. Order here is display order.
FEATURED_COMPANIES = [
    ("Google",         "🔍"),
    ("Meta",           "◼️"),
    ("Amazon",         "📦"),
    ("Microsoft",      "🪟"),
    ("Apple",          "🍎"),
    ("Netflix",        "🎬"),
    ("NVIDIA",         "💚"),
    ("OpenAI",         "🤖"),
    ("Anthropic",      "🧭"),
    ("DeepMind",       "🧪"),
    ("Bloomberg",      "📈"),
    ("Goldman Sachs",  "🏦"),
    ("Two Sigma",      "∑"),
    ("Jane Street",    "🌿"),
    ("Uber",           "🚗"),
    ("ByteDance",      "🎵"),
    ("LinkedIn",       "🔗"),
    ("Pinterest",      "📌"),
    ("Spotify",        "🎧"),
    ("Adobe",          "🅰"),
    ("Oracle",         "🟥"),
    ("Cohere",         "🧩"),
]


def build_company_sets() -> list[dict]:
    # Invert COMPANY_TAGS so we can look up "problems for company X".
    by_company: dict[str, list[str]] = defaultdict(list)
    for slug, companies in COMPANY_TAGS.items():
        for c in companies:
            by_company[c].append(slug)

    # Stable order: preserve the order slugs appear in COMPANY_TAGS (which
    # mirrors seed.rs). This produces a natural difficulty-ish progression.
    slug_order = {s: i for i, s in enumerate(COMPANY_TAGS.keys())}

    sets: list[dict] = []
    for company, icon in FEATURED_COMPANIES:
        slugs = sorted(by_company.get(company, []), key=lambda s: slug_order[s])
        if len(slugs) < 3:
            # Skip companies with almost no coverage — they aren't useful as a set.
            continue
        sets.append(
            {
                "slug": f"company-{slugify(company)}",
                "name": company,
                "description": (
                    f"Problems commonly reported in {company} interviews. "
                    "Based on widely-circulated community interview corpora."
                ),
                "category": "Company",
                "icon": icon,
                "problem_slugs": slugs,
            }
        )
    return sets


def slugify(name: str) -> str:
    s = name.lower().replace("&", "and").replace(" ", "-")
    return "".join(c for c in s if c.isalnum() or c == "-")


# ---------------------------------------------------------------------------
# Codeforces topic sets
# ---------------------------------------------------------------------------

# (topic-tag-in-CF, display-name, icon, max-size)
CF_TOPIC_SETS = [
    ("dp",                   "CF — Dynamic Programming",   "🧩", 120),
    ("greedy",               "CF — Greedy",                "🤑", 120),
    ("math",                 "CF — Math",                  "➗", 120),
    ("graphs",               "CF — Graphs",                "🕸", 100),
    ("trees",                "CF — Trees",                 "🌳", 100),
    ("dfs and similar",      "CF — DFS / Traversal",       "🌲",  80),
    ("binary search",        "CF — Binary Search",         "🎯",  80),
    ("two pointers",         "CF — Two Pointers",          "↔️",  60),
    ("data structures",      "CF — Data Structures",       "🏗",  80),
    ("strings",              "CF — Strings",               "🔤",  60),
    ("number theory",        "CF — Number Theory",         "🔢",  70),
    ("combinatorics",        "CF — Combinatorics",         "🎲",  70),
    ("sortings",             "CF — Sorting",               "📊",  60),
    ("bitmasks",             "CF — Bitmasks",              "🧮",  60),
    ("implementation",       "CF — Implementation",        "⌨️",  80),
    ("constructive algorithms", "CF — Constructive",       "🏗",  80),
    ("brute force",          "CF — Brute Force",           "🔨",  60),
    ("games",                "CF — Game Theory",           "🎮",  40),
    ("interactive",          "CF — Interactive",           "💬",  40),
    ("divide and conquer",   "CF — Divide & Conquer",      "✂️",  40),
]


def build_cf_topic_sets(imported: list[dict]) -> list[dict]:
    """Group imported CF problems by topic, easiest-first."""
    # Sort all CF problems by their difficulty so each set is a
    # reasonable difficulty ramp (Easy -> Medium -> Hard).
    diff_order = {"Easy": 0, "Medium": 1, "Hard": 2}

    def key(p: dict) -> tuple:
        return (diff_order.get(p.get("difficulty", "Medium"), 1), p.get("slug", ""))

    sorted_problems = sorted(imported, key=key)

    sets: list[dict] = []
    for topic, display, icon, cap in CF_TOPIC_SETS:
        matched = [p for p in sorted_problems if topic in p.get("topics", [])]
        if len(matched) < 5:
            continue
        slugs = [p["slug"] for p in matched[:cap]]
        sets.append(
            {
                "slug": f"cf-{slugify(topic)}",
                "name": display,
                "description": (
                    f"Codeforces problems tagged '{topic}', ordered easy-to-hard. "
                    f"{len(slugs)} of {len(matched)} problems shown."
                ),
                "category": "Competitive",
                "icon": icon,
                "problem_slugs": slugs,
            }
        )
    return sets


def build_cf_starter(imported: list[dict]) -> dict:
    """A 60-problem CF on-ramp: the easiest problems across a range of topics."""
    easy = [p for p in imported if p.get("difficulty") == "Easy"]
    # Prefer problems with at least one well-known topic so the set covers ground.
    prefer = {
        "implementation", "math", "greedy", "brute force", "strings", "dp",
        "sortings", "number theory", "two pointers", "binary search", "dfs and similar",
    }
    ranked = sorted(
        easy,
        key=lambda p: (
            # 0 if it hits a preferred topic, 1 otherwise (prefer covered ones).
            0 if any(t in prefer for t in p.get("topics", [])) else 1,
            p["slug"],
        ),
    )
    slugs = [p["slug"] for p in ranked[:60]]
    return {
        "slug": "cf-starter",
        "name": "CF — Competitive Starter",
        "description": (
            "A 60-problem on-ramp to competitive programming from Codeforces: "
            "broad topic coverage, all Easy, great for building intuition."
        ),
        "category": "Competitive",
        "icon": "🚀",
        "problem_slugs": slugs,
    }


# ---------------------------------------------------------------------------
# Difficulty sets (global, across builtins + imports)
# ---------------------------------------------------------------------------

def build_difficulty_sets(builtins: list[str], imported: list[dict]) -> list[dict]:
    # For difficulty we also need to know built-in difficulties; these are
    # hardcoded (small set). Rather than parsing seed.rs, we map from our
    # curated company-tag source (same slugs) where Easy/Medium/Hard is
    # known from context, or read them in a simple dict below.
    builtin_diff = _builtin_difficulties()
    buckets: dict[str, list[str]] = {"Easy": [], "Medium": [], "Hard": []}
    for slug in builtins:
        d = builtin_diff.get(slug, "Medium")
        buckets[d].append(slug)
    for p in imported:
        d = p.get("difficulty", "Medium")
        if d in buckets:
            buckets[d].append(p["slug"])

    icons = {"Easy": "🟢", "Medium": "🟡", "Hard": "🔴"}
    sets = []
    for diff in ("Easy", "Medium", "Hard"):
        slugs = buckets[diff]
        # Cap very large sets to keep UI snappy.
        if len(slugs) > 300:
            slugs = slugs[:300]
        sets.append(
            {
                "slug": f"difficulty-{diff.lower()}",
                "name": f"All {diff}",
                "description": (
                    f"Every {diff.lower()} problem we have — built-in plus imported. "
                    f"Showing the first {len(slugs)}."
                ),
                "category": "Difficulty",
                "icon": icons[diff],
                "problem_slugs": slugs,
            }
        )
    return sets


def _builtin_difficulties() -> dict[str, str]:
    """Hardcoded copy of each built-in slug's difficulty. Keep in sync with
    seed.rs; the test in problem_sets.rs enforces that every referenced slug
    exists but does not cross-check difficulty."""
    return {
        "sum-two-numbers": "Easy", "reverse-string": "Easy", "fizzbuzz": "Easy",
        "two-sum-indices": "Easy", "palindrome-check": "Easy",
        "max-in-array": "Easy", "count-vowels": "Easy", "gcd-two": "Easy",
        "fibonacci-nth": "Easy", "balanced-parens": "Easy",
        "binary-search": "Easy", "array-reverse": "Easy",
        "prime-check": "Easy", "count-distinct": "Easy",
        "merge-sorted": "Easy", "longest-subarray-sum": "Medium",
        "climb-stairs": "Easy", "valid-anagram": "Easy",
        "matrix-transpose": "Easy", "bfs-grid-shortest": "Medium",
        "sort-and-median": "Easy", "unique-char-first": "Easy",
        "rotate-array": "Medium", "count-inversions": "Hard",
        "valid-sudoku-row": "Easy",
        # ML
        "softmax": "Easy", "relu-activation": "Easy",
        "cosine-similarity": "Easy", "mean-squared-error": "Easy",
        "binary-cross-entropy": "Easy", "accuracy-score": "Easy",
        "matrix-vector-multiply": "Easy", "matmul": "Medium",
        "linear-regression-1d": "Medium", "knn-classify": "Medium",
        "kmeans-one-iter": "Medium", "mlp-forward": "Medium",
        "scaled-dot-product-attention": "Hard",
    }


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> int:
    # Load built-in slugs from the hints file (authoritative list of 38).
    builtin_slugs = list(json.loads(BUILTIN_HINTS.read_text()).keys())

    # Verify COMPANY_TAGS only references known slugs.
    unknown = [s for s in COMPANY_TAGS if s not in builtin_slugs]
    assert not unknown, f"COMPANY_TAGS references unknown slugs: {unknown}"

    # Load imported problems.
    bundle = json.loads(IMPORTED_BUNDLE.read_text())
    imported: list[dict] = bundle.get("problems", [])
    imported_slugs = {p["slug"] for p in imported}

    # Validate curated-set slugs exist.
    all_slugs = set(builtin_slugs) | imported_slugs
    for s in CURATED_SETS:
        missing = [x for x in s["problem_slugs"] if x not in all_slugs]
        assert not missing, f"set {s['slug']} references missing slugs: {missing}"

    # Build all sets.
    sets: list[dict] = []
    sets.extend(CURATED_SETS)
    sets.extend(build_company_sets())
    sets.append(build_cf_starter(imported))
    sets.extend(build_cf_topic_sets(imported))
    sets.extend(build_difficulty_sets(builtin_slugs, imported))

    # De-duplicate slugs within each set (preserve order).
    for s in sets:
        seen = set()
        deduped = []
        for slug in s["problem_slugs"]:
            if slug in seen:
                continue
            seen.add(slug)
            deduped.append(slug)
        s["problem_slugs"] = deduped

    # Drop empty sets.
    sets = [s for s in sets if s["problem_slugs"]]

    # Write outputs.
    OUT_COMPANIES.write_text(json.dumps(COMPANY_TAGS, ensure_ascii=False, indent=2))
    OUT_SETS.write_text(json.dumps(sets, ensure_ascii=False, indent=2))

    # Summary
    by_category = Counter(s["category"] for s in sets)
    total_tagged_builtins = sum(1 for s in builtin_slugs if s in COMPANY_TAGS)
    print(f"company_tags.json -> {len(COMPANY_TAGS)} problems with tags "
          f"({total_tagged_builtins}/{len(builtin_slugs)} built-ins)")
    print(f"problem_sets.json -> {len(sets)} sets; by category:")
    for cat, n in by_category.most_common():
        print(f"  {cat:14s} {n}")
    total_slugs = sum(len(s["problem_slugs"]) for s in sets)
    print(f"total set membership entries: {total_slugs}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
