# codeoff

A fully offline LeetCode-style practice app for Mac and Windows. Fly for ten hours, grind DP problems, no wifi.

Built with **Tauri 2 + React + TypeScript** on the frontend and **Rust + SQLite** on the backend. Uses the Monaco editor (the one VS Code uses) bundled locally — no CDN, no network.

## Why not LeetCode's actual problems?

LeetCode's Terms of Service prohibit scraping and their problem statements are copyrighted. This project ships **legally clean** content:

- **25 hand-written interview-style problems** baked into the app (MIT licensed, ours) with **22 rigorously-generated test cases each** (550 total).
- **1,000 Codeforces problems** with their sample test cases, pulled from the public API and problem pages with attribution preserved. Statements are served publicly by Codeforces and individual problem attribution is embedded in every record.

Total: **~1,025 problems available offline**, no network required after install. All problem data is embedded in the binary at build time via `include_str!`.

### About Codeforces test cases

Codeforces only publishes 1-2 *sample* test cases per problem on the public problem page; the complete hidden test data stays on their judge server. So for CF problems you get the samples only — enough to sanity-check your code, but not a full judge. The 25 built-in problems have the full 22-case suites.

If you want more exhaustive testing on a CF problem, you can add your own test cases through the importer format, or use the "Run on custom input" feature (wip).

## Features

- **Problem browser** with search, difficulty filter, topic tags, and solve-status indicators.
- **Monaco code editor** bundled locally (no CDN) with VS Code keybindings.
- **Four languages** out of the box: **Python, C, C++, Java** (easy to add more in `runner.rs`).
- **Real code execution** against real test cases, with stdout/stderr capture, time limits, and verdicts: Accepted / Wrong Answer / Time Limit Exceeded / Runtime Error / Compile Error.
- **Draft auto-save** per problem per language.
- **Submission history** per problem.
- **Toolchain detection** — top bar shows which compilers are available on your system.
- **Keyboard shortcuts:** `⌘↵` run samples, `⌘⇧↵` submit (all tests).

## Requirements

At least one compiler/interpreter installed locally for each language you want to use:

| Language | What's needed |
|---|---|
| **Python** | `python3` on `$PATH` (macOS: preinstalled; Windows: [python.org installer](https://www.python.org/downloads/)) |
| **C** | `gcc` or `clang` (macOS: `xcode-select --install`; Windows: [MSYS2/MinGW](https://www.msys2.org/)) |
| **C++** | `g++` or `clang++` (same installers as C) |
| **Java** | `javac` + `java` on `$PATH` ([Temurin JDK](https://adoptium.net/)) |

The top bar shows green/red badges so you know what's working.

For the **fully self-contained** experience (zero setup, works on a fresh laptop), see the **Bundled runtimes** roadmap section below — not shipped yet but planned.

## Development setup

```bash
git clone https://github.com/YOU/codeoff
cd codeoff
npm install
npm run tauri dev
```

First launch seeds the SQLite database with the built-in problems. Data is stored in your OS app data dir:
- macOS: `~/Library/Application Support/com.codeoff.app/codeoff.db`
- Windows: `%APPDATA%\com.codeoff.app\codeoff.db`

## Adding more problems

### One-time online fetch

```bash
# Pull 500 problems from Codeforces (takes ~5-10 min, respect their servers):
python3 tools/import_problems.py --source codeforces --count 500 --out problems_bundle.json

# Or Project Euler (first 100):
python3 tools/import_problems.py --source projecteuler --out pe_bundle.json

# Or Kattis open (go easy, they rate-limit):
python3 tools/import_problems.py --source kattis --count 200 --out kattis_bundle.json

# Or everything:
python3 tools/import_problems.py --source all --count 1000 --out mega_bundle.json
```

This produces a JSON file with problems, test cases, and attribution metadata.

### Import into the app

From the Tauri DevTools console (or wire up a UI button), run:

```js
await window.__TAURI__.core.invoke("import_bundle", {
  path: "/absolute/path/to/problems_bundle.json"
});
```

(A proper "Import problems…" menu is on the roadmap.)

## Project layout

```
codeoff/
├── src/                        # React frontend
│   ├── App.tsx                 # main app: list + problem view + editor + results
│   ├── api.ts                  # Tauri invoke wrappers
│   ├── types.ts                # shared TS types
│   ├── monaco-setup.ts         # local Monaco bundling (no CDN)
│   └── App.css                 # dark theme styles
│
├── src-tauri/src/              # Rust backend
│   ├── lib.rs                  # Tauri bootstrap, command registration
│   ├── db.rs                   # SQLite schema + queries
│   ├── seed.rs                 # hand-written starter problems
│   ├── runner.rs               # code compilation + execution sandbox
│   ├── importer.rs             # JSON bundle -> SQLite
│   └── commands.rs             # #[tauri::command] endpoints
│
├── tools/
│   └── import_problems.py      # fetches problems from legal sources
│
└── README.md
```

## Runner sandbox — current state & caveats

The current runner:
- Writes source to a temp workdir under `app_cache_dir`.
- Compiles (for C/C++/Java) via the system toolchain.
- Executes the program with stdin piped in, stdout captured, killed hard at the time limit.
- Compares normalized stdout (trailing whitespace stripped per line) to expected output.

What it does **not** do yet:
- **Seccomp / AppArmor / job objects.** User code runs with your user's privileges. Don't paste code you don't trust.
- **Memory limits.** `memory_limit_mb` is stored but not enforced.
- **Rich output diff.** Just a normalized string compare.

Roadmap for hardening: run each test in a child process group, enforce RLIMIT_CPU/RSS on Unix and Job Objects on Windows, optionally offload untrusted code to Wasmer/WASI.

## Roadmap

- [ ] "Import problems…" menu with native file picker
- [ ] Bundled portable Python + TCC + JDK so zero-setup offline works on Windows
- [ ] Contest mode (timer, hidden verdicts)
- [ ] Custom test input box
- [ ] Solution notes / editorial storage per problem
- [ ] Topic-based progress tracker / spaced repetition
- [ ] Syntax-aware diff for Wrong Answer
- [ ] Enforced memory/CPU sandbox
- [ ] More languages: JavaScript/Node, Go, Rust, Kotlin
- [ ] Export / import progress across devices via encrypted file

## License

The application code: MIT.
The built-in problems in `src-tauri/src/seed.rs`: MIT.
Imported problems: **retain the license and attribution of their source** — see the `source`, `source_url`, `license` fields on each imported problem. Do not redistribute imported bundles without preserving attribution.
