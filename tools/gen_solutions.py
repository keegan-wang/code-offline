#!/usr/bin/env python3
"""Reference solutions for the 25 built-in problems in Python, C, C++, Java.

Emits src-tauri/src/builtin_solutions.json of shape:
    { "<slug>": { "python": "...", "c": "...", "cpp": "...", "java": "..." } }

The Python solutions are also executed against the generated test cases to
self-verify correctness before writing. The other languages are not
compiled here; they're smoke-read for rough validity only.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

# Importing this actually executes gen_tests, which defines solve_* fns
sys.path.insert(0, str(Path(__file__).resolve().parent))
from gen_tests import PROBLEMS as TEST_PROBLEMS  # noqa: E402

# ---------------------------------------------------------------------------
# Python solutions: reuse the reference solvers from gen_tests.py directly.
# Wrap them in stdin/stdout boilerplate.
# ---------------------------------------------------------------------------
PY = {}

PY["sum-two-numbers"] = """import sys
a, b = map(int, sys.stdin.read().split())
print(a + b)
"""

PY["reverse-string"] = """import sys
s = sys.stdin.readline().rstrip('\\n')
print(s[::-1])
"""

PY["fizzbuzz"] = """import sys
n = int(sys.stdin.readline())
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
print("\\n".join(out))
"""

PY["two-sum-indices"] = """import sys
data = sys.stdin.read().split()
n, target = int(data[0]), int(data[1])
arr = list(map(int, data[2:2 + n]))
seen = {}
for i, x in enumerate(arr):
    if target - x in seen:
        print(seen[target - x] + 1, i + 1)
        break
    if x not in seen:
        seen[x] = i
"""

PY["palindrome-check"] = """import sys
s = sys.stdin.readline().rstrip('\\n')
print("YES" if s == s[::-1] else "NO")
"""

PY["max-in-array"] = """import sys
data = sys.stdin.read().split()
n = int(data[0])
arr = list(map(int, data[1:1 + n]))
print(max(arr))
"""

PY["count-vowels"] = """import sys
s = sys.stdin.readline().rstrip('\\n')
print(sum(1 for c in s if c in 'aeiou'))
"""

PY["gcd-two"] = """import sys, math
a, b = map(int, sys.stdin.read().split())
print(math.gcd(a, b))
"""

PY["fibonacci-nth"] = """import sys
MOD = 1_000_000_007
n = int(sys.stdin.readline())
a, b = 0, 1
for _ in range(n):
    a, b = b, (a + b) % MOD
print(a)
"""

PY["balanced-parens"] = """import sys
s = sys.stdin.readline().rstrip('\\n')
pairs = {')': '(', ']': '[', '}': '{'}
stack = []
ok = True
for c in s:
    if c in '([{':
        stack.append(c)
    elif c in ')]}':
        if not stack or stack.pop() != pairs[c]:
            ok = False
            break
print("YES" if ok and not stack else "NO")
"""

PY["binary-search"] = """import sys
data = sys.stdin.read().split()
n, target = int(data[0]), int(data[1])
arr = list(map(int, data[2:2 + n]))
lo, hi = 0, n - 1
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
print(ans)
"""

PY["array-reverse"] = """import sys
data = sys.stdin.read().split()
n = int(data[0])
arr = data[1:1 + n]
print(" ".join(reversed(arr)))
"""

PY["prime-check"] = """import sys
n = int(sys.stdin.readline())
def is_prime(n):
    if n < 2: return False
    if n < 4: return True
    if n % 2 == 0: return False
    i = 3
    while i * i <= n:
        if n % i == 0: return False
        i += 2
    return True
print("YES" if is_prime(n) else "NO")
"""

PY["count-distinct"] = """import sys
data = sys.stdin.read().split()
n = int(data[0])
print(len(set(data[1:1 + n])))
"""

PY["merge-sorted"] = """import sys
data = sys.stdin.read().split()
n, m = int(data[0]), int(data[1])
a = list(map(int, data[2:2 + n]))
b = list(map(int, data[2 + n:2 + n + m]))
i = j = 0
out = []
while i < n and j < m:
    if a[i] <= b[j]:
        out.append(a[i]); i += 1
    else:
        out.append(b[j]); j += 1
out.extend(a[i:]); out.extend(b[j:])
print(" ".join(map(str, out)))
"""

PY["longest-subarray-sum"] = """import sys
data = sys.stdin.read().split()
n = int(data[0])
arr = list(map(int, data[1:1 + n]))
best = cur = arr[0]
for x in arr[1:]:
    cur = max(x, cur + x)
    best = max(best, cur)
print(best)
"""

PY["climb-stairs"] = """import sys
MOD = 1_000_000_007
n = int(sys.stdin.readline())
a, b = 1, 1
for _ in range(n):
    a, b = b, (a + b) % MOD
print(a)
"""

PY["valid-anagram"] = """import sys
from collections import Counter
lines = sys.stdin.read().splitlines()
a = lines[0] if len(lines) > 0 else ""
b = lines[1] if len(lines) > 1 else ""
print("YES" if Counter(a) == Counter(b) else "NO")
"""

PY["matrix-transpose"] = """import sys
data = sys.stdin.read().splitlines()
r, c = map(int, data[0].split())
grid = [list(map(int, data[1 + i].split())) for i in range(r)]
for j in range(c):
    print(" ".join(str(grid[i][j]) for i in range(r)))
"""

PY["bfs-grid-shortest"] = """import sys
from collections import deque
data = sys.stdin.read().splitlines()
r, c = map(int, data[0].split())
grid = [data[1 + i] for i in range(r)]
if grid[0][0] == '#' or grid[r-1][c-1] == '#':
    print(-1)
else:
    q = deque([(0, 0, 1)])
    seen = {(0, 0)}
    ans = -1
    while q:
        i, j, d = q.popleft()
        if (i, j) == (r - 1, c - 1):
            ans = d
            break
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ni, nj = i + di, j + dj
            if 0 <= ni < r and 0 <= nj < c and grid[ni][nj] == '.' and (ni, nj) not in seen:
                seen.add((ni, nj))
                q.append((ni, nj, d + 1))
    print(ans)
