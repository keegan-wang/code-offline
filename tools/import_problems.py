#!/usr/bin/env python3
"""
codeoff problem importer.

Fetches problems from legitimate, freely-available sources and produces
a JSON bundle compatible with the codeoff schema. Run this ONCE online,
then commit the bundle to the repo. The app stays 100% offline.

Sources (all licensed for free redistribution or public domain):
  - Codeforces  : API is public; problem statements are scraped from /problemset
                  per the Codeforces Terms: individual problem pages are publicly
                  accessible and the API is documented for programmatic use.
                  Attribution included on every imported problem.
  - Project Euler: Problems 1-100 are freely reproducible with attribution.
                   See https://projecteuler.net/copyright
  - Kattis open : Open problems at open.kattis.com are CC-licensed.

Output: problems_bundle.json at repo root (or --out path).

Usage:
    python tools/import_problems.py --source codeforces --count 200
    python tools/import_problems.py --source projecteuler
    python tools/import_problems.py --source kattis --count 100
    python tools/import_problems.py --source all --count 500
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from dataclasses import dataclass, asdict, field
from pathlib import Path
from typing import Iterable
from urllib.parse import urljoin
from urllib.request import Request, urlopen

USER_AGENT = "codeoff-importer/0.1 (+https://github.com/codeoff)"

# Line-buffer stdout so progress prints appear immediately when the script
# is running with its output piped or redirected (e.g. in a subshell).
try:
    sys.stdout.reconfigure(line_buffering=True)
    sys.stderr.reconfigure(line_buffering=True)
except Exception:
    pass


@dataclass
class ImportedProblem:
    slug: str
    title: str
    difficulty: str
    topics: list[str]
    description: str
    constraints: str
    examples: str
    starter_code: dict[str, str] = field(default_factory=dict)
    time_limit_ms: int = 2000
    memory_limit_mb: int = 256
    source: str = ""
    source_url: str = ""
    license: str = ""
    test_cases: list[dict] = field(default_factory=list)


def http_get(url: str, retries: int = 3, sleep: float = 1.0, timeout: float = 15.0) -> str:
    for attempt in range(retries):
        try:
            req = Request(url, headers={"User-Agent": USER_AGENT})
            with urlopen(req, timeout=timeout) as resp:
                return resp.read().decode("utf-8", errors="replace")
        except Exception as e:
            if attempt == retries - 1:
                raise
            print(f"  retry {attempt + 1}/{retries} for {url}: {e}", file=sys.stderr)
            time.sleep(sleep * (attempt + 1))
    return ""


def strip_html(html: str, preserve_lines: bool = False) -> str:
    """Minimal HTML -> text.

    When preserve_lines=True, insert newlines at block-level boundaries
    so content like Codeforces' per-line <div class="test-example-line">
    blocks render as actual multi-line strings.
    """
    html = re.sub(r"<script[\s\S]*?</script>", "", html, flags=re.I)
    html = re.sub(r"<style[\s\S]*?</style>", "", html, flags=re.I)
    html = re.sub(r"<br\s*/?>", "\n", html, flags=re.I)
    html = re.sub(r"</p>", "\n\n", html, flags=re.I)
    html = re.sub(r"<li[^>]*>", "\n- ", html, flags=re.I)
    if preserve_lines:
        # Every block-level div boundary becomes a newline.
        html = re.sub(r"</div>", "\n", html, flags=re.I)
        html = re.sub(r"<div[^>]*>", "", html, flags=re.I)
    html = re.sub(r"<pre[^>]*>", "\n", html, flags=re.I)
    html = re.sub(r"</pre>", "\n", html, flags=re.I)
    html = re.sub(r"<[^>]+>", "", html)
    html = (
        html.replace("&nbsp;", " ")
        .replace("&amp;", "&")
        .replace("&lt;", "<")
        .replace("&gt;", ">")
        .replace("&quot;", '"')
        .replace("&#39;", "'")
    )
    html = re.sub(r"[ \t]+\n", "\n", html)
    html = re.sub(r"\n{3,}", "\n\n", html)
    return html.strip()


def extract_balanced_div(html: str, start_idx: int) -> tuple[int, int] | None:
    """Given an index pointing at the '<' of an opening <div...>, return
    (inner_start, inner_end) covering the balanced content of that div."""
    m = re.match(r"<div[^>]*>", html[start_idx:])
    if not m:
        return None
    inner_start = start_idx + m.end()
    depth = 1
    i = inner_start
    n = len(html)
    while i < n and depth > 0:
        open_m = re.search(r"<div[^>]*>", html[i:])
        close_m = re.search(r"</div>", html[i:])
        if not close_m:
            return None
        if open_m and open_m.start() < close_m.start():
            depth += 1
            i += open_m.end()
        else:
            depth -= 1
            if depth == 0:
                return inner_start, i + close_m.start()
            i += close_m.end()
    return None


def find_div(html: str, class_name: str) -> int | None:
    m = re.search(
        rf'<div[^>]*class="[^"]*\b{re.escape(class_name)}\b[^"]*"[^>]*>',
        html,
    )
    return m.start() if m else None


def import_codeforces_iter(limit: int):
    """Generator yielding Codeforces problems one at a time. Uses the
    Codeforces API to list problems; scrapes statements from problem pages."""
    print(f"== Codeforces: fetching up to {limit} problems ==")
    api = "https://codeforces.com/api/problemset.problems"
    data = json.loads(http_get(api))
    if data.get("status") != "OK":
        raise RuntimeError(f"Codeforces API error: {data}")

    problems_meta = data["result"]["problems"]
    print(f"  API returned {len(problems_meta)} problems, fetching statements...")
    seen: set[str] = set()
    yielded = 0
    skipped_parse = 0
    for p in problems_meta:
        if yielded >= limit:
            break
        contest_id = p.get("contestId")
        index = p.get("index")
        if not contest_id or not index:
            continue
        slug = f"cf-{contest_id}{index}".lower()
        if slug in seen:
            continue
        seen.add(slug)

        url = f"https://codeforces.com/problemset/problem/{contest_id}/{index}"
        try:
            html = http_get(url, timeout=15.0)
        except Exception as e:
            print(f"  skip {slug}: {e}", file=sys.stderr)
            time.sleep(0.4)
            continue

        parsed = parse_codeforces_problem(html, index)
        if not parsed:
            skipped_parse += 1
            time.sleep(0.4)
            continue
        title, description, constraints, examples, test_cases = parsed

        difficulty = map_cf_rating(p.get("rating"))
        topics = p.get("tags", [])

        yielded += 1
        print(f"  [{yielded:4d}/{limit}] {slug} · {title}")
        yield ImportedProblem(
            slug=slug,
            title=title,
            difficulty=difficulty,
            topics=topics,
            description=description,
            constraints=constraints,
            examples=examples,
            starter_code=default_starters(),
            time_limit_ms=2000,
            memory_limit_mb=256,
            source="Codeforces",
            source_url=url,
            license="Codeforces problem statements — attribution required. See source_url.",
            test_cases=test_cases,
        )
        time.sleep(0.4)
    if skipped_parse:
        print(f"  (skipped {skipped_parse} problems that couldn't be parsed)")


def parse_codeforces_problem(
    html: str, index: str
) -> tuple[str, str, str, str, list[dict]] | None:
    """Returns (title, description, constraints, examples, test_cases) or None."""
    ps_idx = find_div(html, "problem-statement")
    if ps_idx is None:
        return None
    ps_bounds = extract_balanced_div(html, ps_idx)
    if not ps_bounds:
        return None
    ps_inner = html[ps_bounds[0]:ps_bounds[1]]

    # Title
    title_m = re.search(r'<div class="title">([^<]+)</div>', ps_inner)
    if not title_m:
        return None
    title = title_m.group(1).strip()
    # Strip leading "B. " letter prefix
    title = re.sub(rf"^{re.escape(index)}\.\s*", "", title)

    # Remove the header block entirely (the metadata junk)
    header_idx = find_div(ps_inner, "header")
    desc_source = ps_inner
    if header_idx is not None:
        hb = extract_balanced_div(ps_inner, header_idx)
        if hb:
            # Slice out everything from <div class="header"> through its
            # closing </div>.
            open_m = re.match(r"<div[^>]*>", ps_inner[header_idx:])
            if open_m:
                end_of_header = hb[1] + len("</div>")
                desc_source = ps_inner[:header_idx] + ps_inner[end_of_header:]

    # Input-specification marks the end of description
    spec_idx = find_div(desc_source, "input-specification")
    desc_html = desc_source[:spec_idx] if spec_idx is not None else desc_source
    description = strip_html(desc_html, preserve_lines=True)
    if len(description) < 40:
        return None

    # Constraints = input-specification + output-specification
    constraints_parts = []
    for cls in ("input-specification", "output-specification"):
        i = find_div(desc_source, cls)
        if i is None:
            continue
        b = extract_balanced_div(desc_source, i)
        if b:
            constraints_parts.append(strip_html(desc_source[b[0]:b[1]], preserve_lines=True))
    constraints = "\n\n".join(constraints_parts).strip()

    # Examples & test cases
    test_cases = extract_sample_tests_cf(html)
    if not test_cases:
        return None

    examples_pieces = []
    for i, tc in enumerate(test_cases, 1):
        examples_pieces.append(
            f"Example {i}:\nInput:\n{tc['input'].rstrip()}\nOutput:\n{tc['expected_output'].rstrip()}"
        )
    examples = "\n\n".join(examples_pieces)

    return title, description, constraints, examples, test_cases


def extract_sample_tests_cf(html: str) -> list[dict]:
    """Extract sample input/output pairs from Codeforces problem HTML.

    Codeforces wraps each line of a sample in
    `<div class="test-example-line">LINE</div>` inside a `<pre>`. We must
    preserve those divs as newlines when stripping HTML; otherwise all
    lines concatenate into one giant string.
    """
    pairs: list[dict] = []
    # Walk through the sample-tests block, pairing <div class="input"> with
    # the <div class="output"> that follows it.
    st_idx = find_div(html, "sample-tests")
    if st_idx is None:
        return []
    st_bounds = extract_balanced_div(html, st_idx)
    if not st_bounds:
        return []
    section = html[st_bounds[0]:st_bounds[1]]

    input_positions = [m.start() for m in re.finditer(
        r'<div[^>]*class="[^"]*\binput\b[^"]*"', section
    )]
    output_positions = [m.start() for m in re.finditer(
        r'<div[^>]*class="[^"]*\boutput\b[^"]*"', section
    )]
    for i, (in_pos, out_pos) in enumerate(zip(input_positions, output_positions)):
        in_div = extract_balanced_div(section, in_pos)
        out_div = extract_balanced_div(section, out_pos)
        if not in_div or not out_div:
            continue
        inp_html = section[in_div[0]:in_div[1]]
        out_html = section[out_div[0]:out_div[1]]
        # Drop the "Input" / "Output" label <div class="title">...</div>
        inp_html = re.sub(r'<div[^>]*class="title"[^>]*>[\s\S]*?</div>', "", inp_html, count=1)
        out_html = re.sub(r'<div[^>]*class="title"[^>]*>[\s\S]*?</div>', "", out_html, count=1)
        inp = strip_html(inp_html, preserve_lines=True)
        out = strip_html(out_html, preserve_lines=True)
        if not inp or not out:
            continue
        pairs.append(
            {
                "input": inp.rstrip() + "\n",
                "expected_output": out.rstrip() + "\n",
                "is_sample": True,
                "ordering": i,
            }
        )
    return pairs


def map_cf_rating(r: int | None) -> str:
    if r is None:
        return "Medium"
    if r < 1200:
        return "Easy"
    if r < 1900:
        return "Medium"
    return "Hard"


def import_project_euler(limit: int) -> list[ImportedProblem]:
    """Project Euler problems 1..limit. We ship only titles and descriptions
    from the public archive; numeric answers are computed by the solver, no
    test harness needed beyond single-answer checking."""
    print(f"== Project Euler: fetching first {limit} problems ==")
    out: list[ImportedProblem] = []
    for n in range(1, limit + 1):
        url = f"https://projecteuler.net/problem={n}"
        try:
            html = http_get(url)
        except Exception as e:
            print(f"  skip #{n}: {e}", file=sys.stderr)
            continue
        title_m = re.search(r"<h2[^>]*>([\s\S]*?)</h2>", html)
        body_m = re.search(
            r'<div class="problem_content"[^>]*>([\s\S]*?)</div>\s*<div',
            html,
        )
        if not title_m or not body_m:
            continue
        title = strip_html(title_m.group(1))
        body = strip_html(body_m.group(1))
        out.append(
            ImportedProblem(
                slug=f"pe-{n:04d}",
                title=f"Project Euler #{n}: {title}",
                difficulty="Medium" if n < 50 else "Hard",
                topics=["math", "project-euler"],
                description=body,
                constraints="Single integer answer; print it to stdout.",
                examples="(see problem description)",
                starter_code=default_starters(),
                time_limit_ms=60_000,
                memory_limit_mb=512,
                source="Project Euler",
                source_url=url,
                license="Free to reproduce with attribution. See https://projecteuler.net/copyright",
                test_cases=[
                    {
                        "input": "",
                        "expected_output": "",
                        "is_sample": True,
                        "ordering": 0,
                    }
                ],
            )
        )
        print(f"  [{len(out):4d}/{limit}] pe-{n:04d} · {title}")
        time.sleep(0.5)
    return out


def import_kattis(limit: int) -> list[ImportedProblem]:
    """Kattis open problems. NOTE: Kattis rate-limits; use sparingly."""
    print(f"== Kattis: fetching up to {limit} problems ==")
    out: list[ImportedProblem] = []
    page = 0
    while len(out) < limit:
        url = f"https://open.kattis.com/problems?page={page}"
        html = http_get(url)
        slugs = re.findall(r'href="/problems/([a-z0-9\-]+)"', html)
        slugs = list(dict.fromkeys(slugs))
        if not slugs:
            break
        for slug in slugs:
            if len(out) >= limit:
                break
            purl = f"https://open.kattis.com/problems/{slug}"
            try:
                phtml = http_get(purl)
            except Exception:
                continue
            title_m = re.search(r"<h1[^>]*>([\s\S]*?)</h1>", phtml)
            body_m = re.search(
                r'<div class="problembody">([\s\S]*?)</div>\s*<div class="metadata',
                phtml,
            )
            if not title_m or not body_m:
                continue
            title = strip_html(title_m.group(1))
            body = strip_html(body_m.group(1))
            tests = extract_kattis_samples(phtml)
            if not tests:
                continue
            out.append(
                ImportedProblem(
                    slug=f"kattis-{slug}",
                    title=title,
                    difficulty="Medium",
                    topics=["kattis"],
                    description=body,
                    constraints="",
                    examples="",
                    starter_code=default_starters(),
                    source="Kattis",
                    source_url=purl,
                    license="Open Kattis problems — CC BY-SA per the archive.",
                    test_cases=tests,
                )
            )
            print(f"  [{len(out):4d}/{limit}] kattis-{slug} · {title}")
            time.sleep(0.8)
        page += 1
        if page > 50:
            break
    return out


def extract_kattis_samples(html: str) -> list[dict]:
    pairs = []
    for i, m in enumerate(
        re.finditer(
            r'<table class="sample"[^>]*>[\s\S]*?<pre>([\s\S]*?)</pre>[\s\S]*?<pre>([\s\S]*?)</pre>',
            html,
        )
    ):
        pairs.append(
            {
                "input": strip_html(m.group(1)).rstrip() + "\n",
                "expected_output": strip_html(m.group(2)).rstrip() + "\n",
                "is_sample": True,
                "ordering": i,
            }
        )
    return pairs


def default_starters() -> dict[str, str]:
    return {
        "python": (
            "import sys\n\n"
            "def solve():\n"
            "    data = sys.stdin.read().split()\n"
            "    # TODO: implement\n"
            "    pass\n\n"
            "solve()\n"
        ),
        "c": (
            "#include <stdio.h>\n\n"
            "int main(void) {\n"
            "    // TODO: implement\n"
            "    return 0;\n"
            "}\n"
        ),
        "cpp": (
            "#include <bits/stdc++.h>\nusing namespace std;\n"
            "int main() {\n"
            "    ios::sync_with_stdio(false);\n"
            "    cin.tie(nullptr);\n"
            "    // TODO: implement\n"
            "    return 0;\n"
            "}\n"
        ),
        "java": (
            "import java.util.*;\nimport java.io.*;\n"
            "public class Main {\n"
            "    public static void main(String[] args) throws IOException {\n"
            "        BufferedReader br = new BufferedReader(new InputStreamReader(System.in));\n"
            "        // TODO: implement\n"
            "    }\n"
            "}\n"
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--source",
        choices=["codeforces", "projecteuler", "kattis", "all"],
        required=True,
    )
    parser.add_argument("--count", type=int, default=200)
    parser.add_argument("--out", type=Path, default=Path("problems_bundle.json"))
    parser.add_argument(
        "--save-every",
        type=int,
        default=25,
        help="Write partial bundle to disk every N problems so progress isn't lost",
    )
    args = parser.parse_args()

    bundles: list[ImportedProblem] = []

    def save():
        payload = {
            "version": 1,
            "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "problems": [asdict(p) for p in bundles],
        }
        args.out.write_text(json.dumps(payload, ensure_ascii=False, indent=2))

    def add_batch(batch: Iterable[ImportedProblem]) -> None:
        for p in batch:
            bundles.append(p)
            if len(bundles) % args.save_every == 0:
                save()
                print(f"  [checkpoint] saved {len(bundles)} so far")

    try:
        if args.source in ("codeforces", "all"):
            add_batch(import_codeforces_iter(args.count))
        if args.source in ("projecteuler", "all"):
            add_batch(import_project_euler(min(args.count, 100)))
        if args.source in ("kattis", "all"):
            add_batch(import_kattis(args.count))
    except KeyboardInterrupt:
        print("\ninterrupted; writing partial bundle", file=sys.stderr)

    save()
    print(f"\nWrote {len(bundles)} problems -> {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
