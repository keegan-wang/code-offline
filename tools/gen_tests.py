#!/usr/bin/env python3
"""Generates deterministic test-case bundles for the 25 built-in problems.

For each problem we define:
  - solve(stdin_str) -> stdout_str    : the reference solution
  - cases()          -> list[str]     : list of stdin strings to run against
  - samples          : how many leading cases are "samples" (visible to user)

We then compute expected outputs by running solve(input) and write the
entire thing to src-tauri/src/builtin_tests.json, which seed.rs embeds.

Run:
    python3 tools/gen_tests.py
"""
from __future__ import annotations

import json
import math
import random
import sys
from collections import Counter
from io import StringIO
from pathlib import Path

MOD = 1_000_000_007

# ---------- solvers ----------

def solve_sum_two_numbers(s: str) -> str:
    a, b = map(int, s.split())
    return f"{a + b}\n"

def solve_reverse_string(s: str) -> str:
    line = s.splitlines()[0] if s else ""
    return line[::-1] + "\n"

def solve_fizzbuzz(s: str) -> str:
    n = int(s.strip())
    out = []
    for i in range(1, n + 1):
        if i % 15 == 0:
            out.append("FizzBuzz")
        elif i % 3 == 0:
            out.append("Fizz")
        elif i % 5 == 0:
            out.append("Buzz")
        else:
            out.append(str(i))
    return "\n".join(out) + "\n"

def solve_two_sum_indices(s: str) -> str:
    lines = s.splitlines()
    n, target = map(int, lines[0].split())
    arr = list(map(int, lines[1].split()))
    seen: dict[int, int] = {}
    for i, x in enumerate(arr):
        if target - x in seen:
            return f"{seen[target - x] + 1} {i + 1}\n"
        if x not in seen:
            seen[x] = i
    raise ValueError("two-sum: no pair found; generator bug")

def solve_palindrome_check(s: str) -> str:
    line = s.splitlines()[0] if s else ""
    return ("YES" if line == line[::-1] else "NO") + "\n"

def solve_max_in_array(s: str) -> str:
    lines = s.splitlines()
    _n = int(lines[0])
    arr = list(map(int, lines[1].split()))
    return f"{max(arr)}\n"

def solve_count_vowels(s: str) -> str:
    line = s.splitlines()[0] if s else ""
    return f"{sum(1 for c in line if c in 'aeiou')}\n"

def solve_gcd_two(s: str) -> str:
    a, b = map(int, s.split())
    return f"{math.gcd(a, b)}\n"

def solve_fibonacci_nth(s: str) -> str:
    n = int(s.strip())
    a, b = 0, 1
    for _ in range(n):
        a, b = b, (a + b) % MOD
    return f"{a}\n"

def solve_balanced_parens(s: str) -> str:
    line = s.splitlines()[0] if s else ""
    pairs = {")": "(", "]": "[", "}": "{"}
    stack = []
    for c in line:
        if c in "([{":
            stack.append(c)
        elif c in ")]}":
            if not stack or stack.pop() != pairs[c]:
                return "NO\n"
    return ("YES" if not stack else "NO") + "\n"