"""

PY["sort-and-median"] = """import sys
data = sys.stdin.read().split()
n = int(data[0])
arr = sorted(map(int, data[1:1 + n]))
if n % 2 == 1:
    print(arr[n // 2])
else:
    total = arr[n // 2 - 1] + arr[n // 2]
    print(total // 2 if total >= 0 or total % 2 == 0 else -((-total) // 2))
"""

PY["unique-char-first"] = """import sys
from collections import Counter
s = sys.stdin.readline().rstrip('\\n')
counts = Counter(s)
ans = -1
for i, c in enumerate(s):
    if counts[c] == 1:
        ans = i
        break
print(ans)
"""

PY["rotate-array"] = """import sys
data = sys.stdin.read().split()
n, k = int(data[0]), int(data[1])
arr = data[2:2 + n]
k %= n
rot = arr[-k:] + arr[:-k] if k else arr[:]
print(" ".join(rot))
"""

PY["count-inversions"] = """import sys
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
data = sys.stdin.read().split()
n = int(data[0])
arr = list(map(int, data[1:1 + n]))
_, inv = merge_count(arr)
print(inv)
"""

PY["valid-sudoku-row"] = """import sys
xs = list(map(int, sys.stdin.read().split()))
nz = [x for x in xs if x != 0]
print("YES" if len(nz) == len(set(nz)) else "NO")
"""

# ---- Python: ML / AI solutions --------------------------------------------
# Numerical outputs use repr(float) for shortest round-trip representation,
# matching how the expected outputs are produced in tools/gen_tests.py.

PY["softmax"] = """import sys, math
data = sys.stdin.read().split()
n = int(data[0])
x = list(map(float, data[1:1 + n]))
m = max(x)
exps = [math.exp(v - m) for v in x]
total = sum(exps)
print(" ".join(repr(e / total) for e in exps))
"""

PY["relu-activation"] = """import sys
data = sys.stdin.read().split()
n = int(data[0])
x = list(map(float, data[1:1 + n]))
print(" ".join(repr(max(0.0, v)) for v in x))
"""

PY["cosine-similarity"] = """import sys, math
data = sys.stdin.read().split()
n = int(data[0])
a = list(map(float, data[1:1 + n]))
b = list(map(float, data[1 + n:1 + 2 * n]))
dot = sum(x * y for x, y in zip(a, b))
na = math.sqrt(sum(x * x for x in a))
nb = math.sqrt(sum(x * x for x in b))
if na == 0 or nb == 0:
    print(0)
else:
    print(repr(dot / (na * nb)))
"""

PY["mean-squared-error"] = """import sys
data = sys.stdin.read().split()
n = int(data[0])
yh = list(map(float, data[1:1 + n]))
y = list(map(float, data[1 + n:1 + 2 * n]))
mse = sum((a - b) ** 2 for a, b in zip(yh, y)) / n
print(repr(mse))
"""

PY["binary-cross-entropy"] = """import sys, math
data = sys.stdin.read().split()
n = int(data[0])
p = list(map(float, data[1:1 + n]))
y = list(map(int, data[1 + n:1 + 2 * n]))
total = 0.0
for pi, yi in zip(p, y):
    total += -(yi * math.log(pi) + (1 - yi) * math.log(1 - pi))
print(repr(total / n))
"""

PY["accuracy-score"] = """import sys
data = sys.stdin.read().split()
n = int(data[0])
yt = list(map(int, data[1:1 + n]))
yp = list(map(int, data[1 + n:1 + 2 * n]))
correct = sum(1 for a, b in zip(yt, yp) if a == b)
print(repr(correct / n))
"""

PY["matrix-vector-multiply"] = """import sys
data = sys.stdin.read().split()
m, n = int(data[0]), int(data[1])
idx = 2
A = []
for _ in range(m):
    A.append([float(t) for t in data[idx:idx + n]])
    idx += n
x = [float(t) for t in data[idx:idx + n]]
y = [sum(A[i][j] * x[j] for j in range(n)) for i in range(m)]
print(" ".join(repr(v) for v in y))
"""

PY["matmul"] = """import sys
data = sys.stdin.read().split()
m, k, n = int(data[0]), int(data[1]), int(data[2])
idx = 3
A = []
for _ in range(m):
    A.append([float(t) for t in data[idx:idx + k]])
    idx += k
B = []
for _ in range(k):
    B.append([float(t) for t in data[idx:idx + n]])
    idx += n
out = []
for i in range(m):
    row = []
    for j in range(n):
        v = 0.0
        for t in range(k):
            v += A[i][t] * B[t][j]
        row.append(v)
    out.append(" ".join(repr(v) for v in row))
print("\\n".join(out))
"""

PY["linear-regression-1d"] = """import sys
data = sys.stdin.read().split()
n = int(data[0])
x = list(map(float, data[1:1 + n]))
y = list(map(float, data[1 + n:1 + 2 * n]))
mx = sum(x) / n
my = sum(y) / n
num = sum((xi - mx) * (yi - my) for xi, yi in zip(x, y))
den = sum((xi - mx) ** 2 for xi in x)
m = num / den
b = my - m * mx
print(repr(m), repr(b))
"""

PY["knn-classify"] = """import sys
data = sys.stdin.read().split()
n, d, k = int(data[0]), int(data[1]), int(data[2])
idx = 3
pts = []
for i in range(n):
    features = [float(t) for t in data[idx:idx + d]]
    label = int(data[idx + d])
    pts.append((features, label, i))
    idx += d + 1
q = [float(t) for t in data[idx:idx + d]]
dists = []
for feats, label, i in pts:
    ds = sum((a - b) ** 2 for a, b in zip(feats, q))
    dists.append((ds, i, label))
dists.sort()
neighbors = dists[:k]
counts = {}
for _, _, lab in neighbors:
    counts[lab] = counts.get(lab, 0) + 1
max_c = max(counts.values())
print(min(lab for lab, c in counts.items() if c == max_c))
"""

PY["kmeans-one-iter"] = """import sys
data = sys.stdin.read().split()
n, d, k = int(data[0]), int(data[1]), int(data[2])
idx = 3
pts = []
for _ in range(n):
    pts.append([float(t) for t in data[idx:idx + d]])
    idx += d
centroids = []
for _ in range(k):
    centroids.append([float(t) for t in data[idx:idx + d]])
    idx += d

def dist2(a, b):
    s = 0.0
    for x, y in zip(a, b):
        s += (x - y) ** 2
    return s

assignments = []
for p in pts:
    best_j, best_d = 0, dist2(p, centroids[0])
    for j in range(1, k):
        dj = dist2(p, centroids[j])
        if dj < best_d:
            best_j, best_d = j, dj
    assignments.append(best_j)

new_c = [list(c) for c in centroids]
for j in range(k):
    mem = [pts[i] for i, a in enumerate(assignments) if a == j]
    if mem:
        new_c[j] = [sum(p[t] for p in mem) / len(mem) for t in range(d)]
print("\\n".join(" ".join(repr(v) for v in c) for c in new_c))
"""

PY["mlp-forward"] = """import sys, math
data = sys.stdin.read().split()
d, h, c = int(data[0]), int(data[1]), int(data[2])
idx = 3
W1 = []
for _ in range(h):
    W1.append([float(t) for t in data[idx:idx + d]])
    idx += d
b1 = [float(t) for t in data[idx:idx + h]]
idx += h
W2 = []
for _ in range(c):
    W2.append([float(t) for t in data[idx:idx + h]])
    idx += h
b2 = [float(t) for t in data[idx:idx + c]]
idx += c
x = [float(t) for t in data[idx:idx + d]]

hidden = []
for i in range(h):
    s = b1[i]
    for j in range(d):
        s += W1[i][j] * x[j]
    hidden.append(max(0.0, s))
out = []
for i in range(c):
    s = b2[i]
    for j in range(h):
        s += W2[i][j] * hidden[j]
    out.append(s)
m = max(out)
exps = [math.exp(v - m) for v in out]
total = sum(exps)
print(" ".join(repr(e / total) for e in exps))
"""

PY["scaled-dot-product-attention"] = """import sys, math
data = sys.stdin.read().split()
n, d = int(data[0]), int(data[1])
idx = 2
def read_mat(rows, cols):
    global idx
    M = []
    for _ in range(rows):
        M.append([float(t) for t in data[idx:idx + cols]])
        idx += cols
    return M
Q = read_mat(n, d)
K = read_mat(n, d)
V = read_mat(n, d)
scale = math.sqrt(d)
S = [[sum(Q[i][t] * K[j][t] for t in range(d)) / scale for j in range(n)] for i in range(n)]
A = []
for row in S:
    m = max(row)
    exps = [math.exp(v - m) for v in row]
    tot = sum(exps)
    A.append([e / tot for e in exps])
out_rows = []
for i in range(n):
    row = [sum(A[i][j] * V[j][t] for j in range(n)) for t in range(d)]
    out_rows.append(" ".join(repr(v) for v in row))
print("\\n".join(out_rows))
"""


# ---------------------------------------------------------------------------
# C++ solutions (competitive-programming style).
# ---------------------------------------------------------------------------
_CPP_STD_INCLUDES = """#include <iostream>
#include <iomanip>
#include <string>
#include <vector>
#include <array>
#include <algorithm>
#include <cmath>
#include <stack>
#include <queue>
#include <deque>
#include <map>
#include <set>
#include <tuple>
#include <unordered_map>
#include <unordered_set>
#include <climits>
using namespace std;
"""

CPP = {}

CPP["sum-two-numbers"] = _CPP_STD_INCLUDES + """int main() {
    long long a, b; cin >> a >> b;
    cout << a + b << '\\n';
}
"""

CPP["reverse-string"] = _CPP_STD_INCLUDES + """int main() {
    string s; getline(cin, s);
    reverse(s.begin(), s.end());
    cout << s << '\\n';
}
"""

CPP["fizzbuzz"] = _CPP_STD_INCLUDES + """int main() {
    int n; cin >> n;
    for (int i = 1; i <= n; ++i) {
        if (i % 15 == 0) cout << "FizzBuzz\\n";
        else if (i % 3 == 0) cout << "Fizz\\n";
        else if (i % 5 == 0) cout << "Buzz\\n";
        else cout << i << '\\n';
    }
}
"""

CPP["two-sum-indices"] = _CPP_STD_INCLUDES + """int main() {
    int n; long long target;
    cin >> n >> target;
    vector<long long> a(n);
    for (auto& x : a) cin >> x;
    unordered_map<long long, int> seen;
    for (int i = 0; i < n; ++i) {
        auto it = seen.find(target - a[i]);
        if (it != seen.end()) { cout << it->second + 1 << ' ' << i + 1 << '\\n'; return 0; }
        seen.emplace(a[i], i);
    }
}
"""

CPP["palindrome-check"] = _CPP_STD_INCLUDES + """int main() {
    string s; getline(cin, s);
    string r = s;
    reverse(r.begin(), r.end());
    cout << (s == r ? "YES" : "NO") << '\\n';
}
"""

CPP["max-in-array"] = _CPP_STD_INCLUDES + """int main() {
    int n; cin >> n;
    long long best = LLONG_MIN, x;
    while (n--) { cin >> x; best = max(best, x); }
    cout << best << '\\n';
}
"""

CPP["count-vowels"] = _CPP_STD_INCLUDES + """int main() {
    string s; getline(cin, s);
    int cnt = 0;
    for (char c : s) if (c=='a'||c=='e'||c=='i'||c=='o'||c=='u') ++cnt;
    cout << cnt << '\\n';
}
"""

CPP["gcd-two"] = _CPP_STD_INCLUDES + """int main() {
    unsigned long long a, b; cin >> a >> b;
    while (b) { a %= b; swap(a, b); }
    cout << a << '\\n';
}
"""

CPP["fibonacci-nth"] = _CPP_STD_INCLUDES + """int main() {
    const long long MOD = 1000000007;
    long long n; cin >> n;
    long long a = 0, b = 1;
    for (long long i = 0; i < n; ++i) { long long c = (a + b) % MOD; a = b; b = c; }
    cout << a << '\\n';
}
"""

CPP["balanced-parens"] = _CPP_STD_INCLUDES + """int main() {
    string s; getline(cin, s);
    stack<char> st;
    for (char c : s) {
        if (c=='('||c=='['||c=='{') st.push(c);
        else if (c==')'||c==']'||c=='}') {
            char want = c==')'?'(':c==']'?'[':'{';
            if (st.empty() || st.top() != want) { cout << "NO\\n"; return 0; }
            st.pop();
        }
    }
    cout << (st.empty() ? "YES" : "NO") << '\\n';
}
"""

CPP["binary-search"] = _CPP_STD_INCLUDES + """int main() {
    int n; long long t; cin >> n >> t;
    vector<long long> a(n);
    for (auto& x : a) cin >> x;
    int lo = 0, hi = n - 1, ans = -1;
    while (lo <= hi) {
        int mid = (lo + hi) / 2;
        if (a[mid] == t) { ans = mid; hi = mid - 1; }
        else if (a[mid] < t) lo = mid + 1;
        else hi = mid - 1;
    }
    cout << ans << '\\n';
}
"""

CPP["array-reverse"] = _CPP_STD_INCLUDES + """int main() {
    int n; cin >> n;
    vector<long long> a(n);
    for (auto& x : a) cin >> x;
    reverse(a.begin(), a.end());
    for (int i = 0; i < n; ++i) cout << a[i] << (i + 1 < n ? ' ' : '\\n');
}
"""

CPP["prime-check"] = _CPP_STD_INCLUDES + """int main() {
    long long n; cin >> n;
    if (n < 2) { cout << "NO\\n"; return 0; }
    if (n < 4) { cout << "YES\\n"; return 0; }
    if (n % 2 == 0) { cout << "NO\\n"; return 0; }
    for (long long i = 3; i * i <= n; i += 2)
        if (n % i == 0) { cout << "NO\\n"; return 0; }
    cout << "YES\\n";
}
"""

CPP["count-distinct"] = _CPP_STD_INCLUDES + """int main() {
    int n; cin >> n;
    unordered_set<string> s;
    string x;
    while (n--) { cin >> x; s.insert(x); }
    cout << s.size() << '\\n';
}
"""

CPP["merge-sorted"] = _CPP_STD_INCLUDES + """int main() {
    int n, m; cin >> n >> m;
    vector<long long> a(n), b(m);
    for (auto& x : a) cin >> x;
    for (auto& x : b) cin >> x;
    vector<long long> out;
    int i = 0, j = 0;
    while (i < n && j < m) out.push_back(a[i] <= b[j] ? a[i++] : b[j++]);
    while (i < n) out.push_back(a[i++]);
    while (j < m) out.push_back(b[j++]);
    for (size_t k = 0; k < out.size(); ++k) cout << out[k] << (k + 1 < out.size() ? ' ' : '\\n');
    if (out.empty()) cout << '\\n';
}
"""

CPP["longest-subarray-sum"] = _CPP_STD_INCLUDES + """int main() {
    int n; cin >> n;
    long long best, cur, x;
    cin >> x; best = cur = x;
    for (int i = 1; i < n; ++i) { cin >> x; cur = max(x, cur + x); best = max(best, cur); }
    cout << best << '\\n';
}
"""

CPP["climb-stairs"] = _CPP_STD_INCLUDES + """int main() {
    const long long MOD = 1000000007;
    long long n; cin >> n;
    long long a = 1, b = 1;
    for (long long i = 0; i < n; ++i) { long long c = (a + b) % MOD; a = b; b = c; }
    cout << a << '\\n';
}
"""

CPP["valid-anagram"] = _CPP_STD_INCLUDES + """int main() {
    string a, b;
    getline(cin, a);
    getline(cin, b);
    array<int, 256> ca{}, cb{};
    for (unsigned char c : a) ca[c]++;
    for (unsigned char c : b) cb[c]++;
    cout << (ca == cb ? "YES" : "NO") << '\\n';
}
"""

CPP["matrix-transpose"] = _CPP_STD_INCLUDES + """int main() {
    int r, c; cin >> r >> c;
    vector<vector<long long>> g(r, vector<long long>(c));
    for (auto& row : g) for (auto& x : row) cin >> x;
    for (int j = 0; j < c; ++j) {
        for (int i = 0; i < r; ++i) cout << g[i][j] << (i + 1 < r ? ' ' : '\\n');
    }
}
"""

CPP["bfs-grid-shortest"] = _CPP_STD_INCLUDES + """int main() {
    int r, c; cin >> r >> c;
    vector<string> g(r);
    for (auto& s : g) cin >> s;
    if (g[0][0] == '#' || g[r-1][c-1] == '#') { cout << -1 << '\\n'; return 0; }
    vector<vector<int>> dist(r, vector<int>(c, -1));
    queue<pair<int,int>> q;
    q.push({0, 0}); dist[0][0] = 1;
    int di[] = {1, -1, 0, 0}, dj[] = {0, 0, 1, -1};
    while (!q.empty()) {
        auto p = q.front(); q.pop();
        int i = p.first, j = p.second;
        for (int k = 0; k < 4; ++k) {
            int ni = i + di[k], nj = j + dj[k];
            if (ni < 0 || ni >= r || nj < 0 || nj >= c || g[ni][nj] == '#' || dist[ni][nj] != -1) continue;
            dist[ni][nj] = dist[i][j] + 1;
            q.push({ni, nj});
        }
    }
    cout << dist[r-1][c-1] << '\\n';
}
"""

CPP["sort-and-median"] = _CPP_STD_INCLUDES + """int main() {
    int n; cin >> n;
    vector<long long> a(n);
    for (auto& x : a) cin >> x;
    sort(a.begin(), a.end());
    if (n % 2 == 1) cout << a[n / 2] << '\\n';
    else {
        long long total = a[n/2 - 1] + a[n/2];
        long long med = (total >= 0 || total % 2 == 0) ? total / 2 : -((-total) / 2);
        cout << med << '\\n';
    }
}
"""

CPP["unique-char-first"] = _CPP_STD_INCLUDES + """int main() {
    string s; getline(cin, s);
    array<int, 256> cnt{};
    for (unsigned char c : s) cnt[c]++;
    int ans = -1;
    for (int i = 0; i < (int)s.size(); ++i) if (cnt[(unsigned char)s[i]] == 1) { ans = i; break; }
    cout << ans << '\\n';
}
"""

CPP["rotate-array"] = _CPP_STD_INCLUDES + """int main() {
    long long n, k; cin >> n >> k;
    vector<long long> a(n);
    for (auto& x : a) cin >> x;
    k %= n;
    rotate(a.begin(), a.begin() + (n - k), a.end());
    for (long long i = 0; i < n; ++i) cout << a[i] << (i + 1 < n ? ' ' : '\\n');
}
"""

CPP["count-inversions"] = _CPP_STD_INCLUDES + """long long merge_count(vector<long long>& a, int l, int r) {
    if (r - l <= 1) return 0;
    int m = (l + r) / 2;
    long long inv = merge_count(a, l, m) + merge_count(a, m, r);
    vector<long long> tmp; tmp.reserve(r - l);
    int i = l, j = m;
    while (i < m && j < r) {
        if (a[i] <= a[j]) tmp.push_back(a[i++]);
        else { tmp.push_back(a[j++]); inv += m - i; }
    }
    while (i < m) tmp.push_back(a[i++]);
    while (j < r) tmp.push_back(a[j++]);
    for (int k = 0; k < (int)tmp.size(); ++k) a[l + k] = tmp[k];
    return inv;
}
int main() {
    int n; cin >> n;
    vector<long long> a(n);
    for (auto& x : a) cin >> x;
    cout << merge_count(a, 0, n) << '\\n';
}
"""

_CPP_FLOAT_IO = """    ios_base::sync_with_stdio(false);
    cin.tie(nullptr);
    cout << setprecision(15);
"""


CPP["softmax"] = _CPP_STD_INCLUDES + """int main() {
""" + _CPP_FLOAT_IO + """    int n; cin >> n;
    vector<double> x(n);
    for (int i = 0; i < n; ++i) cin >> x[i];
    double m = x[0];
    for (int i = 1; i < n; ++i) m = max(m, x[i]);
    vector<double> e(n);
    double total = 0;
    for (int i = 0; i < n; ++i) { e[i] = exp(x[i] - m); total += e[i]; }
    for (int i = 0; i < n; ++i) cout << (e[i] / total) << (i + 1 < n ? ' ' : '\\n');
}
"""

CPP["relu-activation"] = _CPP_STD_INCLUDES + """int main() {
""" + _CPP_FLOAT_IO + """    int n; cin >> n;
    for (int i = 0; i < n; ++i) {
        double v; cin >> v;
        cout << (v > 0 ? v : 0.0) << (i + 1 < n ? ' ' : '\\n');
    }
}
"""

CPP["cosine-similarity"] = _CPP_STD_INCLUDES + """int main() {
""" + _CPP_FLOAT_IO + """    int n; cin >> n;
    vector<double> a(n), b(n);
    for (int i = 0; i < n; ++i) cin >> a[i];
    for (int i = 0; i < n; ++i) cin >> b[i];
    double dot = 0, na = 0, nb = 0;
    for (int i = 0; i < n; ++i) { dot += a[i]*b[i]; na += a[i]*a[i]; nb += b[i]*b[i]; }
    if (na == 0 || nb == 0) { cout << 0 << '\\n'; return 0; }
    cout << dot / (sqrt(na) * sqrt(nb)) << '\\n';
}
"""

CPP["mean-squared-error"] = _CPP_STD_INCLUDES + """int main() {
""" + _CPP_FLOAT_IO + """    int n; cin >> n;
    vector<double> yh(n), y(n);
    for (int i = 0; i < n; ++i) cin >> yh[i];
    for (int i = 0; i < n; ++i) cin >> y[i];
    double s = 0;
    for (int i = 0; i < n; ++i) { double d = yh[i] - y[i]; s += d*d; }
    cout << s / n << '\\n';
}
"""

CPP["binary-cross-entropy"] = _CPP_STD_INCLUDES + """int main() {
""" + _CPP_FLOAT_IO + """    int n; cin >> n;
    vector<double> p(n);
    vector<int> y(n);
    for (int i = 0; i < n; ++i) cin >> p[i];
    for (int i = 0; i < n; ++i) cin >> y[i];
    double s = 0;
    for (int i = 0; i < n; ++i) s += -(y[i] * log(p[i]) + (1 - y[i]) * log(1 - p[i]));
    cout << s / n << '\\n';
}
"""

CPP["accuracy-score"] = _CPP_STD_INCLUDES + """int main() {
""" + _CPP_FLOAT_IO + """    int n; cin >> n;
    vector<int> yt(n), yp(n);
    for (int i = 0; i < n; ++i) cin >> yt[i];
    for (int i = 0; i < n; ++i) cin >> yp[i];
    int correct = 0;
    for (int i = 0; i < n; ++i) if (yt[i] == yp[i]) correct++;
    cout << (double)correct / n << '\\n';
}
"""

CPP["matrix-vector-multiply"] = _CPP_STD_INCLUDES + """int main() {
""" + _CPP_FLOAT_IO + """    int m, n; cin >> m >> n;
    vector<vector<double>> A(m, vector<double>(n));
    for (int i = 0; i < m; ++i)
        for (int j = 0; j < n; ++j) cin >> A[i][j];
    vector<double> x(n);
    for (int j = 0; j < n; ++j) cin >> x[j];
    for (int i = 0; i < m; ++i) {
        double s = 0;
        for (int j = 0; j < n; ++j) s += A[i][j] * x[j];
        cout << s << (i + 1 < m ? ' ' : '\\n');
    }
}
"""

CPP["matmul"] = _CPP_STD_INCLUDES + """int main() {
""" + _CPP_FLOAT_IO + """    int m, k, n; cin >> m >> k >> n;
    vector<vector<double>> A(m, vector<double>(k)), B(k, vector<double>(n));
    for (int i = 0; i < m; ++i)
        for (int j = 0; j < k; ++j) cin >> A[i][j];
    for (int i = 0; i < k; ++i)
        for (int j = 0; j < n; ++j) cin >> B[i][j];
    for (int i = 0; i < m; ++i) {
        for (int j = 0; j < n; ++j) {
            double s = 0;
            for (int t = 0; t < k; ++t) s += A[i][t] * B[t][j];
            cout << s << (j + 1 < n ? ' ' : '\\n');
        }
    }
}
"""

CPP["linear-regression-1d"] = _CPP_STD_INCLUDES + """int main() {
""" + _CPP_FLOAT_IO + """    int n; cin >> n;
    vector<double> x(n), y(n);
    for (int i = 0; i < n; ++i) cin >> x[i];
    for (int i = 0; i < n; ++i) cin >> y[i];
    double mx = 0, my = 0;
    for (int i = 0; i < n; ++i) { mx += x[i]; my += y[i]; }
    mx /= n; my /= n;
    double num = 0, den = 0;
    for (int i = 0; i < n; ++i) { num += (x[i]-mx)*(y[i]-my); den += (x[i]-mx)*(x[i]-mx); }
    double m = num / den;
    double b = my - m * mx;
    cout << m << ' ' << b << '\\n';
}
"""

CPP["knn-classify"] = _CPP_STD_INCLUDES + """int main() {
""" + _CPP_FLOAT_IO + """    int n, d, k; cin >> n >> d >> k;
    vector<vector<double>> X(n, vector<double>(d));
    vector<int> lab(n);
    for (int i = 0; i < n; ++i) {
        for (int j = 0; j < d; ++j) cin >> X[i][j];
        cin >> lab[i];
    }
    vector<double> q(d);
    for (int j = 0; j < d; ++j) cin >> q[j];
    vector<tuple<double,int,int>> ds(n);
    for (int i = 0; i < n; ++i) {
        double s = 0;
        for (int j = 0; j < d; ++j) { double e = X[i][j]-q[j]; s += e*e; }
        ds[i] = make_tuple(s, i, lab[i]);
    }
    sort(ds.begin(), ds.end());
    map<int,int> counts;
    for (int i = 0; i < k; ++i) counts[get<2>(ds[i])]++;
    int best_lab = INT_MAX, best_c = 0;
    for (auto& [l, c] : counts) {
        if (c > best_c || (c == best_c && l < best_lab)) { best_c = c; best_lab = l; }
    }
    cout << best_lab << '\\n';
}
"""

CPP["kmeans-one-iter"] = _CPP_STD_INCLUDES + """int main() {
""" + _CPP_FLOAT_IO + """    int n, d, k; cin >> n >> d >> k;
    vector<vector<double>> P(n, vector<double>(d)), C(k, vector<double>(d));
    for (int i = 0; i < n; ++i) for (int j = 0; j < d; ++j) cin >> P[i][j];
    for (int i = 0; i < k; ++i) for (int j = 0; j < d; ++j) cin >> C[i][j];
    vector<int> assign(n);
    for (int i = 0; i < n; ++i) {
        int best = 0;
        double bestd = 0;
        for (int t = 0; t < d; ++t) { double e = P[i][t]-C[0][t]; bestd += e*e; }
        for (int j = 1; j < k; ++j) {
            double s = 0;
            for (int t = 0; t < d; ++t) { double e = P[i][t]-C[j][t]; s += e*e; }
            if (s < bestd) { bestd = s; best = j; }
        }
        assign[i] = best;
    }
    vector<vector<double>> newC = C;
    for (int j = 0; j < k; ++j) {
        vector<double> sum(d, 0.0);
        int cnt = 0;
        for (int i = 0; i < n; ++i) if (assign[i] == j) {
            for (int t = 0; t < d; ++t) sum[t] += P[i][t];
            cnt++;
        }
        if (cnt > 0) for (int t = 0; t < d; ++t) newC[j][t] = sum[t] / cnt;
    }
    for (int j = 0; j < k; ++j) {
        for (int t = 0; t < d; ++t) cout << newC[j][t] << (t + 1 < d ? ' ' : '\\n');
    }
}
"""

CPP["mlp-forward"] = _CPP_STD_INCLUDES + """int main() {
""" + _CPP_FLOAT_IO + """    int d, h, c; cin >> d >> h >> c;
    vector<vector<double>> W1(h, vector<double>(d));
    vector<double> b1(h);
    vector<vector<double>> W2(c, vector<double>(h));
    vector<double> b2(c), x(d);
    for (int i = 0; i < h; ++i) for (int j = 0; j < d; ++j) cin >> W1[i][j];
    for (int i = 0; i < h; ++i) cin >> b1[i];
    for (int i = 0; i < c; ++i) for (int j = 0; j < h; ++j) cin >> W2[i][j];
    for (int i = 0; i < c; ++i) cin >> b2[i];
    for (int i = 0; i < d; ++i) cin >> x[i];
    vector<double> hidden(h);
    for (int i = 0; i < h; ++i) {
        double s = b1[i];
        for (int j = 0; j < d; ++j) s += W1[i][j] * x[j];
        hidden[i] = s > 0 ? s : 0.0;
    }
    vector<double> out(c);
    for (int i = 0; i < c; ++i) {
        double s = b2[i];
        for (int j = 0; j < h; ++j) s += W2[i][j] * hidden[j];
        out[i] = s;
    }
    double m = out[0];
    for (int i = 1; i < c; ++i) m = max(m, out[i]);
    double total = 0;
    vector<double> e(c);
    for (int i = 0; i < c; ++i) { e[i] = exp(out[i] - m); total += e[i]; }
    for (int i = 0; i < c; ++i) cout << (e[i] / total) << (i + 1 < c ? ' ' : '\\n');
}
"""

CPP["scaled-dot-product-attention"] = _CPP_STD_INCLUDES + """int main() {
""" + _CPP_FLOAT_IO + """    int n, d; cin >> n >> d;
    vector<vector<double>> Q(n, vector<double>(d)), K(n, vector<double>(d)), V(n, vector<double>(d));
    for (int i = 0; i < n; ++i) for (int j = 0; j < d; ++j) cin >> Q[i][j];
    for (int i = 0; i < n; ++i) for (int j = 0; j < d; ++j) cin >> K[i][j];
    for (int i = 0; i < n; ++i) for (int j = 0; j < d; ++j) cin >> V[i][j];
    double scale = sqrt((double)d);
    vector<vector<double>> S(n, vector<double>(n));
    for (int i = 0; i < n; ++i)
        for (int j = 0; j < n; ++j) {
            double s = 0;
            for (int t = 0; t < d; ++t) s += Q[i][t] * K[j][t];
            S[i][j] = s / scale;
        }
    vector<vector<double>> A(n, vector<double>(n));
    for (int i = 0; i < n; ++i) {
        double m = S[i][0];
        for (int j = 1; j < n; ++j) m = max(m, S[i][j]);
        double total = 0;
        for (int j = 0; j < n; ++j) { A[i][j] = exp(S[i][j] - m); total += A[i][j]; }
        for (int j = 0; j < n; ++j) A[i][j] /= total;
    }
    for (int i = 0; i < n; ++i) {
        for (int t = 0; t < d; ++t) {
            double s = 0;
            for (int j = 0; j < n; ++j) s += A[i][j] * V[j][t];
            cout << s << (t + 1 < d ? ' ' : '\\n');
        }
    }
}
"""


CPP["valid-sudoku-row"] = _CPP_STD_INCLUDES + """int main() {
    int seen[10] = {0};
    int x;
    for (int i = 0; i < 9; ++i) {
        cin >> x;
        if (x == 0) continue;
        if (seen[x]) { cout << "NO\\n"; return 0; }
        seen[x] = 1;
    }
    cout << "YES\\n";
}
"""


# ---------------------------------------------------------------------------
# Java solutions.
# ---------------------------------------------------------------------------
JAVA = {}

def jtemplate(body: str) -> str:
    return f"""import java.util.*;
import java.io.*;

public class Main {{
    public static void main(String[] args) throws IOException {{
{body}
    }}
}}
"""

JAVA["sum-two-numbers"] = jtemplate("""        Scanner sc = new Scanner(System.in);
        long a = sc.nextLong(), b = sc.nextLong();
        System.out.println(a + b);""")

JAVA["reverse-string"] = jtemplate("""        BufferedReader br = new BufferedReader(new InputStreamReader(System.in));
        String s = br.readLine();
        if (s == null) s = "";
        System.out.println(new StringBuilder(s).reverse().toString());""")

JAVA["fizzbuzz"] = jtemplate("""        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        StringBuilder sb = new StringBuilder();
        for (int i = 1; i <= n; i++) {
            if (i % 15 == 0) sb.append("FizzBuzz");
            else if (i % 3 == 0) sb.append("Fizz");
            else if (i % 5 == 0) sb.append("Buzz");
            else sb.append(i);
            sb.append('\\n');
        }
        System.out.print(sb);""")

JAVA["two-sum-indices"] = jtemplate("""        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        long target = sc.nextLong();
        long[] a = new long[n];
        for (int i = 0; i < n; i++) a[i] = sc.nextLong();
        HashMap<Long, Integer> seen = new HashMap<>();
        for (int i = 0; i < n; i++) {
            Integer j = seen.get(target - a[i]);
            if (j != null) { System.out.println((j + 1) + " " + (i + 1)); return; }
            seen.putIfAbsent(a[i], i);
        }""")

JAVA["palindrome-check"] = jtemplate("""        BufferedReader br = new BufferedReader(new InputStreamReader(System.in));
        String s = br.readLine();
        if (s == null) s = "";
        String r = new StringBuilder(s).reverse().toString();
        System.out.println(s.equals(r) ? "YES" : "NO");""")

JAVA["max-in-array"] = jtemplate("""        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        long best = Long.MIN_VALUE;
        for (int i = 0; i < n; i++) best = Math.max(best, sc.nextLong());
        System.out.println(best);""")

JAVA["count-vowels"] = jtemplate("""        BufferedReader br = new BufferedReader(new InputStreamReader(System.in));
        String s = br.readLine();
        if (s == null) s = "";
        int cnt = 0;
        for (char c : s.toCharArray())
            if (c=='a'||c=='e'||c=='i'||c=='o'||c=='u') cnt++;
        System.out.println(cnt);""")

JAVA["gcd-two"] = jtemplate("""        Scanner sc = new Scanner(System.in);
        long a = sc.nextLong(), b = sc.nextLong();
        while (b != 0) { long t = a % b; a = b; b = t; }
        System.out.println(a);""")

JAVA["fibonacci-nth"] = jtemplate("""        final long MOD = 1_000_000_007L;
        Scanner sc = new Scanner(System.in);
        long n = sc.nextLong();
        long a = 0, b = 1;
        for (long i = 0; i < n; i++) { long c = (a + b) % MOD; a = b; b = c; }
        System.out.println(a);""")

JAVA["balanced-parens"] = jtemplate("""        BufferedReader br = new BufferedReader(new InputStreamReader(System.in));
        String s = br.readLine();
        if (s == null) s = "";
        Deque<Character> st = new ArrayDeque<>();
        boolean ok = true;
        for (char c : s.toCharArray()) {
            if (c=='('||c=='['||c=='{') st.push(c);
            else if (c==')'||c==']'||c=='}') {
                char want = c==')'?'(':c==']'?'[':'{';
                if (st.isEmpty() || st.pop() != want) { ok = false; break; }
            }
        }
        System.out.println(ok && st.isEmpty() ? "YES" : "NO");""")

JAVA["binary-search"] = jtemplate("""        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        long t = sc.nextLong();
        long[] a = new long[n];
        for (int i = 0; i < n; i++) a[i] = sc.nextLong();
        int lo = 0, hi = n - 1, ans = -1;
        while (lo <= hi) {
            int mid = (lo + hi) >>> 1;
            if (a[mid] == t) { ans = mid; hi = mid - 1; }
            else if (a[mid] < t) lo = mid + 1;
            else hi = mid - 1;
        }
        System.out.println(ans);""")

JAVA["array-reverse"] = jtemplate("""        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        long[] a = new long[n];
        for (int i = 0; i < n; i++) a[i] = sc.nextLong();
        StringBuilder sb = new StringBuilder();
        for (int i = n - 1; i >= 0; i--) { sb.append(a[i]); if (i > 0) sb.append(' '); }
        System.out.println(sb);""")

JAVA["prime-check"] = jtemplate("""        Scanner sc = new Scanner(System.in);
        long n = sc.nextLong();
        boolean prime;
        if (n < 2) prime = false;
        else if (n < 4) prime = true;
        else if (n % 2 == 0) prime = false;
        else {
            prime = true;
            for (long i = 3; i * i <= n; i += 2)
                if (n % i == 0) { prime = false; break; }
        }
        System.out.println(prime ? "YES" : "NO");""")

JAVA["count-distinct"] = jtemplate("""        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        HashSet<String> s = new HashSet<>();
        for (int i = 0; i < n; i++) s.add(sc.next());
        System.out.println(s.size());""")

JAVA["merge-sorted"] = jtemplate("""        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt(), m = sc.nextInt();
        long[] a = new long[n]; for (int i = 0; i < n; i++) a[i] = sc.nextLong();
        long[] b = new long[m]; for (int i = 0; i < m; i++) b[i] = sc.nextLong();
        StringBuilder sb = new StringBuilder();
        int i = 0, j = 0;
        while (i < n && j < m) { sb.append(a[i] <= b[j] ? a[i++] : b[j++]); sb.append(' '); }
        while (i < n) { sb.append(a[i++]); sb.append(' '); }
        while (j < m) { sb.append(b[j++]); sb.append(' '); }
        if (sb.length() > 0 && sb.charAt(sb.length() - 1) == ' ') sb.setLength(sb.length() - 1);
        System.out.println(sb);""")

JAVA["longest-subarray-sum"] = jtemplate("""        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        long best = sc.nextLong(), cur = best;
        for (int i = 1; i < n; i++) {
            long x = sc.nextLong();
            cur = Math.max(x, cur + x);
            best = Math.max(best, cur);
        }
        System.out.println(best);""")

JAVA["climb-stairs"] = jtemplate("""        final long MOD = 1_000_000_007L;
        Scanner sc = new Scanner(System.in);
        long n = sc.nextLong();
        long a = 1, b = 1;
        for (long i = 0; i < n; i++) { long c = (a + b) % MOD; a = b; b = c; }
        System.out.println(a);""")

JAVA["valid-anagram"] = jtemplate("""        BufferedReader br = new BufferedReader(new InputStreamReader(System.in));
        String a = br.readLine(); if (a == null) a = "";
        String b = br.readLine(); if (b == null) b = "";
        int[] ca = new int[256], cb = new int[256];
        for (char c : a.toCharArray()) ca[c]++;
        for (char c : b.toCharArray()) cb[c]++;
        System.out.println(Arrays.equals(ca, cb) ? "YES" : "NO");""")

JAVA["matrix-transpose"] = jtemplate("""        Scanner sc = new Scanner(System.in);
        int r = sc.nextInt(), c = sc.nextInt();
        long[][] g = new long[r][c];
        for (int i = 0; i < r; i++) for (int j = 0; j < c; j++) g[i][j] = sc.nextLong();
        StringBuilder sb = new StringBuilder();
        for (int j = 0; j < c; j++) {
            for (int i = 0; i < r; i++) { sb.append(g[i][j]); if (i + 1 < r) sb.append(' '); }
            sb.append('\\n');
        }
        System.out.print(sb);""")

JAVA["bfs-grid-shortest"] = jtemplate("""        Scanner sc = new Scanner(System.in);
        int r = sc.nextInt(), c = sc.nextInt();
        String[] g = new String[r];
        for (int i = 0; i < r; i++) g[i] = sc.next();
        if (g[0].charAt(0) == '#' || g[r-1].charAt(c-1) == '#') { System.out.println(-1); return; }
        int[][] dist = new int[r][c];
        for (int[] row : dist) Arrays.fill(row, -1);
        Deque<int[]> q = new ArrayDeque<>();
        q.add(new int[]{0, 0}); dist[0][0] = 1;
        int[] di = {1, -1, 0, 0}, dj = {0, 0, 1, -1};
        while (!q.isEmpty()) {
            int[] p = q.poll();
            for (int k = 0; k < 4; k++) {
                int ni = p[0] + di[k], nj = p[1] + dj[k];
                if (ni < 0 || ni >= r || nj < 0 || nj >= c) continue;
                if (g[ni].charAt(nj) == '#' || dist[ni][nj] != -1) continue;
                dist[ni][nj] = dist[p[0]][p[1]] + 1;
                q.add(new int[]{ni, nj});
            }
        }
        System.out.println(dist[r-1][c-1]);""")

JAVA["sort-and-median"] = jtemplate("""        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        long[] a = new long[n];
        for (int i = 0; i < n; i++) a[i] = sc.nextLong();
        Arrays.sort(a);
        if (n % 2 == 1) System.out.println(a[n / 2]);
        else {
            long total = a[n/2 - 1] + a[n/2];
            long med = (total >= 0 || total % 2 == 0) ? total / 2 : -((-total) / 2);
            System.out.println(med);
        }""")

JAVA["unique-char-first"] = jtemplate("""        BufferedReader br = new BufferedReader(new InputStreamReader(System.in));
        String s = br.readLine(); if (s == null) s = "";
        int[] cnt = new int[256];
        for (char c : s.toCharArray()) cnt[c]++;
        int ans = -1;
        for (int i = 0; i < s.length(); i++) if (cnt[s.charAt(i)] == 1) { ans = i; break; }
        System.out.println(ans);""")

JAVA["rotate-array"] = jtemplate("""        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        long k = sc.nextLong();
        long[] a = new long[n];
        for (int i = 0; i < n; i++) a[i] = sc.nextLong();
        int kk = (int)(k % n);
        long[] rot = new long[n];
        for (int i = 0; i < n; i++) rot[(i + kk) % n] = a[i];
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < n; i++) { sb.append(rot[i]); if (i + 1 < n) sb.append(' '); }
        System.out.println(sb);""")

JAVA["count-inversions"] = jtemplate("""        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        long[] a = new long[n];
        for (int i = 0; i < n; i++) a[i] = sc.nextLong();
        long[] tmp = new long[n];
        System.out.println(mergeCount(a, tmp, 0, n));
    }
    static long mergeCount(long[] a, long[] tmp, int l, int r) {
        if (r - l <= 1) return 0;
        int m = (l + r) / 2;
        long inv = mergeCount(a, tmp, l, m) + mergeCount(a, tmp, m, r);
        int i = l, j = m, k = l;
        while (i < m && j < r) {
            if (a[i] <= a[j]) tmp[k++] = a[i++];
            else { tmp[k++] = a[j++]; inv += m - i; }
        }
        while (i < m) tmp[k++] = a[i++];
        while (j < r) tmp[k++] = a[j++];
        for (int q = l; q < r; q++) a[q] = tmp[q];
        return inv;""")

JAVA["valid-sudoku-row"] = jtemplate("""        Scanner sc = new Scanner(System.in);
        boolean[] seen = new boolean[10];
        boolean dup = false;
        for (int i = 0; i < 9; i++) {
            int x = sc.nextInt();
            if (x == 0) continue;
            if (seen[x]) { dup = true; break; }
            seen[x] = true;
        }
        System.out.println(dup ? "NO" : "YES");""")


# ---- Java: ML / AI solutions ----------------------------------------------
# All numeric outputs use Double.toString which produces round-trip precision
# strings; the Rust runner compares with relative tolerance.

JAVA["softmax"] = jtemplate("""        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        double[] x = new double[n];
        for (int i = 0; i < n; i++) x[i] = sc.nextDouble();
        double m = x[0];
        for (int i = 1; i < n; i++) if (x[i] > m) m = x[i];
        double[] e = new double[n];
        double total = 0;
        for (int i = 0; i < n; i++) { e[i] = Math.exp(x[i] - m); total += e[i]; }
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < n; i++) {
            if (i > 0) sb.append(' ');
            sb.append(e[i] / total);
        }
        System.out.println(sb);""")

JAVA["relu-activation"] = jtemplate("""        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < n; i++) {
            double v = sc.nextDouble();
            if (i > 0) sb.append(' ');
            sb.append(Math.max(0.0, v));
        }
        System.out.println(sb);""")

JAVA["cosine-similarity"] = jtemplate("""        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        double[] a = new double[n], b = new double[n];
        for (int i = 0; i < n; i++) a[i] = sc.nextDouble();
        for (int i = 0; i < n; i++) b[i] = sc.nextDouble();
        double dot = 0, na = 0, nb = 0;
        for (int i = 0; i < n; i++) { dot += a[i]*b[i]; na += a[i]*a[i]; nb += b[i]*b[i]; }
        if (na == 0 || nb == 0) { System.out.println(0); return; }
        System.out.println(dot / (Math.sqrt(na) * Math.sqrt(nb)));""")

JAVA["mean-squared-error"] = jtemplate("""        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        double[] yh = new double[n], y = new double[n];
        for (int i = 0; i < n; i++) yh[i] = sc.nextDouble();
        for (int i = 0; i < n; i++) y[i] = sc.nextDouble();
        double s = 0;
        for (int i = 0; i < n; i++) { double d = yh[i] - y[i]; s += d*d; }
        System.out.println(s / n);""")

JAVA["binary-cross-entropy"] = jtemplate("""        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        double[] p = new double[n];
        int[] y = new int[n];
        for (int i = 0; i < n; i++) p[i] = sc.nextDouble();
        for (int i = 0; i < n; i++) y[i] = sc.nextInt();
        double s = 0;
        for (int i = 0; i < n; i++) s += -(y[i] * Math.log(p[i]) + (1 - y[i]) * Math.log(1 - p[i]));
        System.out.println(s / n);""")

JAVA["accuracy-score"] = jtemplate("""        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        int[] yt = new int[n], yp = new int[n];
        for (int i = 0; i < n; i++) yt[i] = sc.nextInt();
        for (int i = 0; i < n; i++) yp[i] = sc.nextInt();
        int correct = 0;
        for (int i = 0; i < n; i++) if (yt[i] == yp[i]) correct++;
        System.out.println((double) correct / n);""")

JAVA["matrix-vector-multiply"] = jtemplate("""        Scanner sc = new Scanner(System.in);
        int m = sc.nextInt(), n = sc.nextInt();
        double[][] A = new double[m][n];
        for (int i = 0; i < m; i++) for (int j = 0; j < n; j++) A[i][j] = sc.nextDouble();
        double[] x = new double[n];
        for (int j = 0; j < n; j++) x[j] = sc.nextDouble();
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < m; i++) {
            double s = 0;
            for (int j = 0; j < n; j++) s += A[i][j] * x[j];
            if (i > 0) sb.append(' ');
            sb.append(s);
        }
        System.out.println(sb);""")

JAVA["matmul"] = jtemplate("""        Scanner sc = new Scanner(System.in);
        int m = sc.nextInt(), k = sc.nextInt(), n = sc.nextInt();
        double[][] A = new double[m][k], B = new double[k][n];
        for (int i = 0; i < m; i++) for (int j = 0; j < k; j++) A[i][j] = sc.nextDouble();
        for (int i = 0; i < k; i++) for (int j = 0; j < n; j++) B[i][j] = sc.nextDouble();
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < m; i++) {
            for (int j = 0; j < n; j++) {
                double s = 0;
                for (int t = 0; t < k; t++) s += A[i][t] * B[t][j];
                if (j > 0) sb.append(' ');
                sb.append(s);
            }
            sb.append('\\n');
        }
        System.out.print(sb);""")

JAVA["linear-regression-1d"] = jtemplate("""        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt();
        double[] x = new double[n], y = new double[n];
        for (int i = 0; i < n; i++) x[i] = sc.nextDouble();
        for (int i = 0; i < n; i++) y[i] = sc.nextDouble();
        double mx = 0, my = 0;
        for (int i = 0; i < n; i++) { mx += x[i]; my += y[i]; }
        mx /= n; my /= n;
        double num = 0, den = 0;
        for (int i = 0; i < n; i++) { num += (x[i] - mx) * (y[i] - my); den += (x[i] - mx) * (x[i] - mx); }
        double m = num / den;
        double b = my - m * mx;
        System.out.println(m + " " + b);""")

JAVA["knn-classify"] = jtemplate("""        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt(), d = sc.nextInt(), k = sc.nextInt();
        double[][] X = new double[n][d];
        int[] lab = new int[n];
        for (int i = 0; i < n; i++) {
            for (int j = 0; j < d; j++) X[i][j] = sc.nextDouble();
            lab[i] = sc.nextInt();
        }
        double[] q = new double[d];
        for (int j = 0; j < d; j++) q[j] = sc.nextDouble();
        double[][] ds = new double[n][3]; // dist, insertion idx, label
        for (int i = 0; i < n; i++) {
            double s = 0;
            for (int j = 0; j < d; j++) { double e = X[i][j] - q[j]; s += e * e; }
            ds[i][0] = s; ds[i][1] = i; ds[i][2] = lab[i];
        }
        Arrays.sort(ds, (p, r) -> {
            if (p[0] != r[0]) return Double.compare(p[0], r[0]);
            return Double.compare(p[1], r[1]);
        });
        Map<Integer, Integer> counts = new TreeMap<>();
        for (int i = 0; i < k; i++) {
            int l = (int) ds[i][2];
            counts.merge(l, 1, Integer::sum);
        }
        int bestLab = Integer.MAX_VALUE, bestC = 0;
        for (Map.Entry<Integer, Integer> e : counts.entrySet()) {
            if (e.getValue() > bestC || (e.getValue() == bestC && e.getKey() < bestLab)) {
                bestC = e.getValue();
                bestLab = e.getKey();
            }
        }
        System.out.println(bestLab);""")

JAVA["kmeans-one-iter"] = jtemplate("""        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt(), d = sc.nextInt(), k = sc.nextInt();
        double[][] P = new double[n][d], C = new double[k][d];
        for (int i = 0; i < n; i++) for (int j = 0; j < d; j++) P[i][j] = sc.nextDouble();
        for (int i = 0; i < k; i++) for (int j = 0; j < d; j++) C[i][j] = sc.nextDouble();
        int[] assign = new int[n];
        for (int i = 0; i < n; i++) {
            int best = 0;
            double bestd = 0;
            for (int t = 0; t < d; t++) { double e = P[i][t] - C[0][t]; bestd += e * e; }
            for (int j = 1; j < k; j++) {
                double s = 0;
                for (int t = 0; t < d; t++) { double e = P[i][t] - C[j][t]; s += e * e; }
                if (s < bestd) { bestd = s; best = j; }
            }
            assign[i] = best;
        }
        double[][] newC = new double[k][d];
        int[] cnt = new int[k];
        for (int j = 0; j < k; j++) for (int t = 0; t < d; t++) newC[j][t] = C[j][t];
        double[][] sum = new double[k][d];
        for (int i = 0; i < n; i++) {
            int a = assign[i];
            for (int t = 0; t < d; t++) sum[a][t] += P[i][t];
            cnt[a]++;
        }
        for (int j = 0; j < k; j++) if (cnt[j] > 0)
            for (int t = 0; t < d; t++) newC[j][t] = sum[j][t] / cnt[j];
        StringBuilder sb = new StringBuilder();
        for (int j = 0; j < k; j++) {
            for (int t = 0; t < d; t++) {
                if (t > 0) sb.append(' ');
                sb.append(newC[j][t]);
            }
            sb.append('\\n');
        }
        System.out.print(sb);""")

JAVA["mlp-forward"] = jtemplate("""        Scanner sc = new Scanner(System.in);
        int d = sc.nextInt(), h = sc.nextInt(), c = sc.nextInt();
        double[][] W1 = new double[h][d];
        double[] b1 = new double[h];
        double[][] W2 = new double[c][h];
        double[] b2 = new double[c];
        double[] x = new double[d];
        for (int i = 0; i < h; i++) for (int j = 0; j < d; j++) W1[i][j] = sc.nextDouble();
        for (int i = 0; i < h; i++) b1[i] = sc.nextDouble();
        for (int i = 0; i < c; i++) for (int j = 0; j < h; j++) W2[i][j] = sc.nextDouble();
        for (int i = 0; i < c; i++) b2[i] = sc.nextDouble();
        for (int i = 0; i < d; i++) x[i] = sc.nextDouble();
        double[] hidden = new double[h];
        for (int i = 0; i < h; i++) {
            double s = b1[i];
            for (int j = 0; j < d; j++) s += W1[i][j] * x[j];
            hidden[i] = Math.max(0.0, s);
        }
        double[] out = new double[c];
        for (int i = 0; i < c; i++) {
            double s = b2[i];
            for (int j = 0; j < h; j++) s += W2[i][j] * hidden[j];
            out[i] = s;
        }
        double m = out[0];
        for (int i = 1; i < c; i++) if (out[i] > m) m = out[i];
        double total = 0;
        double[] e = new double[c];
        for (int i = 0; i < c; i++) { e[i] = Math.exp(out[i] - m); total += e[i]; }
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < c; i++) {
            if (i > 0) sb.append(' ');
            sb.append(e[i] / total);
        }
        System.out.println(sb);""")

JAVA["scaled-dot-product-attention"] = jtemplate("""        Scanner sc = new Scanner(System.in);
        int n = sc.nextInt(), d = sc.nextInt();
        double[][] Q = new double[n][d], K = new double[n][d], V = new double[n][d];
        for (int i = 0; i < n; i++) for (int j = 0; j < d; j++) Q[i][j] = sc.nextDouble();
        for (int i = 0; i < n; i++) for (int j = 0; j < d; j++) K[i][j] = sc.nextDouble();
        for (int i = 0; i < n; i++) for (int j = 0; j < d; j++) V[i][j] = sc.nextDouble();
        double scale = Math.sqrt(d);
        double[][] S = new double[n][n];
        for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) {
            double s = 0;
            for (int t = 0; t < d; t++) s += Q[i][t] * K[j][t];
            S[i][j] = s / scale;
        }
        double[][] A = new double[n][n];
        for (int i = 0; i < n; i++) {
            double m = S[i][0];
            for (int j = 1; j < n; j++) if (S[i][j] > m) m = S[i][j];
            double total = 0;
            for (int j = 0; j < n; j++) { A[i][j] = Math.exp(S[i][j] - m); total += A[i][j]; }
            for (int j = 0; j < n; j++) A[i][j] /= total;
        }
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < n; i++) {
            for (int t = 0; t < d; t++) {
                double s = 0;
                for (int j = 0; j < n; j++) s += A[i][j] * V[j][t];
                if (t > 0) sb.append(' ');
                sb.append(s);
            }
            sb.append('\\n');
        }
        System.out.print(sb);""")


# ---------------------------------------------------------------------------
# C solutions.
# ---------------------------------------------------------------------------
C = {}

C["sum-two-numbers"] = """#include <stdio.h>
int main(void) {
    long long a, b;
    scanf("%lld %lld", &a, &b);
    printf("%lld\\n", a + b);
}
"""

C["reverse-string"] = """#include <stdio.h>
#include <string.h>
int main(void) {
    static char buf[200005];
    if (!fgets(buf, sizeof buf, stdin)) return 0;
    int n = (int)strlen(buf);
    if (n && buf[n - 1] == '\\n') buf[--n] = 0;
    for (int i = n - 1; i >= 0; --i) putchar(buf[i]);
    putchar('\\n');
}
"""

C["fizzbuzz"] = """#include <stdio.h>
int main(void) {
    int n; scanf("%d", &n);
    for (int i = 1; i <= n; ++i) {
        if (i % 15 == 0) puts("FizzBuzz");
        else if (i % 3 == 0) puts("Fizz");
        else if (i % 5 == 0) puts("Buzz");
        else printf("%d\\n", i);
    }
}
"""

C["two-sum-indices"] = """#include <stdio.h>
#include <stdlib.h>
#include <string.h>
/* simple linear scan with sort-index would be O(n log n); for n<=1e5
   naive O(n^2) is ~10^10 worst case, too slow. Use hash table. */
