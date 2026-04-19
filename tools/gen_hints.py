#!/usr/bin/env python3
"""Generates progressive hint bundles for the 38 built-in problems.

For each problem we provide a list of hints ordered from least to most
specific. Typical progression:
    1. Conceptual nudge       (What should you be thinking about?)
    2. Algorithmic direction  (What approach applies here?)
    3. Implementation detail  (Which data structure, which edge case?)
    4. Near-solution pseudocode (Only reveal if truly stuck.)

The UI reveals them one-at-a-time so users can stop as soon as they're
unstuck. Imported problems (Codeforces et al.) do not ship with hints.

Output: src-tauri/src/builtin_hints.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

# Import the canonical problem list to ensure we cover every slug.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from gen_tests import PROBLEMS as TEST_PROBLEMS  # noqa: E402

HINTS: dict[str, list[str]] = {}

# ---------- Easy / foundational --------------------------------------------

HINTS["sum-two-numbers"] = [
    "This is a warm-up. You need to read exactly two integers from standard input and print their sum.",
    "Most languages have a built-in way to parse whitespace-separated integers (e.g. `scanf`, `Scanner.nextInt`, `input().split()`).",
    "Watch out for negative numbers and the fact that the sum could exceed 32-bit range — prefer 64-bit integers (`long long` / `long`).",
]

HINTS["reverse-string"] = [
    "Treat the input as a single line. You want to output the same characters in opposite order.",
    "You can either build the reversed string by walking from the last index to the first, or use your language's built-in reverse.",
    "In Python: `s[::-1]`. In C++: `std::reverse(s.begin(), s.end())`. In Java: `new StringBuilder(s).reverse()`. In C: swap `s[i]` with `s[len-1-i]`.",
]

HINTS["fizzbuzz"] = [
    "Loop from 1 to n and decide what to print for each integer based on divisibility by 3 and 5.",
    "Check divisibility by 15 *before* the individual 3 and 5 checks — otherwise you'll print \"Fizz\" for 15.",
    "Pseudocode:\n    for i in 1..=n:\n        if i % 15 == 0 -> FizzBuzz\n        else if i % 3 == 0 -> Fizz\n        else if i % 5 == 0 -> Buzz\n        else -> i",
]

HINTS["two-sum-indices"] = [
    "A double loop would work but is O(n^2). Can you do it in a single pass?",
    "As you scan the array, ask yourself: \"Have I already seen the number I need to pair with the current one?\"",
    "Use a hash map: key = number, value = its index. For each new x, look up `target - x`. If it exists, you have the pair.",
    "Return 1-based indices of the earlier element first, then the current one. The problem guarantees exactly one pair exists.",
]

HINTS["palindrome-check"] = [
    "A palindrome reads the same forwards and backwards.",
    "The simplest approach compares the string to its reverse.",
    "For an O(1)-extra-memory version, walk two pointers from the two ends toward the middle, comparing characters until they meet.",
]

HINTS["max-in-array"] = [
    "Track a running maximum as you read the numbers.",
    "Initialize it to the smallest possible value (or to the first element) before iterating.",
    "Be careful with negative values — initializing the running max to 0 will give the wrong answer for `-3 -1 -2`.",
]

HINTS["count-vowels"] = [
    "Scan the input character by character and count occurrences of 'a', 'e', 'i', 'o', 'u'.",
    "Only lowercase vowels count per the problem spec, so you don't need to uppercase.",
    "Watch the newline/whitespace handling: make sure you're iterating over the characters of the actual input line, not including the trailing newline.",
]

HINTS["gcd-two"] = [
    "This is a classic number theory problem with a beautiful recursive solution.",
    "Euclid's algorithm: gcd(a, b) = gcd(b, a mod b), with gcd(a, 0) = |a|.",
    "Most standard libraries already have a gcd function (`math.gcd` in Python, `std::gcd` in C++17, `BigInteger.gcd` or a manual loop in Java).",
    "If you implement it yourself, always take absolute values up front so the result is non-negative.",
]

HINTS["fibonacci-nth"] = [
    "A naive recursive fib is O(2^n) — far too slow for large n. You need iteration.",
    "Keep two rolling variables `a, b` representing F(i-1) and F(i), and update them once per step.",
    "The problem asks you to return F(n) mod 1_000_000_007. Take the mod *every iteration* so numbers never overflow.",
    "Pseudocode:\n    a, b = 0, 1\n    for _ in range(n):\n        a, b = b, (a + b) % MOD\n    print(a)",
]

HINTS["balanced-parens"] = [
    "Think about matching open brackets with their corresponding close brackets in order. Which data structure naturally handles \"most recent first\" matching?",
    "A stack. Push every opener; on a closer, pop and check the pair matches.",
    "Edge cases: a closer with an empty stack, a mismatched pair, and leftover openers at the end — all should return NO.",
    "Use a map `{ ')': '(', ']': '[', '}': '{' }` to look up the expected opener for each closer.",
]

HINTS["binary-search"] = [
    "You're asked for the *leftmost* occurrence of the target in a sorted array.",
    "Use a standard binary search, but instead of returning immediately on a match, keep searching the left half to find the first occurrence.",
    "Pseudocode:\n    lo, hi, ans = 0, n-1, -1\n    while lo <= hi:\n        mid = (lo+hi)/2\n        if arr[mid] == target: ans = mid; hi = mid - 1\n        elif arr[mid] < target: lo = mid + 1\n        else: hi = mid - 1\n    print(ans)",
]

HINTS["array-reverse"] = [
    "Read the array, then print its elements in reverse order, space-separated on one line.",
    "You can build the output in reverse (iterate from last to first) or reverse in place then print.",
    "Make sure there is no trailing space and the line ends with a newline.",
]

HINTS["prime-check"] = [
    "A prime is > 1 with no divisors other than 1 and itself.",
    "Don't test every integer up to n — you only need to go up to sqrt(n).",
    "Handle small cases first (n < 2 -> no, n in {2, 3} -> yes, even -> no) then test only odd divisors 3, 5, 7, ... up to sqrt(n).",
]

HINTS["count-distinct"] = [
    "You're asked how many unique values appear in the array.",
    "A hash set answers this in one pass: insert each element, then print the set's size.",
    "If the values are bounded (e.g. all between 0 and 10^6), a bitset or boolean array also works and can be faster in practice.",
]

HINTS["merge-sorted"] = [
    "Both inputs are already sorted — do not just concatenate and sort (that's O((n+m) log (n+m)) when we can do O(n+m)).",
    "Two pointers: `i` in the first array, `j` in the second. Repeatedly take whichever current element is smaller.",
    "When one pointer runs off the end, append the remaining elements from the other array unchanged.",
]

HINTS["longest-subarray-sum"] = [
    "This is the classic \"maximum subarray sum\" problem (Kadane's algorithm).",
    "Track `cur` = best sum ending exactly at the current index. The key relation: `cur = max(arr[i], cur + arr[i])`.",
    "Also track `best` = global maximum over all positions. Initialize both to `arr[0]` — do not initialize to 0 (all-negative inputs would break).",
    "Final answer is `best`. Runs in O(n) time, O(1) space.",
]

HINTS["climb-stairs"] = [
    "How many ways to reach step n, taking 1 or 2 at a time? The last step was either a 1-step (from n-1) or a 2-step (from n-2).",
    "So f(n) = f(n-1) + f(n-2). That's the Fibonacci recurrence.",
    "Iterate bottom-up with two rolling variables. Don't forget to take the result mod 1_000_000_007.",
]

HINTS["valid-anagram"] = [
    "Two strings are anagrams iff they contain the exact same multiset of characters.",
    "Simplest: sort both strings and compare. O(n log n).",
    "Better: count characters in each string (array of size 26 for lowercase ASCII, or a hash map) and check the counts match. O(n).",
]

HINTS["matrix-transpose"] = [
    "The transpose has rows and columns swapped: element (i, j) becomes (j, i).",
    "Read the full r×c grid first, then print c lines of r numbers each.",
    "The output dimensions are swapped: a 2×3 input produces 3×2 output.",
]

HINTS["bfs-grid-shortest"] = [
    "\"Shortest number of steps\" on an unweighted grid = BFS, not DFS.",
    "Start a BFS from (0,0). Each cell's distance is 1 + the distance of the cell that first reached it.",
    "Use a queue of (row, col) and a visited set/grid. Enqueue 4 neighbors if they're in bounds, not walls, and not yet visited.",
    "Edge cases: start or end is a wall -> print -1. Single-cell grid (1×1 with '.') -> print 1.",
]

HINTS["sort-and-median"] = [
    "Sort the array first — it makes the median trivially accessible.",
    "If n is odd, the median is the middle element (index n/2 after 0-based sorting).",
    "If n is even, the spec asks for the floor of (a + b) / 2 where a, b are the two middle elements. Be careful with negative sums and integer division (Python, Java and C differ on `-3 / 2`).",
]

HINTS["unique-char-first"] = [
    "Count how many times each character appears in the string (pass 1).",
    "Then walk the string left to right and return the first index whose character has count 1 (pass 2).",
    "If no character is unique, return -1. This runs in O(n) with a fixed-size count array (256 entries).",
]

HINTS["rotate-array"] = [
    "Rotating right by k shifts each element to index (i + k) mod n.",
    "k can be much larger than n — start by replacing k with k % n, otherwise you'll do useless work.",
    "Simplest correct approach: build a new array of size n and place arr[i] at position (i + k) % n, then print it.",
    "Elegant in-place trick (optional): reverse the whole array, then reverse the first k elements, then reverse the last n - k.",
]

HINTS["count-inversions"] = [
    "An inversion is a pair (i, j) with i < j and arr[i] > arr[j]. Naive O(n^2) will be too slow; aim for O(n log n).",
    "Modify merge sort: while merging two halves, whenever you take an element from the right half, every remaining element in the left half forms an inversion with it.",
    "Add `(left_remaining)` to the inversion count for each such merge step; recurse on both halves first and sum their counts.",
    "Use 64-bit integers for the count — the maximum is n*(n-1)/2 which can exceed 2^31 for large n.",
]

HINTS["valid-sudoku-row"] = [
    "Ignore zeros (they represent empty cells). For the remaining values, they must all be distinct.",
    "Scan the 9 values and keep a `seen` array of booleans for digits 1..9.",
    "If you ever see a digit whose `seen` flag is already true, print NO and stop. Otherwise print YES at the end.",
]

# ---------- ML / AI problems -----------------------------------------------

HINTS["softmax"] = [
    "Softmax turns real-valued scores into a probability distribution (non-negative, sums to 1).",
    "The naive formula `exp(x_i) / sum(exp(x_j))` overflows to infinity when x_i is ~1000. You must use a numerical trick.",
    "Subtract `m = max(x)` from every x_i before exponentiating. Since softmax is shift-invariant, the result is mathematically identical but the exponents now lie in (0, 1].",
    "Pseudocode:\n    m = max(x)\n    e_i = exp(x_i - m)\n    total = sum(e_i)\n    probs_i = e_i / total",
]

HINTS["relu-activation"] = [
    "ReLU is the simplest activation in deep learning.",
    "For each element, output `max(0, x)`. Nothing else — no loops over batches, no extra math.",
    "Don't forget that the output must stay on a single space-separated line, in the same order as the input.",
]

HINTS["cosine-similarity"] = [
    "Cosine similarity measures the angle between two vectors, independent of their magnitudes.",
    "Formula: `(a · b) / (||a|| * ||b||)`, where `||v||` is the Euclidean (L2) norm of v.",
    "Compute three running sums in a single pass: `dot = sum(a_i * b_i)`, `na = sum(a_i^2)`, `nb = sum(b_i^2)`. Then the result is `dot / sqrt(na * nb)`.",
    "If either vector has zero norm, the formula is undefined — the spec says to print 0 in that case.",
]

HINTS["mean-squared-error"] = [
    "MSE penalizes large errors more than small ones because each error is squared.",
    "Formula: `(1/n) * sum_i (y_hat_i - y_i)^2`.",
    "Compute the sum of squared differences in a single pass, then divide by n exactly once at the end to reduce floating-point error.",
]

HINTS["binary-cross-entropy"] = [
    "BCE is the loss for binary classifiers whose output is a probability p in (0, 1).",
    "Per-sample loss: `-(y * log(p) + (1 - y) * log(1 - p))`. Average over the n samples.",
    "Use natural log (`log` in C/C++, `math.log` in Python, `Math.log` in Java).",
    "The spec guarantees p is never exactly 0 or 1, so you don't need to clip. If you generalize later, clip p to [eps, 1-eps] to avoid `log(0) = -infinity`.",
]

HINTS["accuracy-score"] = [
    "Accuracy is the fraction of predictions that match the ground-truth label.",
    "Zip the two arrays and count equal pairs. Divide by n.",
    "The output is a float in [0, 1]. Make sure you do float division — `correct / n` in Python is fine, but in C/Java you need `(double) correct / n`.",
]

HINTS["matrix-vector-multiply"] = [
    "The result y has m entries: y_i = sum over j of A[i][j] * x[j].",
    "Read A row by row, then read x. For each row i of A, compute the dot product with x in a single inner loop.",
    "This is O(m*n) time — no tricks needed, just two nested loops.",
]

HINTS["matmul"] = [
    "Standard formula: C[i][j] = sum over t of A[i][t] * B[t][j]. Three nested loops.",
    "Order your loops `for i: for j: for t:` for a clear O(m*k*n) implementation.",
    "If you care about cache performance, the `for i: for t: for j:` order (ikj) has better locality because B[t] is read sequentially for fixed t. Not required to pass here though.",
]

HINTS["linear-regression-1d"] = [
    "Ordinary least squares has a closed-form solution for one feature — no gradient descent needed.",
    "Compute means `mean_x = avg(x)` and `mean_y = avg(y)`.",
    "Then `slope = sum((x_i - mean_x) * (y_i - mean_y)) / sum((x_i - mean_x)^2)` and `intercept = mean_y - slope * mean_x`.",
    "Print slope first, then intercept, separated by a space.",
]

HINTS["knn-classify"] = [
    "For each training point, compute the (squared) Euclidean distance to the query.",
    "You don't need `sqrt` since monotonic transforms preserve ordering — compare squared distances to save computation.",
    "Sort the training points by (distance, insertion_index) to break ties deterministically, then take the first k.",
    "Among those k labels, take the one with the largest count; on a tie, pick the smaller label. A small array of counts (since labels are in [0,9]) is easiest.",
]

HINTS["kmeans-one-iter"] = [
    "Lloyd's algorithm alternates two steps: (1) assign each point to its nearest centroid, (2) recompute each centroid as the mean of the points assigned to it.",
    "You're asked to do exactly one full iteration: assign first (using the *given* centroids), then update (using the assignments you just made).",
    "For each point, track which cluster index is closest. Break ties by choosing the smaller index (i.e. do `if new_dist < best_dist`, strictly less).",
    "If a cluster ends up with zero points assigned to it, keep its old centroid — don't divide by zero.",
]

HINTS["mlp-forward"] = [
    "This is forward-propagation through a tiny neural net: input -> linear -> ReLU -> linear -> softmax.",
    "Step 1: compute hidden[i] = ReLU(b1[i] + sum_j W1[i][j] * x[j]) for i in 0..h.",
    "Step 2: compute out[i] = b2[i] + sum_j W2[i][j] * hidden[j] for i in 0..c.",
    "Step 3: apply softmax to `out` (remember the max-subtraction trick for numerical stability). Print the c probabilities.",
]

HINTS["scaled-dot-product-attention"] = [
    "The attention formula from \"Attention Is All You Need\": softmax(Q K^T / sqrt(d)) V.",
    "Step 1: compute the score matrix S of shape n×n, where S[i][j] = (row i of Q) dot (row j of K), divided by sqrt(d).",
    "Step 2: apply softmax to each row of S independently (max-subtraction trick!) to produce the attention weights A.",
    "Step 3: the output is A @ V, an n×d matrix where row i is sum over j of A[i][j] * V[j].",
]


def main() -> int:
    missing = set(TEST_PROBLEMS.keys()) - set(HINTS.keys())
    if missing:
        print(f"Missing hints for: {sorted(missing)}", file=sys.stderr)
        return 1
    extras = set(HINTS.keys()) - set(TEST_PROBLEMS.keys())
    if extras:
        print(f"Hints for unknown slugs: {sorted(extras)}", file=sys.stderr)
        return 1

    for slug, hints in HINTS.items():
        if len(hints) < 2:
            print(f"{slug} has fewer than 2 hints", file=sys.stderr)
            return 1
        if any(not h.strip() for h in hints):
            print(f"{slug} has an empty hint", file=sys.stderr)
            return 1

    out = {slug: hints for slug, hints in HINTS.items()}
    dest = Path(__file__).resolve().parent.parent / "src-tauri" / "src" / "builtin_hints.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=2))
    total = sum(len(v) for v in out.values())
    print(f"Wrote {total} hints across {len(out)} problems -> {dest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