def solve_binary_search(s: str) -> str:
    lines = s.splitlines()
    _n, target = map(int, lines[0].split())
    arr = list(map(int, lines[1].split()))
    lo, hi = 0, len(arr) - 1
    ans = -1
    while lo <= hi:
        mid = (lo + hi) // 2
        if arr[mid] == target:
            ans = mid
            hi = mid - 1
        elif arr[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return f"{ans}\n"

def solve_array_reverse(s: str) -> str:
    lines = s.splitlines()
    _n = int(lines[0])
    arr = list(map(int, lines[1].split()))
    return " ".join(map(str, arr[::-1])) + "\n"

def solve_prime_check(s: str) -> str:
    n = int(s.strip())
    if n < 2:
        return "NO\n"
    if n < 4:
        return "YES\n"
    if n % 2 == 0:
        return "NO\n"
    i = 3
    while i * i <= n:
        if n % i == 0:
            return "NO\n"
        i += 2
    return "YES\n"

def solve_count_distinct(s: str) -> str:
    lines = s.splitlines()
    _n = int(lines[0])
    arr = lines[1].split()
    return f"{len(set(arr))}\n"

def solve_merge_sorted(s: str) -> str:
    lines = s.splitlines()
    n, m = map(int, lines[0].split())
    a = list(map(int, lines[1].split())) if n else []
    b = list(map(int, lines[2].split())) if m else []
    i = j = 0
    out = []
    while i < n and j < m:
        if a[i] <= b[j]:
            out.append(a[i]); i += 1
        else:
            out.append(b[j]); j += 1
    out.extend(a[i:]); out.extend(b[j:])
    return " ".join(map(str, out)) + "\n"

def solve_longest_subarray_sum(s: str) -> str:
    lines = s.splitlines()
    _n = int(lines[0])
    arr = list(map(int, lines[1].split()))
    best = cur = arr[0]
    for x in arr[1:]:
        cur = max(x, cur + x)
        best = max(best, cur)
    return f"{best}\n"

def solve_climb_stairs(s: str) -> str:
    n = int(s.strip())
    a, b = 1, 1
    for _ in range(n):
        a, b = b, (a + b) % MOD
    return f"{a}\n"

def solve_valid_anagram(s: str) -> str:
    lines = s.splitlines()
    a = lines[0] if len(lines) > 0 else ""
    b = lines[1] if len(lines) > 1 else ""
    return ("YES" if Counter(a) == Counter(b) else "NO") + "\n"

def solve_matrix_transpose(s: str) -> str:
    lines = s.splitlines()
    r, c = map(int, lines[0].split())
    grid = [list(map(int, lines[1 + i].split())) for i in range(r)]
    out_lines = []
    for j in range(c):
        out_lines.append(" ".join(str(grid[i][j]) for i in range(r)))
    return "\n".join(out_lines) + "\n"

def solve_bfs_grid_shortest(s: str) -> str:
    from collections import deque
    lines = s.splitlines()
    r, c = map(int, lines[0].split())
    grid = [lines[1 + i] for i in range(r)]
    if grid[0][0] == "#" or grid[r - 1][c - 1] == "#":
        return "-1\n"
    q = deque([(0, 0, 1)])
    seen = {(0, 0)}
    while q:
        i, j, d = q.popleft()
        if (i, j) == (r - 1, c - 1):
            return f"{d}\n"
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ni, nj = i + di, j + dj
            if 0 <= ni < r and 0 <= nj < c and grid[ni][nj] == "." and (ni, nj) not in seen:
                seen.add((ni, nj))
                q.append((ni, nj, d + 1))
    return "-1\n"

def solve_sort_and_median(s: str) -> str:
    lines = s.splitlines()
    n = int(lines[0])
    arr = sorted(map(int, lines[1].split()))
    if n % 2 == 1:
        return f"{arr[n // 2]}\n"
    a, b = arr[n // 2 - 1], arr[n // 2]
    total = a + b
    return f"{total // 2 if total >= 0 or total % 2 == 0 else -((-total) // 2)}\n"

def solve_unique_char_first(s: str) -> str:
    line = s.splitlines()[0] if s else ""
    counts = Counter(line)
    for i, c in enumerate(line):
        if counts[c] == 1:
            return f"{i}\n"
    return "-1\n"

def solve_rotate_array(s: str) -> str:
    lines = s.splitlines()
    n, k = map(int, lines[0].split())
    arr = list(map(int, lines[1].split()))
    k %= n
    rot = arr[-k:] + arr[:-k] if k else arr[:]
    return " ".join(map(str, rot)) + "\n"

def solve_count_inversions(s: str) -> str:
    lines = s.splitlines()
    _n = int(lines[0])
    arr = list(map(int, lines[1].split()))
    def merge_count(a):
        if len(a) <= 1:
            return a, 0
        mid = len(a) // 2
        left, il = merge_count(a[:mid])
        right, ir = merge_count(a[mid:])
        merged, split = [], 0
        i = j = 0
        while i < len(left) and j < len(right):
            if left[i] <= right[j]:
                merged.append(left[i]); i += 1
            else:
                merged.append(right[j]); j += 1
                split += len(left) - i
        merged.extend(left[i:]); merged.extend(right[j:])
        return merged, il + ir + split
    _, inv = merge_count(arr)
    return f"{inv}\n"

def solve_valid_sudoku_row(s: str) -> str:
    xs = list(map(int, s.split()))
    nz = [x for x in xs if x != 0]
    return ("YES" if len(nz) == len(set(nz)) else "NO") + "\n"


# ---------- case generators ----------
# Each returns (list_of_stdin_strings, num_samples_at_start)

def cases_sum_two_numbers():
    return (
        [
            "3 5\n",
            "-10 4\n",
            "0 0\n",
            "1 1\n",
            "-1 -1\n",
            "0 1\n",
            "1 0\n",
            "0 -1\n",
            "1000000000 1000000000\n",
            "-1000000000 -1000000000\n",
            "1000000000 -1000000000\n",
            "-1000000000 1000000000\n",
            "999999999 1\n",
            "500000000 500000000\n",
            "123456 654321\n",
            "7 -7\n",
            "-999999999 -1\n",
            "42 0\n",
            "0 42\n",
            "1 -1000000000\n",
            "-500 500\n",
            "999999998 999999999\n",
        ],
        2,
    )

def cases_reverse_string():
    return (
        [
            "hello\n",
            "a\n",
            "racecar\n",
            "abcdefg\n",
            "ab\n",
            "ba\n",
            "x\n",
            "!@#$%\n",
            "12345\n",
            "abcabc\n",
            "Hello World\n",
            "   spaces   \n",
            "aA\n",
            "The quick brown fox\n",
            "zyxwvutsrqponmlkjihgfedcba\n",
            "a b\n",
            "madam\n",
            "Aa\n",
            "noon\n",
            "first second third\n",
            "0\n",
            "- -\n",
        ],
        2,
    )

def cases_fizzbuzz():
    return (
        [f"{n}\n" for n in [5, 15, 1, 2, 3, 4, 6, 9, 10, 14, 16, 25, 30, 45, 50, 60, 75, 90, 99, 100, 12, 20]],
        2,
    )

def cases_two_sum_indices():
    rng = random.Random(17)
    arr = []
    arr.append(("4 9\n2 7 11 15\n"))
    arr.append(("3 6\n3 2 4\n"))
    arr.append(("2 6\n3 3\n"))
    arr.append(("5 0\n-1 -2 -3 1 2\n"))
    arr.append(("2 -5\n-2 -3\n"))
    arr.append(("6 100\n50 50 1 2 3 4\n"))
    arr.append(("4 -1\n-4 3 2 -5\n"))
    arr.append(("5 10\n1 9 2 8 3\n"))
    arr.append(("3 0\n-7 7 1\n"))
    arr.append(("2 2000000000\n1000000000 1000000000\n"))
    arr.append(("2 -2000000000\n-1000000000 -1000000000\n"))
    arr.append(("5 7\n1 2 3 4 5\n"))
    arr.append(("5 9\n1 2 3 4 5\n"))
    arr.append(("5 3\n1 2 3 4 5\n"))
    arr.append(("10 19\n10 9 8 7 6 5 4 3 2 1\n"))
    arr.append(("4 0\n5 -5 3 -3\n"))
    arr.append(("6 11\n1 2 3 4 5 6\n"))
    arr.append(("3 5\n1 2 4\n"))
    arr.append(("2 0\n0 0\n"))
    arr.append(("4 8\n1 3 5 7\n"))
    arr.append(("7 15\n10 1 2 3 4 5 6\n"))
    arr.append(("5 -4\n-2 -2 -1 -3 -5\n"))
    return arr, 2

def cases_palindrome_check():
    return (
        [f"{w}\n" for w in [
            "racecar", "hello", "a", "abba", "Aba", "aa", "ab", "madam", "noon",
            "abcba", "abca", "level", "deified", "abc", "aab", "aba", "ba",
            "xyzzyx", "world", "rotator", "abcde", "tacocat",
        ]],
        2,
    )

def cases_max_in_array():
    return (
        [
            "5\n3 1 4 1 5\n",
            "1\n-7\n",
            "3\n-1 -2 -3\n",
            "4\n1000000000 -1000000000 0 999999999\n",
            "1\n0\n",
            "1\n1000000000\n",
            "1\n-1000000000\n",
            "2\n1 2\n",
            "2\n2 1\n",
            "5\n5 5 5 5 5\n",
            "6\n-1 -2 -3 -4 -5 -6\n",
            "6\n-6 -5 -4 -3 -2 -1\n",
            "5\n0 0 0 0 1\n",
            "5\n1 0 0 0 0\n",
            "7\n7 3 9 2 8 4 6\n",
            "3\n1000000000 1000000000 1000000000\n",
            "4\n-1 1 -1 1\n",
            "10\n10 9 8 7 6 5 4 3 2 1\n",
            "10\n1 2 3 4 5 6 7 8 9 10\n",
            "3\n-999999999 999999999 0\n",
            "2\n-1 -2\n",
            "8\n4 4 4 5 4 4 4 4\n",
        ],
        2,
    )

def cases_count_vowels():
    return (
        [f"{w}\n" for w in [
            "programming", "xyz", "aeiou", "AEIOU", "", "a", "b", "hello",
            "world", "queue", "rhythm", "sequoia", "banana", "encyclopedia",
            "bcdfg", "aaaaa", "ooo", "abcdefghijklmnop", "zzz", "io", "ui", "you",
        ]],
        2,
    )

def cases_gcd_two():
    return (
        [f"{a} {b}\n" for a, b in [
            (12, 18), (0, 7), (0, 0), (1000000000000000000, 2), (17, 13),
            (1, 1), (2, 4), (4, 2), (100, 25), (25, 100),
            (7, 0), (0, 1), (1, 0), (9, 6), (6, 9),
            (1000000000000000000, 1000000000000000000), (999999999999999999, 3),
            (1024, 512), (360, 48), (21, 14), (14, 21), (1000000007, 1000000009),
        ]],
        2,
    )

def cases_fibonacci_nth():
    return (
        [f"{n}\n" for n in [10, 0, 1, 2, 3, 4, 5, 6, 7, 30, 45, 50, 99, 100, 1000, 10000, 100000, 500000, 1000000, 33, 88, 200]],
        2,
    )

def cases_balanced_parens():
    return (
        [f"{w}\n" for w in [
            "([]{})", "([)]", "", "{{{}}}", "(((", ")))", "()", "()()", "(())",
            "[(])", "[({})]", "{", "}", "()[]{}", "(]", "[)", "((()))",
            "{[}]", "{[()]}", "][", "(){}[]", "(",
        ]],
        2,
    )

def cases_binary_search():
    return (
        [
            "5 3\n1 2 3 4 5\n",
            "5 10\n1 2 3 4 5\n",
            "1 7\n7\n",
            "1 5\n7\n",
            "6 2\n1 2 2 2 3 4\n",
            "5 1\n1 2 3 4 5\n",
            "5 5\n1 2 3 4 5\n",
            "5 0\n1 2 3 4 5\n",
            "5 6\n1 2 3 4 5\n",
            "10 7\n1 2 3 4 5 6 7 8 9 10\n",
            "10 1\n1 2 3 4 5 6 7 8 9 10\n",
            "10 10\n1 2 3 4 5 6 7 8 9 10\n",
            "10 11\n1 2 3 4 5 6 7 8 9 10\n",
            "8 3\n1 1 2 2 3 3 4 4\n",
            "8 4\n1 1 2 2 3 3 4 4\n",
            "8 5\n1 1 2 2 3 3 4 4\n",
            "2 1\n1 2\n",
            "2 2\n1 2\n",
            "3 -1\n-5 -1 10\n",
            "3 -5\n-5 -1 10\n",
            "3 10\n-5 -1 10\n",
            "4 -100\n-50 -25 0 50\n",
        ],
        2,
    )

def cases_array_reverse():
    return (
        [
            "5\n1 2 3 4 5\n",
            "1\n42\n",
            "3\n-1 0 1\n",
            "2\n1 2\n",
            "2\n2 1\n",
            "4\n1 1 1 1\n",
            "6\n1 2 3 4 5 6\n",
            "10\n1 2 3 4 5 6 7 8 9 10\n",
            "5\n-1 -2 -3 -4 -5\n",
            "5\n5 5 5 5 5\n",
            "1\n0\n",
            "1\n-1000000000\n",
            "1\n1000000000\n",
            "3\n100 -100 50\n",
            "4\n0 1 0 1\n",
            "7\n7 6 5 4 3 2 1\n",
            "2\n-5 5\n",
            "3\n3 2 1\n",
            "8\n8 7 6 5 4 3 2 1\n",
            "3\n-1 -1 -1\n",
            "5\n0 0 0 0 0\n",
            "2\n0 0\n",
        ],
        2,
    )

def cases_prime_check():
    return (
        [f"{n}\n" for n in [
            13, 1, 2, 9, 999999999989, 3, 4, 5, 6, 7, 8, 10, 11, 12, 15, 17,
            25, 49, 97, 100, 1000000007, 1000000008,
        ]],
        2,
    )

def cases_count_distinct():
    return (
        [
            "6\n1 2 2 3 3 3\n",
            "1\n5\n",
            "5\n7 7 7 7 7\n",
            "4\n1 2 3 4\n",
            "2\n1 1\n",
            "2\n1 2\n",
            "10\n1 2 3 4 5 6 7 8 9 10\n",
            "10\n1 1 1 1 1 1 1 1 1 1\n",
            "5\n-1 -1 0 1 1\n",
            "6\n1000000000 -1000000000 1000000000 -1000000000 0 0\n",
            "3\n0 0 0\n",
            "3\n0 1 -1\n",
            "4\n2 2 2 3\n",
            "5\n10 20 10 20 10\n",
            "8\n1 2 1 2 3 3 4 4\n",
            "1\n-1000000000\n",
            "4\n-1 1 -2 2\n",
            "5\n5 4 3 2 1\n",
            "6\n1 2 3 1 2 3\n",
            "7\n1 1 2 2 3 3 4\n",
            "9\n9 8 7 6 5 4 3 2 1\n",
            "2\n0 1\n",
        ],
        2,
    )

def cases_merge_sorted():
    return (
        [
            "3 3\n1 3 5\n2 4 6\n",
            "0 3\n\n1 2 3\n",
            "3 0\n1 2 3\n\n",
            "2 2\n1 1\n1 1\n",
            "0 0\n\n\n",
            "1 1\n1\n2\n",
            "1 1\n2\n1\n",
            "1 1\n1\n1\n",
            "2 3\n1 4\n2 3 5\n",
            "5 5\n1 2 3 4 5\n6 7 8 9 10\n",
            "5 5\n6 7 8 9 10\n1 2 3 4 5\n",
            "3 3\n-3 -2 -1\n1 2 3\n",
            "3 3\n-1 0 1\n-1 0 1\n",
            "4 1\n1 2 3 4\n0\n",
            "1 4\n5\n1 2 3 4\n",
            "2 4\n100 200\n1 2 3 4\n",
            "3 3\n1000000000 1000000000 1000000000\n-1000000000 -1000000000 -1000000000\n",
            "5 0\n-5 -4 -3 -2 -1\n\n",
            "0 5\n\n-5 -4 -3 -2 -1\n",
            "4 4\n1 3 5 7\n2 4 6 8\n",
            "6 6\n0 0 0 0 0 0\n0 0 0 0 0 0\n",
            "2 3\n1 5\n2 3 4\n",
        ],
        2,
    )

def cases_longest_subarray_sum():
    return (
        [
            "8\n-2 1 -3 4 -1 2 1 -5\n",
            "1\n-7\n",
            "5\n-1 -2 -3 -4 -5\n",
            "3\n5 5 5\n",
            "1\n0\n",
            "1\n1\n",
            "1\n-1\n",
            "2\n-1 -2\n",
            "2\n1 -1\n",
            "2\n-1 1\n",
            "5\n1 2 3 4 5\n",
            "5\n-1 -2 -3 -4 -5\n",
            "5\n5 -4 3 -2 1\n",
            "4\n-2 -3 4 -1\n",
            "9\n-2 1 -3 4 -1 2 1 -5 4\n",
            "6\n0 0 0 0 0 1\n",
            "6\n1 0 0 0 0 0\n",
            "3\n1000000000 -1 1000000000\n",
            "5\n-1000000000 -1000000000 -1000000000 -1000000000 -1000000000\n",
            "6\n-1 1 -1 1 -1 1\n",
            "7\n10 -3 -4 7 6 -20 4\n",
            "3\n-100 0 -100\n",
        ],
        2,
    )

def cases_climb_stairs():
    return (
        [f"{n}\n" for n in [5, 1, 2, 45, 3, 4, 6, 7, 8, 10, 20, 30, 50, 100, 500, 1000, 10000, 100000, 500000, 1000000, 77, 123]],
        2,
    )

def cases_valid_anagram():
    return (
        [f"{a}\n{b}\n" for a, b in [
            ("listen", "silent"), ("hello", "world"), ("a", "a"), ("aab", "abb"),
            ("", ""), ("abc", "abc"), ("abc", "bca"), ("abc", "cba"),
            ("abcd", "abc"), ("abc", "abcd"), ("aabb", "bbaa"), ("aabb", "abab"),
            ("xy", "yx"), ("x", "y"), ("aaa", "aaa"), ("aaa", "aab"),
            ("abcdef", "fedcba"), ("abcdef", "fedcbb"), ("anagram", "nagaram"),
            ("rat", "car"), ("ab", "a"), ("a", "ab"),
        ]],
        2,
    )

def cases_matrix_transpose():
    return (
        [
            "2 3\n1 2 3\n4 5 6\n",
            "1 1\n7\n",
            "3 1\n1\n2\n3\n",
            "1 3\n1 2 3\n",
            "2 2\n1 2\n3 4\n",
            "3 3\n1 2 3\n4 5 6\n7 8 9\n",
            "2 4\n1 2 3 4\n5 6 7 8\n",
            "4 2\n1 2\n3 4\n5 6\n7 8\n",
            "1 1\n-5\n",
            "1 1\n0\n",
            "1 5\n10 20 30 40 50\n",
            "5 1\n10\n20\n30\n40\n50\n",
            "2 2\n0 0\n0 0\n",
            "3 3\n-1 -2 -3\n-4 -5 -6\n-7 -8 -9\n",
            "2 3\n1 1 1\n1 1 1\n",
            "3 2\n1 0\n0 1\n1 1\n",
            "4 4\n1 2 3 4\n5 6 7 8\n9 10 11 12\n13 14 15 16\n",
            "1 2\n100 200\n",
            "2 1\n100\n200\n",
            "3 4\n1 2 3 4\n5 6 7 8\n9 10 11 12\n",
            "4 3\n1 2 3\n4 5 6\n7 8 9\n10 11 12\n",
            "2 2\n-1 -2\n-3 -4\n",
        ],
        2,
    )

def cases_bfs_grid_shortest():
    return (
        [
            "3 3\n...\n.#.\n...\n",
            "1 1\n.\n",
            "2 2\n.#\n#.\n",
            "3 4\n....\n###.\n....\n",
            "1 1\n#\n",
            "1 5\n.....\n",
            "5 1\n.\n.\n.\n.\n.\n",
            "2 2\n..\n..\n",
            "3 3\n.#.\n.#.\n...\n",
            "4 4\n....\n.##.\n.##.\n....\n",
            "3 3\n#..\n...\n...\n",
            "3 3\n...\n...\n..#\n",
            "5 5\n.....\n.###.\n.#.#.\n.###.\n.....\n",
            "1 3\n.#.\n",
            "3 1\n.\n#\n.\n",
            "2 3\n...\n...\n",
            "4 5\n.....\n.###.\n.....\n.....\n",
            "3 5\n.....\n.###.\n.....\n",
            "3 3\n...\n...\n...\n",
            "2 2\n.#\n..\n",
            "2 2\n..\n#.\n",
            "4 4\n.###\n.###\n.###\n....\n",
        ],
        2,
    )

def cases_sort_and_median():
    return (
        [
            "5\n3 1 4 1 5\n",
            "4\n1 2 3 4\n",
            "1\n42\n",
            "6\n10 20 30 40 50 60\n",
            "2\n1 2\n",
            "2\n1 1\n",
            "3\n1 2 3\n",
            "3\n3 2 1\n",
            "5\n5 4 3 2 1\n",
            "6\n1 1 1 1 1 1\n",
            "7\n7 6 5 4 3 2 1\n",
            "8\n1 2 3 4 5 6 7 8\n",
            "1\n-1000000000\n",
            "1\n1000000000\n",
            "2\n-1 1\n",
            "4\n-2 -1 1 2\n",
            "5\n-5 -3 0 3 5\n",
            "6\n-3 -2 -1 1 2 3\n",
            "9\n9 8 7 6 5 4 3 2 1\n",
            "10\n10 9 8 7 6 5 4 3 2 1\n",
            "4\n1 1 2 2\n",
            "3\n100 100 100\n",
        ],
        2,
    )

def cases_unique_char_first():
    return (
        [f"{w}\n" for w in [
            "leetcode", "aabb", "loveleetcode", "z", "a", "aa", "abba",
            "aabbcc", "abcabc", "abcabd", "aabbccd", "xxyz", "xyyz", "xyzz",
            "abcdefg", "aabbcdeff", "aaa", "ab", "ba", "xyzxy", "mississippi", "swiss",
        ]],
        2,
    )

def cases_rotate_array():
    return (
        [
            "5 2\n1 2 3 4 5\n",
            "3 0\n1 2 3\n",
            "3 4\n1 2 3\n",
            "1 1000000000\n7\n",
            "5 0\n1 2 3 4 5\n",
            "5 5\n1 2 3 4 5\n",
            "5 10\n1 2 3 4 5\n",
            "5 1\n1 2 3 4 5\n",
            "5 4\n1 2 3 4 5\n",
            "2 1\n1 2\n",
            "2 2\n1 2\n",
            "4 2\n1 2 3 4\n",
            "4 3\n1 2 3 4\n",
            "6 3\n1 2 3 4 5 6\n",
            "7 3\n1 2 3 4 5 6 7\n",
            "1 0\n5\n",
            "1 5\n5\n",
            "3 1\n-1 -2 -3\n",
            "10 7\n1 2 3 4 5 6 7 8 9 10\n",
            "8 8\n1 2 3 4 5 6 7 8\n",
            "8 100\n1 2 3 4 5 6 7 8\n",
            "6 999999999\n10 20 30 40 50 60\n",
        ],
        2,
    )

def cases_count_inversions():
    return (
        [
            "5\n5 4 3 2 1\n",
            "5\n1 2 3 4 5\n",
            "4\n2 4 1 3\n",
            "1\n7\n",
            "2\n1 2\n",
            "2\n2 1\n",
            "3\n1 2 3\n",
            "3\n3 2 1\n",
            "3\n2 1 3\n",
            "3\n1 3 2\n",
            "6\n1 1 1 1 1 1\n",
            "5\n5 1 4 2 3\n",
            "10\n10 9 8 7 6 5 4 3 2 1\n",
            "10\n1 2 3 4 5 6 7 8 9 10\n",
            "8\n3 1 4 1 5 9 2 6\n",
            "4\n1 1 1 2\n",
            "4\n2 1 1 1\n",
            "5\n1 1 2 2 3\n",
            "6\n6 5 4 3 2 1\n",
            "7\n1 3 5 7 2 4 6\n",
            "5\n-3 -1 -2 0 -5\n",
            "5\n0 0 0 0 0\n",
        ],
        2,
    )

def cases_valid_sudoku_row():
    return (
        [
            "5 3 0 0 7 0 0 0 0\n",
            "1 2 3 4 5 6 7 8 9\n",
            "1 1 0 0 0 0 0 0 0\n",
            "0 0 0 0 0 0 0 0 0\n",
            "9 8 7 6 5 4 3 2 1\n",
            "0 0 0 0 0 0 0 0 1\n",
            "1 0 0 0 0 0 0 0 0\n",
            "1 2 0 4 0 6 0 8 0\n",
            "1 2 3 4 5 6 7 8 8\n",
            "1 1 1 1 1 1 1 1 1\n",
            "0 0 0 5 0 0 0 5 0\n",
            "9 0 0 0 0 0 0 0 9\n",
            "0 3 0 0 3 0 0 3 0\n",
            "0 0 0 0 0 0 0 0 9\n",
            "5 0 0 0 0 0 0 0 5\n",
            "2 1 4 3 6 5 8 7 9\n",
            "1 9 0 0 0 0 0 9 1\n",
            "1 2 3 0 0 0 1 2 3\n",
            "0 0 0 0 0 0 1 1 0\n",
            "0 1 2 3 4 5 6 7 8\n",
            "8 7 6 5 4 3 2 1 9\n",
            "0 2 0 4 0 6 0 8 2\n",
        ],
        2,
    )


# ============================================================================
# ML / AI solvers
# ============================================================================

def _fmt_row(xs) -> str:
    """Single-line space-separated floats using Python's shortest round-trip repr."""
    return " ".join(repr(float(x)) for x in xs)


def solve_softmax(s: str) -> str:
    lines = s.splitlines()
    n = int(lines[0])
    x = list(map(float, lines[1].split()))
    assert len(x) == n
    m = max(x)
    exps = [math.exp(v - m) for v in x]
    total = sum(exps)
    return _fmt_row(e / total for e in exps) + "\n"


def solve_relu_activation(s: str) -> str:
    lines = s.splitlines()
    _n = int(lines[0])
    x = list(map(float, lines[1].split()))
    return _fmt_row(max(0.0, v) for v in x) + "\n"


def solve_cosine_similarity(s: str) -> str:
    lines = s.splitlines()
    _n = int(lines[0])
    a = list(map(float, lines[1].split()))
    b = list(map(float, lines[2].split()))
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(x * x for x in b))
    if na == 0 or nb == 0:
        return "0\n"
    return repr(dot / (na * nb)) + "\n"


def solve_mean_squared_error(s: str) -> str:
    lines = s.splitlines()
    n = int(lines[0])
    yh = list(map(float, lines[1].split()))
    y = list(map(float, lines[2].split()))
    mse = sum((a - b) ** 2 for a, b in zip(yh, y)) / n
    return repr(mse) + "\n"


def solve_binary_cross_entropy(s: str) -> str:
    lines = s.splitlines()
    n = int(lines[0])
    p = list(map(float, lines[1].split()))
    y = list(map(int, lines[2].split()))
    total = 0.0
    for pi, yi in zip(p, y):
        total += -(yi * math.log(pi) + (1 - yi) * math.log(1 - pi))
    return repr(total / n) + "\n"


def solve_accuracy_score(s: str) -> str:
    lines = s.splitlines()
    n = int(lines[0])
    yt = list(map(int, lines[1].split()))
    yp = list(map(int, lines[2].split()))
    correct = sum(1 for a, b in zip(yt, yp) if a == b)
    return repr(correct / n) + "\n"


def solve_matrix_vector_multiply(s: str) -> str:
    lines = s.splitlines()
    m, n = map(int, lines[0].split())
    A = [list(map(float, lines[1 + i].split())) for i in range(m)]
    x = list(map(float, lines[1 + m].split()))
    y = [sum(A[i][j] * x[j] for j in range(n)) for i in range(m)]
    return _fmt_row(y) + "\n"


def solve_matmul(s: str) -> str:
    lines = s.splitlines()
    m, k, n = map(int, lines[0].split())
    A = [list(map(float, lines[1 + i].split())) for i in range(m)]
    B = [list(map(float, lines[1 + m + i].split())) for i in range(k)]
    out_lines = []
    for i in range(m):
        row = []
        for j in range(n):
            v = 0.0
            for t in range(k):
                v += A[i][t] * B[t][j]
            row.append(v)
        out_lines.append(_fmt_row(row))
    return "\n".join(out_lines) + "\n"


def solve_linear_regression_1d(s: str) -> str:
    lines = s.splitlines()
    n = int(lines[0])
    x = list(map(float, lines[1].split()))
    y = list(map(float, lines[2].split()))
    mx = sum(x) / n
    my = sum(y) / n
    num = sum((xi - mx) * (yi - my) for xi, yi in zip(x, y))
    den = sum((xi - mx) ** 2 for xi in x)
    m = num / den
    b = my - m * mx
    return f"{repr(m)} {repr(b)}\n"


def solve_knn_classify(s: str) -> str:
    lines = s.splitlines()
    n, d, k = map(int, lines[0].split())
    pts: list[tuple[list[float], int]] = []
    for i in range(n):
        parts = lines[1 + i].split()
        features = list(map(float, parts[:d]))
        label = int(parts[d])
        pts.append((features, label))
    q = list(map(float, lines[1 + n].split()))
    dists = [
        (sum((a - b) ** 2 for a, b in zip(pt, q)), label, idx)
        for idx, (pt, label) in enumerate(pts)
    ]
    dists.sort(key=lambda t: (t[0], t[2]))  # stable by distance, then insertion order
    neighbors = dists[:k]
    counts: dict[int, int] = {}
    for _, lab, _ in neighbors:
        counts[lab] = counts.get(lab, 0) + 1
    max_count = max(counts.values())
    winner = min(lab for lab, c in counts.items() if c == max_count)
    return f"{winner}\n"


def solve_kmeans_one_iter(s: str) -> str:
    lines = s.splitlines()
    n, d, k = map(int, lines[0].split())
    pts = [list(map(float, lines[1 + i].split())) for i in range(n)]
    centroids = [list(map(float, lines[1 + n + j].split())) for j in range(k)]

    def dist(a, b):
        return sum((x - y) ** 2 for x, y in zip(a, b))

    assignments = []
    for p in pts:
        best_j, best_d = 0, dist(p, centroids[0])
        for j in range(1, k):
            dj = dist(p, centroids[j])
            if dj < best_d:
                best_j, best_d = j, dj
        assignments.append(best_j)

    new_centroids = [list(c) for c in centroids]
    for j in range(k):
        mem = [pts[i] for i, a in enumerate(assignments) if a == j]
        if mem:
            new_centroids[j] = [sum(p[t] for p in mem) / len(mem) for t in range(d)]
    return "\n".join(_fmt_row(c) for c in new_centroids) + "\n"


def solve_mlp_forward(s: str) -> str:
    lines = s.splitlines()
    d, h, c = map(int, lines[0].split())
    idx = 1
    W1 = [list(map(float, lines[idx + i].split())) for i in range(h)]
    idx += h
    b1 = list(map(float, lines[idx].split()))
    idx += 1
    W2 = [list(map(float, lines[idx + i].split())) for i in range(c)]
    idx += c
    b2 = list(map(float, lines[idx].split()))
    idx += 1
    x = list(map(float, lines[idx].split()))

    hidden = [max(0.0, sum(W1[i][j] * x[j] for j in range(d)) + b1[i]) for i in range(h)]
    out = [sum(W2[i][j] * hidden[j] for j in range(h)) + b2[i] for i in range(c)]
    m = max(out)
    exps = [math.exp(v - m) for v in out]
    total = sum(exps)
    probs = [e / total for e in exps]
    return _fmt_row(probs) + "\n"


def solve_scaled_dot_product_attention(s: str) -> str:
    lines = s.splitlines()
    n, d = map(int, lines[0].split())
    Q = [list(map(float, lines[1 + i].split())) for i in range(n)]
    K = [list(map(float, lines[1 + n + i].split())) for i in range(n)]
    V = [list(map(float, lines[1 + 2 * n + i].split())) for i in range(n)]
    scale = math.sqrt(d)
    S = [[sum(Q[i][t] * K[j][t] for t in range(d)) / scale for j in range(n)] for i in range(n)]
    A = []
    for row in S:
        m = max(row)
        exps = [math.exp(v - m) for v in row]
        tot = sum(exps)
        A.append([e / tot for e in exps])
    out_lines = []
    for i in range(n):
        row = [sum(A[i][j] * V[j][t] for j in range(n)) for t in range(d)]
        out_lines.append(_fmt_row(row))
    return "\n".join(out_lines) + "\n"


# ---------- ML / AI case generators ----------

def cases_softmax():
    rng = random.Random(42)
    cases = [
        "3\n1 2 3\n",
        "1\n42\n",
        "4\n0 0 0 0\n",
        "2\n1 -1\n",
        "5\n1 2 3 4 5\n",
        "3\n-100 -100 -100\n",
        "3\n1000 1001 1002\n",
        "4\n-1000 -999 -998 -997\n",
        "2\n0 1\n",
        "2\n1 0\n",
        "3\n0 5 10\n",
        "5\n-2 -1 0 1 2\n",
        "1\n-1000\n",
        "1\n0\n",
        "1\n1000\n",
        "4\n5 5 5 5\n",
        "3\n1 1.5 2\n",
    ]
    for _ in range(6):
        n = rng.randint(2, 8)
        xs = [round(rng.uniform(-5, 5), 3) for _ in range(n)]
        cases.append(f"{n}\n{' '.join(map(str, xs))}\n")
    return (cases, 2)


def cases_relu_activation():
    rng = random.Random(43)
    cases = [
        "5\n-2 -1 0 1 2\n",
        "1\n-7.5\n",
        "3\n0 0 0\n",
        "1\n0\n",
        "1\n5\n",
        "1\n-5\n",
        "4\n-1 -2 -3 -4\n",
        "4\n1 2 3 4\n",
        "6\n-1 1 -1 1 -1 1\n",
        "5\n0.5 -0.5 0.25 -0.25 0\n",
        "3\n1000000 -1000000 0\n",
        "2\n-0.1 0.1\n",
        "8\n-8 -7 -6 -5 0 5 6 7\n",
        "1\n-1e-9\n",
        "1\n1e-9\n",
    ]
    for _ in range(8):
        n = rng.randint(1, 10)
        xs = [round(rng.uniform(-10, 10), 3) for _ in range(n)]
        cases.append(f"{n}\n{' '.join(map(str, xs))}\n")
    return (cases, 2)


def cases_cosine_similarity():
    rng = random.Random(44)
    cases = [
        "3\n1 2 3\n4 5 6\n",
        "2\n1 0\n0 1\n",
        "3\n1 2 3\n2 4 6\n",
        "3\n1 2 3\n-1 -2 -3\n",
        "3\n0 0 0\n1 2 3\n",
        "3\n1 2 3\n0 0 0\n",
        "3\n0 0 0\n0 0 0\n",
        "1\n5\n3\n",
        "1\n-5\n3\n",
        "4\n1 1 1 1\n1 1 1 1\n",
        "4\n1 1 1 1\n-1 -1 -1 -1\n",
        "2\n3 4\n4 3\n",
        "2\n1 2\n2 4\n",
        "5\n1 0 0 0 0\n0 1 0 0 0\n",
        "3\n1 0 0\n1 1 0\n",
    ]
    for _ in range(8):
        n = rng.randint(2, 8)
        a = [round(rng.uniform(-5, 5), 3) for _ in range(n)]
        b = [round(rng.uniform(-5, 5), 3) for _ in range(n)]
        cases.append(f"{n}\n{' '.join(map(str, a))}\n{' '.join(map(str, b))}\n")
    return (cases, 2)


def cases_mean_squared_error():
    rng = random.Random(45)
    cases = [
        "3\n1 2 3\n1 2 3\n",
        "4\n0 0 0 0\n1 1 1 1\n",
        "2\n3 5\n1 2\n",
        "1\n0\n0\n",
        "1\n100\n100\n",
        "1\n1\n0\n",
        "5\n1 2 3 4 5\n5 4 3 2 1\n",
        "3\n-1 -2 -3\n-1 -2 -3\n",
        "2\n1e-3 2e-3\n1e-3 2e-3\n",
        "4\n10 20 30 40\n11 19 31 39\n",
        "2\n100 -100\n100 -100\n",
        "3\n1.5 2.5 3.5\n1 2 3\n",
    ]
    for _ in range(10):
        n = rng.randint(1, 12)
        y = [round(rng.uniform(-10, 10), 3) for _ in range(n)]
        yh = [round(yi + rng.uniform(-1, 1), 3) for yi in y]
        cases.append(f"{n}\n{' '.join(map(str, yh))}\n{' '.join(map(str, y))}\n")
    return (cases, 2)


def cases_binary_cross_entropy():
    rng = random.Random(46)
    cases = [
        "4\n0.9 0.1 0.8 0.35\n1 0 1 0\n",
        "1\n0.5\n1\n",
        "2\n0.9999 0.0001\n1 0\n",
        "1\n0.5\n0\n",
        "2\n0.99 0.99\n1 1\n",
        "2\n0.01 0.01\n0 0\n",
        "3\n0.7 0.2 0.5\n1 0 1\n",
        "4\n0.5 0.5 0.5 0.5\n0 0 1 1\n",
        "1\n0.9\n1\n",
        "1\n0.1\n0\n",
        "1\n0.9\n0\n",
        "1\n0.1\n1\n",
        "6\n0.9 0.8 0.7 0.3 0.2 0.1\n1 1 1 0 0 0\n",
    ]
    for _ in range(10):
        n = rng.randint(1, 12)
        p = [round(rng.uniform(0.05, 0.95), 3) for _ in range(n)]
        y = [rng.randint(0, 1) for _ in range(n)]
        cases.append(f"{n}\n{' '.join(map(str, p))}\n{' '.join(map(str, y))}\n")
    return (cases, 2)


def cases_accuracy_score():
    rng = random.Random(47)
    cases = [
        "5\n0 1 1 2 2\n0 1 2 2 2\n",
        "3\n1 1 1\n0 0 0\n",
        "4\n7 7 7 7\n7 7 7 7\n",
        "1\n0\n0\n",
        "1\n0\n1\n",
        "2\n0 0\n0 0\n",
        "2\n0 1\n1 0\n",
        "10\n0 0 0 0 0 1 1 1 1 1\n0 0 1 1 0 0 0 1 1 1\n",
        "4\n3 3 3 3\n1 2 3 4\n",
        "6\n0 1 2 3 4 5\n0 1 2 3 4 5\n",
        "6\n0 1 2 3 4 5\n5 4 3 2 1 0\n",
        "8\n1 2 3 1 2 3 1 2\n1 2 3 1 2 3 1 2\n",
    ]
    for _ in range(10):
        n = rng.randint(1, 20)
        yt = [rng.randint(0, 4) for _ in range(n)]
        yp = [yt[i] if rng.random() < 0.5 else rng.randint(0, 4) for i in range(n)]
        cases.append(f"{n}\n{' '.join(map(str, yt))}\n{' '.join(map(str, yp))}\n")
    return (cases, 2)


def cases_matrix_vector_multiply():
    rng = random.Random(48)
    cases = [
        "2 3\n1 2 3\n4 5 6\n1 1 1\n",
        "1 1\n3\n2\n",
        "3 2\n1 0\n0 1\n1 1\n2 3\n",
        "2 2\n1 0\n0 1\n5 7\n",
        "2 2\n0 0\n0 0\n1 2\n",
        "3 3\n1 0 0\n0 1 0\n0 0 1\n9 8 7\n",
        "1 3\n1 2 3\n4 5 6\n",
        "3 1\n1\n2\n3\n5\n",
        "2 4\n1 2 3 4\n-1 -2 -3 -4\n1 1 1 1\n",
        "2 2\n1 2\n3 4\n5 6\n",
        "3 3\n1 2 3\n4 5 6\n7 8 9\n1 0 1\n",
        "4 2\n1 0\n0 1\n2 0\n0 2\n1 1\n",
    ]
    for _ in range(10):
        m = rng.randint(1, 8)
        n = rng.randint(1, 8)
        A = [[round(rng.uniform(-3, 3), 2) for _ in range(n)] for _ in range(m)]
        x = [round(rng.uniform(-3, 3), 2) for _ in range(n)]
        rows = "\n".join(" ".join(map(str, row)) for row in A)
        cases.append(f"{m} {n}\n{rows}\n{' '.join(map(str, x))}\n")
    return (cases, 2)


def cases_matmul():
    rng = random.Random(49)
    cases = [
        "2 2 2\n1 2\n3 4\n5 6\n7 8\n",
        "1 1 1\n3\n4\n",
        "2 3 2\n1 0 2\n-1 3 1\n3 1\n2 1\n1 0\n",
        "2 2 2\n1 0\n0 1\n5 6\n7 8\n",  # identity * B = B
        "1 3 1\n1 2 3\n4\n5\n6\n",
        "3 1 3\n1\n2\n3\n1 2 3\n",
        "2 2 2\n0 0\n0 0\n1 2\n3 4\n",
        "2 2 2\n1 1\n1 1\n1 1\n1 1\n",
        "1 1 2\n5\n2 3\n",
        "2 1 1\n2\n3\n4\n",
    ]
    for _ in range(12):
        m = rng.randint(1, 6)
        k = rng.randint(1, 6)
        n = rng.randint(1, 6)
        A = [[round(rng.uniform(-3, 3), 2) for _ in range(k)] for _ in range(m)]
        B = [[round(rng.uniform(-3, 3), 2) for _ in range(n)] for _ in range(k)]
        a_rows = "\n".join(" ".join(map(str, r)) for r in A)
        b_rows = "\n".join(" ".join(map(str, r)) for r in B)
        cases.append(f"{m} {k} {n}\n{a_rows}\n{b_rows}\n")
    return (cases, 2)


def cases_linear_regression_1d():
    rng = random.Random(50)
    cases = [
        "5\n1 2 3 4 5\n2 4 6 8 10\n",
        "2\n0 1\n1 3\n",
        "3\n1 2 3\n5 5 5\n",
        "3\n0 1 2\n1 2 3\n",
        "4\n0 1 2 3\n0 -1 -2 -3\n",
        "2\n1 2\n2 4\n",
        "5\n-2 -1 0 1 2\n-5 -3 -1 1 3\n",
        "3\n0 1 2\n0 0 0\n",
        "4\n1 2 3 4\n10 20 30 40\n",
        "5\n0 1 2 3 4\n1 3 5 7 9\n",
    ]
    for _ in range(12):
        n = rng.randint(2, 20)
        xs = sorted(set(round(rng.uniform(-10, 10), 2) for _ in range(n)))
        while len(xs) < 2:
            xs = sorted(set(xs + [round(rng.uniform(-10, 10), 2)]))
        m_true = round(rng.uniform(-3, 3), 2)
        b_true = round(rng.uniform(-3, 3), 2)
        ys = [round(m_true * x + b_true + rng.uniform(-0.1, 0.1), 3) for x in xs]
        cases.append(
            f"{len(xs)}\n{' '.join(map(str, xs))}\n{' '.join(map(str, ys))}\n"
        )
    return (cases, 2)


def cases_knn_classify():
    rng = random.Random(51)
    cases = [
        "4 2 3\n0 0 0\n1 0 0\n5 5 1\n6 5 1\n1 1\n",
        "3 1 1\n0 0\n5 1\n10 2\n4\n",
        "4 2 2\n0 0 0\n0 1 1\n5 5 2\n5 6 2\n0 0.5\n",
        "1 1 1\n0 0\n10\n",
        "5 2 5\n0 0 0\n1 0 0\n0 1 0\n5 5 1\n5 6 1\n2 2\n",
        "6 1 3\n0 0\n0 0\n0 0\n1 1\n1 1\n1 1\n0.4\n",
        "4 2 1\n0 0 0\n1 1 1\n2 2 2\n3 3 3\n1.1 1.1\n",
        # Tie breaking: two labels each get count 1 among k=2 -> pick smaller
        "3 1 2\n0 0\n10 2\n20 1\n5\n",
        "2 1 2\n0 0\n10 1\n5\n",
        "5 2 3\n0 0 0\n1 0 0\n10 10 1\n11 10 1\n5 5 2\n0.5 0\n",
    ]
    for _ in range(14):
        d = rng.randint(1, 4)
        k_clusters = rng.randint(2, 3)
        n = rng.randint(k_clusters, 10)
        centers = [[rng.uniform(-5, 5) for _ in range(d)] for _ in range(k_clusters)]
        pts = []
        for i in range(n):
            ci = i % k_clusters
            p = [round(centers[ci][t] + rng.uniform(-0.3, 0.3), 2) for t in range(d)]
            pts.append((p, ci))
        k = rng.choice([1, 3, min(5, n)])
        q = [round(rng.uniform(-5, 5), 2) for _ in range(d)]
        lines = [f"{n} {d} {k}"]
        for p, lab in pts:
            lines.append(" ".join(map(str, p)) + f" {lab}")
        lines.append(" ".join(map(str, q)))
        cases.append("\n".join(lines) + "\n")
    return (cases, 2)


def cases_kmeans_one_iter():
    rng = random.Random(52)
    cases = [
        "4 2 2\n0 0\n0 1\n10 10\n10 11\n0 0\n10 10\n",
        "3 1 1\n1\n2\n3\n0\n",
        "2 2 2\n1 1\n1 1\n0 0\n5 5\n",  # empty cluster case: all assigned to first (tied distance -> smaller index)
        "6 1 2\n0\n1\n2\n10\n11\n12\n0\n10\n",
        "1 1 1\n5\n0\n",
        "4 2 2\n-1 0\n1 0\n0 -1\n0 1\n-2 0\n2 0\n",
        "3 2 3\n0 0\n1 1\n2 2\n0 0\n1 1\n2 2\n",
        "5 1 2\n0\n0\n0\n100\n100\n0\n100\n",
        "4 2 2\n0 0\n0 0\n10 10\n10 10\n0 0\n10 10\n",
        "6 2 3\n0 0\n0 1\n10 10\n10 11\n5 5\n5 6\n0 0\n5 5\n10 10\n",
    ]
    for _ in range(14):
        d = rng.randint(1, 3)
        k = rng.randint(1, 3)
        n = rng.randint(k, 10)
        centers = [[rng.uniform(-5, 5) for _ in range(d)] for _ in range(k)]
        pts = []
        for _ in range(n):
            ci = rng.randint(0, k - 1)
            p = [round(centers[ci][t] + rng.uniform(-0.5, 0.5), 2) for t in range(d)]
            pts.append(p)
        init = [[round(rng.uniform(-5, 5), 2) for _ in range(d)] for _ in range(k)]
        lines = [f"{n} {d} {k}"]
        lines += [" ".join(map(str, p)) for p in pts]
        lines += [" ".join(map(str, c)) for c in init]
        cases.append("\n".join(lines) + "\n")
    return (cases, 2)


def cases_mlp_forward():
    rng = random.Random(53)
    cases = [
        "2 2 2\n1 0\n0 1\n0 0\n1 -1\n1 1\n0 0\n1 2\n",
        "1 1 2\n1\n0\n1\n-1\n0 0\n2\n",
        "2 3 3\n1 0\n0 1\n1 1\n0 0 0\n1 0 0\n0 1 0\n0 0 1\n0 0 0\n1 1\n",
        "1 1 1\n1\n0\n1\n0\n1\n",
        "2 2 2\n-1 -1\n-1 -1\n0 0\n1 1\n1 1\n0 0\n1 1\n",  # all hidden dead
        "1 1 2\n0\n0\n1\n-1\n0 0\n1\n",
    ]
    for _ in range(16):
        d = rng.randint(1, 4)
        h = rng.randint(1, 5)
        c = rng.randint(2, 4)
        W1 = [[round(rng.uniform(-1.5, 1.5), 2) for _ in range(d)] for _ in range(h)]
        b1 = [round(rng.uniform(-1, 1), 2) for _ in range(h)]
        W2 = [[round(rng.uniform(-1.5, 1.5), 2) for _ in range(h)] for _ in range(c)]
        b2 = [round(rng.uniform(-1, 1), 2) for _ in range(c)]
        x = [round(rng.uniform(-2, 2), 2) for _ in range(d)]
        lines = [f"{d} {h} {c}"]
        lines += [" ".join(map(str, r)) for r in W1]
        lines.append(" ".join(map(str, b1)))
        lines += [" ".join(map(str, r)) for r in W2]
        lines.append(" ".join(map(str, b2)))
        lines.append(" ".join(map(str, x)))
        cases.append("\n".join(lines) + "\n")
    return (cases, 2)


def cases_scaled_dot_product_attention():
    rng = random.Random(54)
    cases = [
        "1 2\n1 0\n1 0\n3 4\n",
        "2 2\n1 0\n0 1\n1 0\n0 1\n5 0\n0 7\n",
        "2 1\n0\n0\n0\n0\n1\n2\n",
        "1 1\n5\n3\n7\n",
        "3 1\n0\n0\n0\n0\n0\n0\n1\n2\n3\n",
        "2 2\n0 0\n0 0\n0 0\n0 0\n1 2\n3 4\n",
        "2 3\n1 0 0\n0 1 0\n1 0 0\n0 1 0\n5 0 0\n0 7 0\n",
    ]
    for _ in range(16):
        n = rng.randint(1, 6)
        d = rng.randint(1, 4)
        def mat():
            return [[round(rng.uniform(-1.5, 1.5), 2) for _ in range(d)] for _ in range(n)]
        Q, K, V = mat(), mat(), mat()
        lines = [f"{n} {d}"]
        lines += [" ".join(map(str, r)) for r in Q]
        lines += [" ".join(map(str, r)) for r in K]
        lines += [" ".join(map(str, r)) for r in V]
        cases.append("\n".join(lines) + "\n")
    return (cases, 2)


PROBLEMS: dict[str, tuple] = {
    "sum-two-numbers": (solve_sum_two_numbers, cases_sum_two_numbers),
    "reverse-string": (solve_reverse_string, cases_reverse_string),
    "fizzbuzz": (solve_fizzbuzz, cases_fizzbuzz),
    "two-sum-indices": (solve_two_sum_indices, cases_two_sum_indices),
    "palindrome-check": (solve_palindrome_check, cases_palindrome_check),
    "max-in-array": (solve_max_in_array, cases_max_in_array),
    "count-vowels": (solve_count_vowels, cases_count_vowels),
    "gcd-two": (solve_gcd_two, cases_gcd_two),
    "fibonacci-nth": (solve_fibonacci_nth, cases_fibonacci_nth),
    "balanced-parens": (solve_balanced_parens, cases_balanced_parens),
    "binary-search": (solve_binary_search, cases_binary_search),
    "array-reverse": (solve_array_reverse, cases_array_reverse),
    "prime-check": (solve_prime_check, cases_prime_check),
    "count-distinct": (solve_count_distinct, cases_count_distinct),
    "merge-sorted": (solve_merge_sorted, cases_merge_sorted),
    "longest-subarray-sum": (solve_longest_subarray_sum, cases_longest_subarray_sum),
    "climb-stairs": (solve_climb_stairs, cases_climb_stairs),
    "valid-anagram": (solve_valid_anagram, cases_valid_anagram),
    "matrix-transpose": (solve_matrix_transpose, cases_matrix_transpose),
    "bfs-grid-shortest": (solve_bfs_grid_shortest, cases_bfs_grid_shortest),
    "sort-and-median": (solve_sort_and_median, cases_sort_and_median),
    "unique-char-first": (solve_unique_char_first, cases_unique_char_first),
    "rotate-array": (solve_rotate_array, cases_rotate_array),
    "count-inversions": (solve_count_inversions, cases_count_inversions),
    "valid-sudoku-row": (solve_valid_sudoku_row, cases_valid_sudoku_row),
    # ML / AI problems
    "softmax": (solve_softmax, cases_softmax),
    "relu-activation": (solve_relu_activation, cases_relu_activation),
    "cosine-similarity": (solve_cosine_similarity, cases_cosine_similarity),
    "mean-squared-error": (solve_mean_squared_error, cases_mean_squared_error),
    "binary-cross-entropy": (solve_binary_cross_entropy, cases_binary_cross_entropy),
    "accuracy-score": (solve_accuracy_score, cases_accuracy_score),
    "matrix-vector-multiply": (solve_matrix_vector_multiply, cases_matrix_vector_multiply),
    "matmul": (solve_matmul, cases_matmul),
    "linear-regression-1d": (solve_linear_regression_1d, cases_linear_regression_1d),
    "knn-classify": (solve_knn_classify, cases_knn_classify),
    "kmeans-one-iter": (solve_kmeans_one_iter, cases_kmeans_one_iter),
    "mlp-forward": (solve_mlp_forward, cases_mlp_forward),
    "scaled-dot-product-attention": (solve_scaled_dot_product_attention, cases_scaled_dot_product_attention),
}


def main() -> int:
    out: dict[str, list[dict]] = {}
    problems_fewer_than_20: list[str] = []
    for slug, (solve, cases_fn) in PROBLEMS.items():
        inputs, n_samples = cases_fn()
        if len(inputs) < 20:
            problems_fewer_than_20.append(f"{slug} ({len(inputs)})")
        out[slug] = []
        for i, inp in enumerate(inputs):
            try:
                expected = solve(inp)
            except Exception as e:
                print(f"ERROR computing expected for {slug} case {i}: {e}", file=sys.stderr)
                print(f"   input: {inp!r}", file=sys.stderr)
                return 1
            out[slug].append({
                "input": inp,
                "expected_output": expected,
                "is_sample": i < n_samples,
            })

    if problems_fewer_than_20:
        print("WARN: problems with fewer than 20 cases:", problems_fewer_than_20, file=sys.stderr)

    dest = Path(__file__).resolve().parent.parent / "src-tauri" / "src" / "builtin_tests.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=2))
    totals = {k: len(v) for k, v in out.items()}
    print(f"Wrote {sum(totals.values())} test cases across {len(totals)} problems -> {dest}")
    for slug, count in totals.items():
        print(f"  {slug}: {count}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