typedef struct { long long key; int idx; int used; } Slot;
#define N 200003
static Slot H[N];
static void put(long long k, int i) {
    unsigned long long h = (unsigned long long)k * 2654435761u;
    int p = (int)(h % N);
    while (H[p].used && H[p].key != k) p = (p + 1) % N;
    if (!H[p].used) { H[p].key = k; H[p].idx = i; H[p].used = 1; }
}
static int get(long long k) {
    unsigned long long h = (unsigned long long)k * 2654435761u;
    int p = (int)(h % N);
    while (H[p].used) {
        if (H[p].key == k) return H[p].idx;
        p = (p + 1) % N;
    }
    return -1;
}
int main(void) {
    int n; long long target;
    scanf("%d %lld", &n, &target);
    for (int i = 0; i < n; ++i) {
        long long x; scanf("%lld", &x);
        int j = get(target - x);
        if (j >= 0) { printf("%d %d\\n", j + 1, i + 1); return 0; }
        if (get(x) < 0) put(x, i);
    }
    return 0;
}
"""

C["palindrome-check"] = """#include <stdio.h>
#include <string.h>
int main(void) {
    static char buf[200005];
    if (!fgets(buf, sizeof buf, stdin)) { puts("YES"); return 0; }
    int n = (int)strlen(buf);
    if (n && buf[n - 1] == '\\n') buf[--n] = 0;
    for (int i = 0, j = n - 1; i < j; ++i, --j)
        if (buf[i] != buf[j]) { puts("NO"); return 0; }
    puts("YES");
}
"""

C["max-in-array"] = """#include <stdio.h>
#include <limits.h>
int main(void) {
    int n; scanf("%d", &n);
    long long best = LLONG_MIN, x;
    for (int i = 0; i < n; ++i) { scanf("%lld", &x); if (x > best) best = x; }
    printf("%lld\\n", best);
}
"""

C["count-vowels"] = """#include <stdio.h>
#include <string.h>
int main(void) {
    static char buf[200005];
    if (!fgets(buf, sizeof buf, stdin)) { puts("0"); return 0; }
    int cnt = 0;
    for (int i = 0; buf[i] && buf[i] != '\\n'; ++i) {
        char c = buf[i];
        if (c=='a'||c=='e'||c=='i'||c=='o'||c=='u') ++cnt;
    }
    printf("%d\\n", cnt);
}
"""

C["gcd-two"] = """#include <stdio.h>
int main(void) {
    unsigned long long a, b;
    scanf("%llu %llu", &a, &b);
    while (b) { unsigned long long t = a % b; a = b; b = t; }
    printf("%llu\\n", a);
}
"""

C["fibonacci-nth"] = """#include <stdio.h>
int main(void) {
    const long long MOD = 1000000007;
    long long n; scanf("%lld", &n);
    long long a = 0, b = 1;
    for (long long i = 0; i < n; ++i) { long long c = (a + b) % MOD; a = b; b = c; }
    printf("%lld\\n", a);
}
"""

C["balanced-parens"] = """#include <stdio.h>
#include <string.h>
int main(void) {
    static char buf[200005];
    if (!fgets(buf, sizeof buf, stdin)) { puts("YES"); return 0; }
    int n = (int)strlen(buf);
    if (n && buf[n - 1] == '\\n') buf[--n] = 0;
    static char st[200005]; int sp = 0;
    for (int i = 0; i < n; ++i) {
        char c = buf[i];
        if (c=='('||c=='['||c=='{') st[sp++] = c;
        else if (c==')'||c==']'||c=='}') {
            char want = c==')'?'(':c==']'?'[':'{';
            if (!sp || st[--sp] != want) { puts("NO"); return 0; }
        }
    }
    puts(sp == 0 ? "YES" : "NO");
}
"""

C["binary-search"] = """#include <stdio.h>
#include <stdlib.h>
int main(void) {
    int n; long long t; scanf("%d %lld", &n, &t);
    long long *a = malloc(sizeof(long long) * n);
    for (int i = 0; i < n; ++i) scanf("%lld", &a[i]);
    int lo = 0, hi = n - 1, ans = -1;
    while (lo <= hi) {
        int mid = (lo + hi) / 2;
        if (a[mid] == t) { ans = mid; hi = mid - 1; }
        else if (a[mid] < t) lo = mid + 1;
        else hi = mid - 1;
    }
    printf("%d\\n", ans);
    free(a);
}
"""

C["array-reverse"] = """#include <stdio.h>
#include <stdlib.h>
int main(void) {
    int n; scanf("%d", &n);
    long long *a = malloc(sizeof(long long) * n);
    for (int i = 0; i < n; ++i) scanf("%lld", &a[i]);
    for (int i = n - 1; i >= 0; --i) {
        printf("%lld%c", a[i], i > 0 ? ' ' : '\\n');
    }
    free(a);
}
"""

C["prime-check"] = """#include <stdio.h>
int main(void) {
    long long n; scanf("%lld", &n);
    if (n < 2) { puts("NO"); return 0; }
    if (n < 4) { puts("YES"); return 0; }
    if (n % 2 == 0) { puts("NO"); return 0; }
    for (long long i = 3; i * i <= n; i += 2)
        if (n % i == 0) { puts("NO"); return 0; }
    puts("YES");
}
"""

C["count-distinct"] = """#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static int cmp(const void *a, const void *b) {
    return strcmp(*(const char**)a, *(const char**)b);
}
int main(void) {
    int n; scanf("%d", &n);
    char **arr = malloc(sizeof(char*) * n);
    for (int i = 0; i < n; ++i) { arr[i] = malloc(32); scanf("%31s", arr[i]); }
    qsort(arr, n, sizeof(char*), cmp);
    int distinct = n ? 1 : 0;
    for (int i = 1; i < n; ++i) if (strcmp(arr[i], arr[i-1]) != 0) ++distinct;
    printf("%d\\n", distinct);
    for (int i = 0; i < n; ++i) free(arr[i]);
    free(arr);
}
"""

C["merge-sorted"] = """#include <stdio.h>
#include <stdlib.h>
int main(void) {
    int n, m; scanf("%d %d", &n, &m);
    long long *a = malloc(sizeof(long long) * (n ? n : 1));
    long long *b = malloc(sizeof(long long) * (m ? m : 1));
    for (int i = 0; i < n; ++i) scanf("%lld", &a[i]);
    for (int i = 0; i < m; ++i) scanf("%lld", &b[i]);
    int i = 0, j = 0;
    int total = n + m, k = 0;
    while (i < n && j < m) {
        long long v = a[i] <= b[j] ? a[i++] : b[j++];
        printf("%lld%c", v, ++k < total ? ' ' : '\\n');
    }
    while (i < n) { printf("%lld%c", a[i++], ++k < total ? ' ' : '\\n'); }
    while (j < m) { printf("%lld%c", b[j++], ++k < total ? ' ' : '\\n'); }
    if (total == 0) putchar('\\n');
    free(a); free(b);
}
"""

C["longest-subarray-sum"] = """#include <stdio.h>
int main(void) {
    int n; scanf("%d", &n);
    long long best, cur, x;
    scanf("%lld", &x); best = cur = x;
    for (int i = 1; i < n; ++i) {
        scanf("%lld", &x);
        cur = (x > cur + x) ? x : cur + x;
        if (cur > best) best = cur;
    }
    printf("%lld\\n", best);
}
"""

C["climb-stairs"] = """#include <stdio.h>
int main(void) {
    const long long MOD = 1000000007;
    long long n; scanf("%lld", &n);
    long long a = 1, b = 1;
    for (long long i = 0; i < n; ++i) { long long c = (a + b) % MOD; a = b; b = c; }
    printf("%lld\\n", a);
}
"""

C["valid-anagram"] = """#include <stdio.h>
#include <string.h>
int main(void) {
    static char a[200005], b[200005];
    if (!fgets(a, sizeof a, stdin)) a[0] = 0;
    if (!fgets(b, sizeof b, stdin)) b[0] = 0;
    int la = (int)strlen(a); if (la && a[la-1]=='\\n') a[--la]=0;
    int lb = (int)strlen(b); if (lb && b[lb-1]=='\\n') b[--lb]=0;
    int ca[256] = {0}, cb[256] = {0};
    for (int i = 0; i < la; ++i) ca[(unsigned char)a[i]]++;
    for (int i = 0; i < lb; ++i) cb[(unsigned char)b[i]]++;
    for (int i = 0; i < 256; ++i) if (ca[i] != cb[i]) { puts("NO"); return 0; }
    puts("YES");
}
"""

C["matrix-transpose"] = """#include <stdio.h>
#include <stdlib.h>
int main(void) {
    int r, c; scanf("%d %d", &r, &c);
    long long *g = malloc(sizeof(long long) * r * c);
    for (int i = 0; i < r; ++i) for (int j = 0; j < c; ++j) scanf("%lld", &g[i*c+j]);
    for (int j = 0; j < c; ++j) {
        for (int i = 0; i < r; ++i) printf("%lld%c", g[i*c+j], i+1 < r ? ' ' : '\\n');
    }
    free(g);
}
"""

C["bfs-grid-shortest"] = """#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int main(void) {
    int r, c; scanf("%d %d", &r, &c);
    char **g = malloc(sizeof(char*) * r);
    for (int i = 0; i < r; ++i) { g[i] = malloc(c + 2); scanf("%s", g[i]); }
    if (g[0][0] == '#' || g[r-1][c-1] == '#') { puts("-1"); return 0; }
    int *dist = calloc(r * c, sizeof(int));
    for (int i = 0; i < r*c; ++i) dist[i] = -1;
    int *q = malloc(sizeof(int) * 2 * r * c);
    int head = 0, tail = 0;
    q[tail++] = 0; q[tail++] = 0; dist[0] = 1;
    int di[] = {1,-1,0,0}, dj[] = {0,0,1,-1};
    while (head < tail) {
        int i = q[head++], j = q[head++];
        for (int k = 0; k < 4; ++k) {
            int ni = i + di[k], nj = j + dj[k];
            if (ni<0||ni>=r||nj<0||nj>=c) continue;
            if (g[ni][nj] == '#' || dist[ni*c+nj] != -1) continue;
            dist[ni*c+nj] = dist[i*c+j] + 1;
            q[tail++] = ni; q[tail++] = nj;
        }
    }
    printf("%d\\n", dist[(r-1)*c + (c-1)]);
    for (int i = 0; i < r; ++i) free(g[i]);
    free(g); free(dist); free(q);
}
"""

C["sort-and-median"] = """#include <stdio.h>
#include <stdlib.h>
static int cmp(const void *a, const void *b) {
    long long x = *(const long long*)a, y = *(const long long*)b;
    return (x > y) - (x < y);
}
int main(void) {
    int n; scanf("%d", &n);
    long long *a = malloc(sizeof(long long) * n);
    for (int i = 0; i < n; ++i) scanf("%lld", &a[i]);
    qsort(a, n, sizeof(long long), cmp);
    if (n % 2 == 1) printf("%lld\\n", a[n/2]);
    else {
        long long total = a[n/2 - 1] + a[n/2];
        long long med = (total >= 0 || total % 2 == 0) ? total / 2 : -((-total) / 2);
        printf("%lld\\n", med);
    }
    free(a);
}
"""

C["unique-char-first"] = """#include <stdio.h>
#include <string.h>
int main(void) {
    static char s[200005];
    if (!fgets(s, sizeof s, stdin)) { puts("-1"); return 0; }
    int n = (int)strlen(s); if (n && s[n-1]=='\\n') s[--n] = 0;
    int cnt[256] = {0};
    for (int i = 0; i < n; ++i) cnt[(unsigned char)s[i]]++;
    for (int i = 0; i < n; ++i) if (cnt[(unsigned char)s[i]] == 1) { printf("%d\\n", i); return 0; }
    puts("-1");
}
"""

C["rotate-array"] = """#include <stdio.h>
#include <stdlib.h>
int main(void) {
    long long n, k; scanf("%lld %lld", &n, &k);
    long long *a = malloc(sizeof(long long) * n);
    for (long long i = 0; i < n; ++i) scanf("%lld", &a[i]);
    long long kk = k % n;
    long long *r = malloc(sizeof(long long) * n);
    for (long long i = 0; i < n; ++i) r[(i + kk) % n] = a[i];
    for (long long i = 0; i < n; ++i) printf("%lld%c", r[i], i+1<n?' ':'\\n');
    free(a); free(r);
}
"""

C["count-inversions"] = """#include <stdio.h>
#include <stdlib.h>
static long long inv_count;
static long long *tmp;
static void merge_count(long long *a, int l, int r) {
    if (r - l <= 1) return;
    int m = (l + r) / 2;
    merge_count(a, l, m); merge_count(a, m, r);
    int i = l, j = m, k = l;
    while (i < m && j < r) {
        if (a[i] <= a[j]) tmp[k++] = a[i++];
        else { tmp[k++] = a[j++]; inv_count += m - i; }
    }
    while (i < m) tmp[k++] = a[i++];
    while (j < r) tmp[k++] = a[j++];
    for (int q = l; q < r; ++q) a[q] = tmp[q];
}
int main(void) {
    int n; scanf("%d", &n);
    long long *a = malloc(sizeof(long long) * n);
    tmp = malloc(sizeof(long long) * n);
    for (int i = 0; i < n; ++i) scanf("%lld", &a[i]);
    merge_count(a, 0, n);
    printf("%lld\\n", inv_count);
    free(a); free(tmp);
}
"""

C["valid-sudoku-row"] = """#include <stdio.h>
int main(void) {
    int seen[10] = {0};
    for (int i = 0; i < 9; ++i) {
        int x; scanf("%d", &x);
        if (x == 0) continue;
        if (seen[x]) { puts("NO"); return 0; }
        seen[x] = 1;
    }
    puts("YES");
}
"""

# ---- C: ML / AI solutions -------------------------------------------------
# We use "%.17g" so doubles round-trip via decimal with enough digits for
# the tolerance-based judge in src-tauri/src/runner.rs to match.

C["softmax"] = """#include <stdio.h>
#include <stdlib.h>
#include <math.h>
int main(void) {
    int n; scanf("%d", &n);
    double *x = (double*)malloc(sizeof(double) * n);
    for (int i = 0; i < n; ++i) scanf("%lf", &x[i]);
    double m = x[0];
    for (int i = 1; i < n; ++i) if (x[i] > m) m = x[i];
    double total = 0;
    double *e = (double*)malloc(sizeof(double) * n);
    for (int i = 0; i < n; ++i) { e[i] = exp(x[i] - m); total += e[i]; }
    for (int i = 0; i < n; ++i) printf("%.17g%c", e[i]/total, i+1<n?' ':'\\n');
    free(x); free(e);
}
"""

C["relu-activation"] = """#include <stdio.h>
int main(void) {
    int n; scanf("%d", &n);
    for (int i = 0; i < n; ++i) {
        double v; scanf("%lf", &v);
        if (v < 0) v = 0;
        printf("%.17g%c", v, i+1<n?' ':'\\n');
    }
}
"""

C["cosine-similarity"] = """#include <stdio.h>
#include <stdlib.h>
#include <math.h>
int main(void) {
    int n; scanf("%d", &n);
    double *a = (double*)malloc(sizeof(double)*n), *b = (double*)malloc(sizeof(double)*n);
    for (int i = 0; i < n; ++i) scanf("%lf", &a[i]);
    for (int i = 0; i < n; ++i) scanf("%lf", &b[i]);
    double dot=0, na=0, nb=0;
    for (int i = 0; i < n; ++i) { dot += a[i]*b[i]; na += a[i]*a[i]; nb += b[i]*b[i]; }
    if (na == 0 || nb == 0) { puts("0"); free(a); free(b); return 0; }
    printf("%.17g\\n", dot / (sqrt(na) * sqrt(nb)));
    free(a); free(b);
}
"""

C["mean-squared-error"] = """#include <stdio.h>
#include <stdlib.h>
int main(void) {
    int n; scanf("%d", &n);
    double *yh = (double*)malloc(sizeof(double)*n), *y = (double*)malloc(sizeof(double)*n);
    for (int i = 0; i < n; ++i) scanf("%lf", &yh[i]);
    for (int i = 0; i < n; ++i) scanf("%lf", &y[i]);
    double s = 0;
    for (int i = 0; i < n; ++i) { double d = yh[i]-y[i]; s += d*d; }
    printf("%.17g\\n", s / n);
    free(yh); free(y);
}
"""

C["binary-cross-entropy"] = """#include <stdio.h>
#include <stdlib.h>
#include <math.h>
int main(void) {
    int n; scanf("%d", &n);
    double *p = (double*)malloc(sizeof(double)*n);
    int *y = (int*)malloc(sizeof(int)*n);
    for (int i = 0; i < n; ++i) scanf("%lf", &p[i]);
    for (int i = 0; i < n; ++i) scanf("%d", &y[i]);
    double s = 0;
    for (int i = 0; i < n; ++i) s += -(y[i] * log(p[i]) + (1 - y[i]) * log(1 - p[i]));
    printf("%.17g\\n", s / n);
    free(p); free(y);
}
"""

C["accuracy-score"] = """#include <stdio.h>
#include <stdlib.h>
int main(void) {
    int n; scanf("%d", &n);
    int *yt = (int*)malloc(sizeof(int)*n), *yp = (int*)malloc(sizeof(int)*n);
    for (int i = 0; i < n; ++i) scanf("%d", &yt[i]);
    for (int i = 0; i < n; ++i) scanf("%d", &yp[i]);
    int correct = 0;
    for (int i = 0; i < n; ++i) if (yt[i] == yp[i]) correct++;
    printf("%.17g\\n", (double)correct / n);
    free(yt); free(yp);
}
"""

C["matrix-vector-multiply"] = """#include <stdio.h>
#include <stdlib.h>
int main(void) {
    int m, n; scanf("%d %d", &m, &n);
    double **A = (double**)malloc(sizeof(double*) * m);
    for (int i = 0; i < m; ++i) {
        A[i] = (double*)malloc(sizeof(double) * n);
        for (int j = 0; j < n; ++j) scanf("%lf", &A[i][j]);
    }
    double *x = (double*)malloc(sizeof(double) * n);
    for (int j = 0; j < n; ++j) scanf("%lf", &x[j]);
    for (int i = 0; i < m; ++i) {
        double s = 0;
        for (int j = 0; j < n; ++j) s += A[i][j] * x[j];
        printf("%.17g%c", s, i+1<m?' ':'\\n');
    }
    for (int i = 0; i < m; ++i) free(A[i]);
    free(A); free(x);
}
"""

C["matmul"] = """#include <stdio.h>
#include <stdlib.h>
int main(void) {
    int m, k, n; scanf("%d %d %d", &m, &k, &n);
    double **A = (double**)malloc(sizeof(double*) * m);
    for (int i = 0; i < m; ++i) {
        A[i] = (double*)malloc(sizeof(double) * k);
        for (int j = 0; j < k; ++j) scanf("%lf", &A[i][j]);
    }
    double **B = (double**)malloc(sizeof(double*) * k);
    for (int i = 0; i < k; ++i) {
        B[i] = (double*)malloc(sizeof(double) * n);
        for (int j = 0; j < n; ++j) scanf("%lf", &B[i][j]);
    }
    for (int i = 0; i < m; ++i) {
        for (int j = 0; j < n; ++j) {
            double s = 0;
            for (int t = 0; t < k; ++t) s += A[i][t] * B[t][j];
            printf("%.17g%c", s, j+1<n?' ':'\\n');
        }
    }
    for (int i = 0; i < m; ++i) free(A[i]);
    for (int i = 0; i < k; ++i) free(B[i]);
    free(A); free(B);
}
"""

C["linear-regression-1d"] = """#include <stdio.h>
#include <stdlib.h>
int main(void) {
    int n; scanf("%d", &n);
    double *x = (double*)malloc(sizeof(double)*n), *y = (double*)malloc(sizeof(double)*n);
    for (int i = 0; i < n; ++i) scanf("%lf", &x[i]);
    for (int i = 0; i < n; ++i) scanf("%lf", &y[i]);
    double mx=0, my=0;
    for (int i = 0; i < n; ++i) { mx += x[i]; my += y[i]; }
    mx /= n; my /= n;
    double num=0, den=0;
    for (int i = 0; i < n; ++i) {
        double dx = x[i]-mx;
        num += dx * (y[i]-my);
        den += dx * dx;
    }
    double m = num / den;
    double b = my - m * mx;
    printf("%.17g %.17g\\n", m, b);
    free(x); free(y);
}
"""

C["knn-classify"] = """#include <stdio.h>
#include <stdlib.h>
typedef struct { double dist; int idx; int label; } Pt;
static int cmp_pt(const void *a, const void *b) {
    const Pt *pa = (const Pt*)a, *pb = (const Pt*)b;
    if (pa->dist < pb->dist) return -1;
    if (pa->dist > pb->dist) return 1;
    return pa->idx - pb->idx;
}
int main(void) {
    int n, d, k; scanf("%d %d %d", &n, &d, &k);
    double **X = (double**)malloc(sizeof(double*) * n);
    int *lab = (int*)malloc(sizeof(int) * n);
    for (int i = 0; i < n; ++i) {
        X[i] = (double*)malloc(sizeof(double) * d);
        for (int j = 0; j < d; ++j) scanf("%lf", &X[i][j]);
        scanf("%d", &lab[i]);
    }
    double *q = (double*)malloc(sizeof(double) * d);
    for (int j = 0; j < d; ++j) scanf("%lf", &q[j]);
    Pt *pts = (Pt*)malloc(sizeof(Pt) * n);
    for (int i = 0; i < n; ++i) {
        double s = 0;
        for (int j = 0; j < d; ++j) { double e = X[i][j]-q[j]; s += e*e; }
        pts[i].dist = s; pts[i].idx = i; pts[i].label = lab[i];
    }
    qsort(pts, n, sizeof(Pt), cmp_pt);
    int counts[1024] = {0};
    int max_label = 0;
    for (int i = 0; i < k; ++i) {
        counts[pts[i].label]++;
        if (pts[i].label > max_label) max_label = pts[i].label;
    }
    int best_lab = -1, best_c = 0;
    for (int l = 0; l <= max_label; ++l) {
        if (counts[l] > best_c) { best_c = counts[l]; best_lab = l; }
    }
    printf("%d\\n", best_lab);
    for (int i = 0; i < n; ++i) free(X[i]);
    free(X); free(lab); free(q); free(pts);
}
"""

C["kmeans-one-iter"] = """#include <stdio.h>
#include <stdlib.h>
int main(void) {
    int n, d, k; scanf("%d %d %d", &n, &d, &k);
    double **P = (double**)malloc(sizeof(double*) * n);
    for (int i = 0; i < n; ++i) {
        P[i] = (double*)malloc(sizeof(double) * d);
        for (int j = 0; j < d; ++j) scanf("%lf", &P[i][j]);
    }
    double **C = (double**)malloc(sizeof(double*) * k);
    for (int i = 0; i < k; ++i) {
        C[i] = (double*)malloc(sizeof(double) * d);
        for (int j = 0; j < d; ++j) scanf("%lf", &C[i][j]);
    }
    int *assign = (int*)malloc(sizeof(int) * n);
    for (int i = 0; i < n; ++i) {
        int best = 0;
        double bestd = 0;
        for (int t = 0; t < d; ++t) { double e = P[i][t]-C[0][t]; bestd += e*e; }
        for (int j = 1; j < k; ++j) {
            double s = 0;
            for (int t = 0; t < d; ++t) { double e = P[i][t]-C[j][t]; s += e*e; }
            if (s < bestd) { bestd = s; best = j; }
        }
        assign[i] = best;
    }
    double **sum = (double**)malloc(sizeof(double*) * k);
    int *cnt = (int*)calloc(k, sizeof(int));
    for (int j = 0; j < k; ++j) sum[j] = (double*)calloc(d, sizeof(double));
    for (int i = 0; i < n; ++i) {
        int a = assign[i];
        for (int t = 0; t < d; ++t) sum[a][t] += P[i][t];
        cnt[a]++;
    }
    for (int j = 0; j < k; ++j) {
        for (int t = 0; t < d; ++t) {
            double v = cnt[j] > 0 ? sum[j][t] / cnt[j] : C[j][t];
            printf("%.17g%c", v, t+1<d?' ':'\\n');
        }
    }
    for (int i = 0; i < n; ++i) free(P[i]);
    for (int i = 0; i < k; ++i) { free(C[i]); free(sum[i]); }
    free(P); free(C); free(sum); free(cnt); free(assign);
}
"""

C["mlp-forward"] = """#include <stdio.h>
#include <stdlib.h>
#include <math.h>
int main(void) {
    int d, h, c; scanf("%d %d %d", &d, &h, &c);
    double **W1 = (double**)malloc(sizeof(double*) * h);
    for (int i = 0; i < h; ++i) {
        W1[i] = (double*)malloc(sizeof(double) * d);
        for (int j = 0; j < d; ++j) scanf("%lf", &W1[i][j]);
    }
    double *b1 = (double*)malloc(sizeof(double) * h);
    for (int i = 0; i < h; ++i) scanf("%lf", &b1[i]);
    double **W2 = (double**)malloc(sizeof(double*) * c);
    for (int i = 0; i < c; ++i) {
        W2[i] = (double*)malloc(sizeof(double) * h);
        for (int j = 0; j < h; ++j) scanf("%lf", &W2[i][j]);
    }
    double *b2 = (double*)malloc(sizeof(double) * c);
    for (int i = 0; i < c; ++i) scanf("%lf", &b2[i]);
    double *x = (double*)malloc(sizeof(double) * d);
    for (int i = 0; i < d; ++i) scanf("%lf", &x[i]);
    double *hidden = (double*)malloc(sizeof(double) * h);
    for (int i = 0; i < h; ++i) {
        double s = b1[i];
        for (int j = 0; j < d; ++j) s += W1[i][j] * x[j];
        hidden[i] = s > 0 ? s : 0;
    }
    double *out = (double*)malloc(sizeof(double) * c);
    for (int i = 0; i < c; ++i) {
        double s = b2[i];
        for (int j = 0; j < h; ++j) s += W2[i][j] * hidden[j];
        out[i] = s;
    }
    double m = out[0];
    for (int i = 1; i < c; ++i) if (out[i] > m) m = out[i];
    double total = 0;
    double *e = (double*)malloc(sizeof(double) * c);
    for (int i = 0; i < c; ++i) { e[i] = exp(out[i] - m); total += e[i]; }
    for (int i = 0; i < c; ++i) printf("%.17g%c", e[i]/total, i+1<c?' ':'\\n');
    for (int i = 0; i < h; ++i) free(W1[i]);
    for (int i = 0; i < c; ++i) free(W2[i]);
    free(W1); free(b1); free(W2); free(b2); free(x); free(hidden); free(out); free(e);
}
"""

C["scaled-dot-product-attention"] = """#include <stdio.h>
#include <stdlib.h>
#include <math.h>
int main(void) {
    int n, d; scanf("%d %d", &n, &d);
    double **Q = (double**)malloc(sizeof(double*) * n);
    double **K = (double**)malloc(sizeof(double*) * n);
    double **V = (double**)malloc(sizeof(double*) * n);
    for (int i = 0; i < n; ++i) {
        Q[i] = (double*)malloc(sizeof(double) * d);
        for (int j = 0; j < d; ++j) scanf("%lf", &Q[i][j]);
    }
    for (int i = 0; i < n; ++i) {
        K[i] = (double*)malloc(sizeof(double) * d);
        for (int j = 0; j < d; ++j) scanf("%lf", &K[i][j]);
    }
    for (int i = 0; i < n; ++i) {
        V[i] = (double*)malloc(sizeof(double) * d);
        for (int j = 0; j < d; ++j) scanf("%lf", &V[i][j]);
    }
    double scale = sqrt((double)d);
    double **S = (double**)malloc(sizeof(double*) * n);
    for (int i = 0; i < n; ++i) {
        S[i] = (double*)malloc(sizeof(double) * n);
        for (int j = 0; j < n; ++j) {
            double s = 0;
            for (int t = 0; t < d; ++t) s += Q[i][t] * K[j][t];
            S[i][j] = s / scale;
        }
    }
    double **A = (double**)malloc(sizeof(double*) * n);
    for (int i = 0; i < n; ++i) {
        A[i] = (double*)malloc(sizeof(double) * n);
        double m = S[i][0];
        for (int j = 1; j < n; ++j) if (S[i][j] > m) m = S[i][j];
        double total = 0;
        for (int j = 0; j < n; ++j) { A[i][j] = exp(S[i][j] - m); total += A[i][j]; }
        for (int j = 0; j < n; ++j) A[i][j] /= total;
    }
    for (int i = 0; i < n; ++i) {
        for (int t = 0; t < d; ++t) {
            double s = 0;
            for (int j = 0; j < n; ++j) s += A[i][j] * V[j][t];
            printf("%.17g%c", s, t+1<d?' ':'\\n');
        }
    }
    for (int i = 0; i < n; ++i) { free(Q[i]); free(K[i]); free(V[i]); free(S[i]); free(A[i]); }
    free(Q); free(K); free(V); free(S); free(A);
}
"""


def _outputs_match(actual: str, expected: str) -> bool:
    """Mirror of the Rust runner's comparison in src-tauri/src/runner.rs.

    Try exact line/whitespace-normalized match first; if that fails AND both
    sides tokenize into the same number of float-parseable tokens, accept
    with absolute tol 1e-6 or relative tol 1e-4 (whichever is larger).
    """
    def norm(s: str) -> str:
        return "\n".join(l.rstrip() for l in s.splitlines()).rstrip()

    a, e = norm(actual), norm(expected)
    if a == e:
        return True
    at, et = a.split(), e.split()
    if not at or len(at) != len(et):
        return False
    ABS, REL = 1e-6, 1e-4
    try:
        af = [float(t) for t in at]
        ef = [float(t) for t in et]
    except ValueError:
        return False
    for av, ev in zip(af, ef):
        tol = max(ABS, REL * max(abs(av), abs(ev)))
        if abs(av - ev) > tol:
            return False
    return True


def _verify_language(label: str, sources: dict[str, str],
                     build_and_run,  # (slug, src, workdir) -> (cmd_to_run, workdir)
                     timeout_sec: int = 30) -> bool:
    """Generic verifier: iterate problems, compile once per problem, run all cases.

    `build_and_run(slug, src, workdir)` must write/compile the source and
    return a tuple `(cmd_list, cwd)` that subprocess.run will use to invoke
    the compiled program. Returns False on first failure.
    """
    import subprocess, tempfile

    tests_data = json.loads(Path("src-tauri/src/builtin_tests.json").read_text())
    all_ok = True
    for slug, src in sources.items():
        if slug not in tests_data:
            print(f"  SKIP {label} {slug}: no tests", file=sys.stderr)
            continue
        cases = tests_data[slug]
        with tempfile.TemporaryDirectory() as work:
            try:
                cmd, cwd = build_and_run(slug, src, Path(work))
            except Exception as ex:
                print(f"  FAIL {label} {slug}: compile error: {ex}", file=sys.stderr)
                all_ok = False
                continue
            ok = True
            for i, c in enumerate(cases):
                try:
                    r = subprocess.run(
                        cmd, cwd=cwd, input=c["input"],
                        capture_output=True, text=True, timeout=timeout_sec,
                    )
                except subprocess.TimeoutExpired:
                    print(f"  FAIL {label} {slug}[{i}]: timeout", file=sys.stderr)
                    ok = False
                    all_ok = False
                    break
                if r.returncode != 0:
                    print(
                        f"  FAIL {label} {slug}[{i}]: non-zero exit\n    stderr={r.stderr!r}",
                        file=sys.stderr,
                    )
                    ok = False
                    all_ok = False
                    break
                if not _outputs_match(r.stdout, c["expected_output"]):
                    print(
                        f"  FAIL {label} {slug}[{i}]:\n    input   = {c['input']!r}\n"
                        f"    expected= {c['expected_output']!r}\n"
                        f"    actual  = {r.stdout!r}",
                        file=sys.stderr,
                    )
                    ok = False
                    all_ok = False
                    break
            print(f"  {'OK' if ok else 'FAIL'}: {label} {slug}")
    return all_ok


def verify_python_solutions() -> bool:
    def build(slug, src, workdir):
        p = workdir / "sol.py"
        p.write_text(src)
        return ([sys.executable, str(p)], workdir)
    return _verify_language("py", PY, build)


def verify_cpp_solutions() -> bool:
    import subprocess, shutil
    cxx = shutil.which("g++") or shutil.which("clang++") or shutil.which("c++")
    if not cxx:
        print("  SKIP cpp: no C++ compiler on PATH", file=sys.stderr)
        return True

    def build(slug, src, workdir):
        srcp = workdir / "sol.cpp"
        srcp.write_text(src)
        binp = workdir / "sol"
        r = subprocess.run(
            [cxx, "-O2", "-std=c++17", str(srcp), "-o", str(binp)],
            capture_output=True, text=True,
        )
        if r.returncode != 0:
            raise RuntimeError(r.stderr)
        return ([str(binp)], workdir)
    return _verify_language("cpp", CPP, build)


def verify_java_solutions() -> bool:
    import subprocess, shutil
    javac = shutil.which("javac")
    java = shutil.which("java")
    if not javac or not java:
        print("  SKIP java: JDK not on PATH", file=sys.stderr)
        return True

    def build(slug, src, workdir):
        srcp = workdir / "Main.java"
        srcp.write_text(src)
        r = subprocess.run(
            [javac, str(srcp)], cwd=workdir,
            capture_output=True, text=True,
        )
        if r.returncode != 0:
            raise RuntimeError(r.stderr)
        return ([java, "-cp", ".", "Main"], workdir)
    return _verify_language("java", JAVA, build)


def verify_c_solutions() -> bool:
    import subprocess, shutil
    cc = shutil.which("gcc") or shutil.which("clang") or shutil.which("cc")
    if not cc:
        print("  SKIP c: no C compiler on PATH", file=sys.stderr)
        return True

    def build(slug, src, workdir):
        srcp = workdir / "sol.c"
        srcp.write_text(src)
        binp = workdir / "sol"
        r = subprocess.run(
            [cc, "-O2", "-std=c11", str(srcp), "-o", str(binp), "-lm"],
            capture_output=True, text=True,
        )
        if r.returncode != 0:
            raise RuntimeError(r.stderr)
        return ([str(binp)], workdir)
    return _verify_language("c", C, build)


def main() -> int:
    missing = set(TEST_PROBLEMS.keys()) - set(PY.keys())
    if missing:
        print(f"Missing Python solutions for: {sorted(missing)}", file=sys.stderr)
        return 1

    flags = set(sys.argv[1:])
    skip_compiled = "--py-only" in flags

    print("Verifying Python solutions...")
    if not verify_python_solutions():
        print("Python solution verification FAILED; aborting.", file=sys.stderr)
        return 1
    print("All Python solutions pass.")

    if not skip_compiled:
        print("Verifying C++ solutions...")
        if not verify_cpp_solutions():
            return 1
        print("Verifying Java solutions...")
        if not verify_java_solutions():
            return 1
        print("Verifying C solutions...")
        if not verify_c_solutions():
            return 1
        print("All compiled-language solutions pass.")

    out = {}
    for slug in TEST_PROBLEMS.keys():
        out[slug] = {
            "python": PY.get(slug, ""),
            "cpp": CPP.get(slug, ""),
            "c": C.get(slug, ""),
            "java": JAVA.get(slug, ""),
        }

    dest = Path("src-tauri/src/builtin_solutions.json")
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=2))
    totals = {
        "python": sum(1 for v in out.values() if v["python"]),
        "cpp": sum(1 for v in out.values() if v["cpp"]),
        "c": sum(1 for v in out.values() if v["c"]),
        "java": sum(1 for v in out.values() if v["java"]),
    }
    print(f"Wrote solutions for {len(out)} problems -> {dest}")
    print(f"  coverage: {totals}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
