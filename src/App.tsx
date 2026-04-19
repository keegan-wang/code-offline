import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import Editor, { type OnMount } from "@monaco-editor/react";
import "katex/dist/katex.min.css";
import { MarkdownBlock, PreBlock } from "./ProblemText";
import { api } from "./api";
import {
  LANGUAGE_LABELS,
  MONACO_LANGUAGE,
  type HintBundle,
  type ImportReport,
  type Language,
  type Problem,
  type ProblemSetDetail,
  type ProblemSetSummary,
  type ProblemSummary,
  type RunReport,
  type SolutionBundle,
  type Stats,
  type SubmissionRecord,
  type ToolchainStatus,
} from "./types";
import "./App.css";

type DifficultyFilter = "All" | "Easy" | "Medium" | "Hard";

const LANGS: Language[] = ["python", "cpp", "c", "java"];

/** Read the number of hints the user has revealed for a given problem. */
export function revealedHintsForSlug(slug: string): number {
  try {
    const v = window.localStorage.getItem(`codeoff.hints.revealed.${slug}`);
    if (!v) return 0;
    const n = parseInt(v, 10);
    return Number.isFinite(n) && n >= 0 ? n : 0;
  } catch {
    return 0;
  }
}

export default function App() {
  const [problems, setProblems] = useState<ProblemSummary[]>([]);
  const [activeSlug, setActiveSlug] = useState<string | null>(null);
  const [search, setSearch] = useState("");
  const [diffFilter, setDiffFilter] = useState<DifficultyFilter>("All");
  const [toolchain, setToolchain] = useState<ToolchainStatus | null>(null);
  const [sets, setSets] = useState<ProblemSetSummary[]>([]);
  const [activeSetSlug, setActiveSetSlug] = useState<string | null>(null);
  const [activeSetDetail, setActiveSetDetail] = useState<ProblemSetDetail | null>(null);
  const [setPickerOpen, setSetPickerOpen] = useState(false);
  const [stats, setStats] = useState<Stats | null>(null);
  const [historyOpen, setHistoryOpen] = useState(false);

  const refreshProblems = useCallback(async () => {
    const list = await api.listProblems();
    setProblems(list);
  }, []);

  const refreshSets = useCallback(async () => {
    try {
      const list = await api.listProblemSets();
      setSets(list);
    } catch {
      setSets([]);
    }
  }, []);

  const refreshStats = useCallback(async () => {
    try {
      const s = await api.getStats();
      setStats(s);
    } catch {
      // ignore
    }
  }, []);

  useEffect(() => {
    refreshProblems();
    refreshSets();
    refreshStats();
    api.detectToolchains().then(setToolchain);
  }, [refreshProblems, refreshSets, refreshStats]);

  // When the active set changes, load its detail (ordered slug list).
  useEffect(() => {
    let cancelled = false;
    if (!activeSetSlug) {
      setActiveSetDetail(null);
      return;
    }
    api.getProblemSet(activeSetSlug).then((d) => {
      if (!cancelled) setActiveSetDetail(d);
    });
    return () => {
      cancelled = true;
    };
  }, [activeSetSlug]);

  // Refresh set + stats progress whenever problem solve state changes.
  const onSolvedChange = useCallback(() => {
    refreshProblems();
    refreshSets();
    refreshStats();
  }, [refreshProblems, refreshSets, refreshStats]);

  const filtered = useMemo(() => {
    const q = search.trim().toLowerCase();
    const setSlugSet = activeSetDetail
      ? new Set(activeSetDetail.problem_slugs)
      : null;
    const setOrder = activeSetDetail
      ? new Map(activeSetDetail.problem_slugs.map((s, i) => [s, i]))
      : null;

    let result = problems.filter((p) => {
      if (setSlugSet && !setSlugSet.has(p.slug)) return false;
      if (diffFilter !== "All" && p.difficulty !== diffFilter) return false;
      if (!q) return true;
      return (
        p.title.toLowerCase().includes(q) ||
        p.slug.toLowerCase().includes(q) ||
        p.topics.some((t) => t.toLowerCase().includes(q)) ||
        p.company_tags.some((c) => c.toLowerCase().includes(q))
      );
    });

    if (setOrder) {
      result = [...result].sort(
        (a, b) => (setOrder.get(a.slug) ?? 0) - (setOrder.get(b.slug) ?? 0),
      );
    }
    return result;
  }, [problems, search, diffFilter, activeSetDetail]);

  const active = problems.find((p) => p.slug === activeSlug) ?? null;
  const activeSet = sets.find((s) => s.slug === activeSetSlug) ?? null;

  return (
    <div className="app">
      <TopBar
        toolchain={toolchain}
        total={problems.length}
        stats={stats}
        onOpenHistory={() => setHistoryOpen(true)}
      />
      <div className="layout">
        <aside className="sidebar">
          <div className="sidebar-header">
            <button
              className={`set-picker-btn ${activeSet ? "has-set" : ""}`}
              onClick={() => setSetPickerOpen(true)}
              title="Switch problem set"
            >
              <span className="set-picker-icon">
                {activeSet ? activeSet.icon : "📚"}
              </span>
              <span className="set-picker-label">
                <span className="set-picker-name">
                  {activeSet ? activeSet.name : "All problems"}
                </span>
                <span className="set-picker-sub">
                  {activeSet
                    ? `${activeSet.solved_count}/${activeSet.available_count} solved`
                    : `${problems.length} problems`}
                </span>
              </span>
              <span className="set-picker-chevron">▾</span>
            </button>
            <input
              className="search"
              placeholder="Search title, topic, or company..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
            <div className="filters">
              {(["All", "Easy", "Medium", "Hard"] as DifficultyFilter[]).map((d) => (
                <button
                  key={d}
                  className={diffFilter === d ? "active" : ""}
                  onClick={() => setDiffFilter(d)}
                >
                  {d}
                </button>
              ))}
            </div>
          </div>
          <div className="problem-list">
            {filtered.map((p) => (
              <div
                key={p.id}
                className={`problem-row ${activeSlug === p.slug ? "active" : ""}`}
                onClick={() => setActiveSlug(p.slug)}
              >
                <div
                  className={`status ${p.solved ? "solved" : p.attempted ? "attempted" : ""}`}
                  title={p.solved ? "Solved" : p.attempted ? "Attempted" : "Not attempted"}
                />
                <div className="title-block">
                  <div className="title">
                    {p.id}. {p.title}
                  </div>
                  {p.company_tags.length > 0 && (
                    <div className="company-chips">
                      {p.company_tags.slice(0, 3).map((c) => (
                        <span className="company-chip" key={c}>
                          {c}
                        </span>
                      ))}
                      {p.company_tags.length > 3 && (
                        <span
                          className="company-chip more"
                          title={p.company_tags.slice(3).join(", ")}
                        >
                          +{p.company_tags.length - 3}
                        </span>
                      )}
                    </div>
                  )}
                </div>
                <span className={`difficulty ${p.difficulty.toLowerCase()}`}>
                  {p.difficulty}
                </span>
              </div>
            ))}
            {filtered.length === 0 && (
              <div style={{ padding: 20, color: "var(--text-dim)", textAlign: "center" }}>
                No problems match.
              </div>
            )}
          </div>
        </aside>

        <main className="main">
          {active ? (
            <ProblemView
              slug={active.slug}
              summary={active}
              onSolvedChange={onSolvedChange}
            />
          ) : (
            <div className="empty-state">
              <div>
                <h2 style={{ marginBottom: 8 }}>Pick a problem to start</h2>
                <div>
                  {problems.length} problems available offline · {sets.length}
                  {" "}curated sets · pure-local, you can fly.
                </div>
              </div>
            </div>
          )}
        </main>
      </div>

      {setPickerOpen && (
        <SetPicker
          sets={sets}
          activeSlug={activeSetSlug}
          onPick={(slug) => {
            setActiveSetSlug(slug);
            setSetPickerOpen(false);
          }}
          onClose={() => setSetPickerOpen(false)}
        />
      )}

      {historyOpen && (
        <HistoryModal
          stats={stats}
          onClose={() => setHistoryOpen(false)}
          onDataChanged={onSolvedChange}
          onJumpToProblem={(slug) => {
            setActiveSlug(slug);
            setHistoryOpen(false);
          }}
        />
      )}
    </div>
  );
}

function TopBar({
  toolchain,
  total,
  stats,
  onOpenHistory,
}: {
  toolchain: ToolchainStatus | null;
  total: number;
  stats: Stats | null;
  onOpenHistory: () => void;
}) {
  return (
    <div className="topbar">
      <div className="logo">
        code<span>off</span>
      </div>
      <div style={{ color: "var(--text-dim)", fontSize: 12 }}>
        {total} problems · offline
      </div>
      <div className="spacer" />
      <button
        className="history-btn"
        onClick={onOpenHistory}
        title="View history · export / import progress"
      >
        History
      </button>
      {stats && <StatsBadge stats={stats} />}
      <div className="tc-status">
        {toolchain ? (
          <>
            <span className={`tc ${toolchain.python ? "ok" : "missing"}`}>
              Python {toolchain.python ? "✓" : "✗"}
            </span>
            <span className={`tc ${toolchain.cpp ? "ok" : "missing"}`}>
              C++ {toolchain.cpp ? "✓" : "✗"}
            </span>
            <span className={`tc ${toolchain.c ? "ok" : "missing"}`}>
              C {toolchain.c ? "✓" : "✗"}
            </span>
            <span className={`tc ${toolchain.java ? "ok" : "missing"}`}>
              Java {toolchain.java ? "✓" : "✗"}
            </span>
          </>
        ) : (
          <span className="tc">Detecting...</span>
        )}
      </div>
    </div>
  );
}

function StatsBadge({ stats }: { stats: Stats }) {
  const tierClass = stats.tier.toLowerCase();
  const solvedLine =
    stats.solved_total > 0
      ? `${stats.solved_easy}E · ${stats.solved_medium}M · ${stats.solved_hard}H`
      : "No problems solved yet";
  const nextLabel =
    stats.next_tier && stats.next_tier_at !== null
      ? `${stats.next_tier_at - stats.total_points} to ${stats.next_tier}`
      : "Max tier reached";
  return (
    <div
      className={`stats-badge tier-${tierClass}`}
      title={`${solvedLine}\n${nextLabel}`}
    >
      <span className={`tier-pill tier-${tierClass}`}>{stats.tier}</span>
      <span className="stats-points">
        {stats.total_points.toLocaleString()} pts
      </span>
      <span className="stats-sub">{solvedLine}</span>
      {stats.next_tier && stats.next_tier_at !== null && (
        <div
          className="stats-progress"
          title={`${stats.next_tier_at - stats.total_points} points to ${stats.next_tier}`}
        >
          <div
            className="stats-progress-fill"
            style={{ width: `${stats.progress_pct}%` }}
          />
        </div>
      )}
    </div>
  );
}

function ProblemView({
  slug,
  summary,
  onSolvedChange,
}: {
  slug: string;
  summary: ProblemSummary;
  onSolvedChange: () => void;
}) {
  const [problem, setProblem] = useState<Problem | null>(null);
  const [language, setLanguage] = useState<Language>("python");
  const [source, setSource] = useState("");
  const [running, setRunning] = useState(false);
  const [report, setReport] = useState<RunReport | null>(null);
  const [solution, setSolution] = useState<SolutionBundle | null>(null);
  const [showSolution, setShowSolution] = useState(false);
  const [hints, setHints] = useState<HintBundle | null>(null);
  const [showHints, setShowHints] = useState(false);
  const saveTimer = useRef<number | null>(null);

  useEffect(() => {
    let cancelled = false;
    setReport(null);
    setSolution(null);
    setShowSolution(false);
    setHints(null);
    setShowHints(false);
    api.getProblem(slug).then((p) => {
      if (cancelled || !p) return;
      setProblem(p);
    });
    return () => {
      cancelled = true;
    };
  }, [slug]);

  const openSolution = useCallback(async () => {
    if (!solution) {
      try {
        const bundle = await api.getSolution(slug);
        setSolution(bundle);
      } catch (e) {
        setSolution({
          solutions: {},
          available: false,
          note: `Failed to load solution: ${e}`,
        });
      }
    }
    setShowSolution(true);
  }, [slug, solution]);

  const openHints = useCallback(async () => {
    if (!hints) {
      try {
        const bundle = await api.getHints(slug);
        setHints(bundle);
      } catch (e) {
        setHints({
          hints: [],
          available: false,
          note: `Failed to load hints: ${e}`,
        });
      }
    }
    setShowHints(true);
  }, [slug, hints]);

  useEffect(() => {
    if (!problem) return;
    let cancelled = false;
    (async () => {
      const draft = await api.loadDraft(problem.id, language);
      if (cancelled) return;
      if (draft && draft.length > 0) {
        setSource(draft);
      } else {
        setSource(problem.starter_code[language] ?? "");
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [problem, language]);

  useEffect(() => {
    if (!problem) return;
    const starter = problem.starter_code[language] ?? "";
    if (source === starter) return;
    if (saveTimer.current) window.clearTimeout(saveTimer.current);
    saveTimer.current = window.setTimeout(() => {
      api.saveDraft(problem.id, language, source).catch(() => {});
    }, 400);
    return () => {
      if (saveTimer.current) window.clearTimeout(saveTimer.current);
    };
  }, [problem, language, source]);

  const onEditorMount: OnMount = (editor, monaco) => {
    editor.addCommand(
      monaco.KeyMod.CtrlCmd | monaco.KeyCode.Enter,
      () => runRef.current?.(false),
    );
    editor.addCommand(
      monaco.KeyMod.CtrlCmd | monaco.KeyMod.Shift | monaco.KeyCode.Enter,
      () => runRef.current?.(true),
    );
  };

  const runRef = useRef<((all: boolean) => void) | null>(null);
  const run = useCallback(
    async (runAll: boolean) => {
      if (!problem || running) return;
      setRunning(true);
      setReport(null);
      try {
        const hintsUsed = runAll ? revealedHintsForSlug(problem.slug) : 0;
        const rep = await api.runCode({
          problemId: problem.id,
          language,
          source,
          runAllTests: runAll,
          hintsUsed,
        });
        setReport(rep);
        if (runAll) onSolvedChange();
      } catch (e) {
        setReport({
          verdict: "Error",
          compile_error: String(e),
          results: [],
          total_runtime_ms: 0,
          points_awarded: 0,
          total_points: 0,
        });
      } finally {
        setRunning(false);
      }
    },
    [problem, running, language, source, onSolvedChange],
  );
  runRef.current = run;

  if (!problem) {
    return <div className="empty-state">Loading…</div>;
  }

  return (
    <div className="problem-view">
      <div className="problem-desc">
        <h1>
          {problem.id}. {problem.title}
        </h1>
        <div className="meta">
          <span className={`difficulty ${problem.difficulty.toLowerCase()}`}>
            {problem.difficulty}
          </span>
          <code
            className="problem-slug-id"
            title="Stable identifier — used when exporting history"
            onClick={() => {
              navigator.clipboard?.writeText(problem.slug).catch(() => {});
            }}
          >
            {problem.slug}
          </code>
          {problem.topics.map((t) => (
            <span className="topic" key={t}>
              {t}
            </span>
          ))}
        </div>

        {summary.company_tags.length > 0 && (
          <section className="company-section">
            <h3>Asked at</h3>
            <div className="company-list">
              {summary.company_tags.map((c) => (
                <span className="company-chip large" key={c}>
                  {c}
                </span>
              ))}
            </div>
          </section>
        )}

        <section>
          <h3>Description</h3>
          <MarkdownBlock>{problem.description}</MarkdownBlock>
        </section>

        {problem.constraints && (
          <section>
            <h3>Constraints</h3>
            <PreBlock>{problem.constraints}</PreBlock>
          </section>
        )}

        {problem.examples && (
          <section>
            <h3>Examples</h3>
            <PreBlock>{problem.examples}</PreBlock>
          </section>
        )}

        <section>
          <h3>Limits</h3>
          <div style={{ color: "var(--text-dim)", fontSize: 12 }}>
            Time: {problem.time_limit_ms} ms · Memory: {problem.memory_limit_mb} MB
          </div>
        </section>
      </div>

      <div className="editor-pane">
        <div className="editor-toolbar">
          <select
            value={language}
            onChange={(e) => setLanguage(e.target.value as Language)}
          >
            {LANGS.map((l) => (
              <option key={l} value={l}>
                {LANGUAGE_LABELS[l]}
              </option>
            ))}
          </select>
          <button
            className="btn"
            onClick={() => {
              if (confirm("Reset to starter code? Your draft will be lost.")) {
                setSource(problem.starter_code[language] ?? "");
              }
            }}
          >
            Reset
          </button>
          <button
            className="btn"
            onClick={openHints}
            title="Show progressive hints"
          >
            Hints
          </button>
          <button
            className="btn"
            onClick={openSolution}
            title="Show reference solution"
          >
            Solution
          </button>
          <div style={{ flex: 1 }} />
          <span style={{ fontSize: 11, color: "var(--text-dim)" }}>
            ⌘↵ sample · ⌘⇧↵ submit
          </span>
          <button
            className="btn"
            onClick={() => run(false)}
            disabled={running}
          >
            {running ? <span className="loading" /> : "Run samples"}
          </button>
          <button
            className="btn success"
            onClick={() => run(true)}
            disabled={running}
          >
            {running ? <span className="loading" /> : "Submit"}
          </button>
        </div>

        <div className="editor-container">
          <Editor
            className="monaco"
            theme="vs-dark"
            language={MONACO_LANGUAGE[language]}
            value={source}
            onChange={(v) => setSource(v ?? "")}
            onMount={onEditorMount}
            options={{
              minimap: { enabled: false },
              fontSize: 13,
              tabSize: 4,
              automaticLayout: true,
              scrollBeyondLastLine: false,
              fontFamily: "SF Mono, Menlo, Consolas, ui-monospace, monospace",
            }}
          />
        </div>

        <ResultPanel report={report} running={running} />
      </div>
      {showSolution && (
        <SolutionModal
          bundle={solution}
          preferredLanguage={language}
          onClose={() => setShowSolution(false)}
          onCopyToEditor={(lang, code) => {
            setLanguage(lang);
            setSource(code);
            setShowSolution(false);
          }}
        />
      )}
      {showHints && (
        <HintsModal
          slug={slug}
          bundle={hints}
          onClose={() => setShowHints(false)}
        />
      )}
    </div>
  );
}

function SolutionModal({
  bundle,
  preferredLanguage,
  onClose,
  onCopyToEditor,
}: {
  bundle: SolutionBundle | null;
  preferredLanguage: Language;
  onClose: () => void;
  onCopyToEditor: (lang: Language, code: string) => void;
}) {
  const [revealed, setRevealed] = useState(false);
  const [tab, setTab] = useState<Language>(preferredLanguage);
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [onClose]);

  useEffect(() => {
    if (!bundle) return;
    if (bundle.solutions[preferredLanguage]) setTab(preferredLanguage);
    else {
      const first = (LANGS as Language[]).find((l) => bundle.solutions[l]);
      if (first) setTab(first);
    }
  }, [bundle, preferredLanguage]);

  const code = bundle?.solutions[tab] ?? "";
  const hasAny = bundle?.available && Object.keys(bundle.solutions).length > 0;

  const copy = async () => {
    if (!code) return;
    try {
      await navigator.clipboard.writeText(code);
      setCopied(true);
      window.setTimeout(() => setCopied(false), 1200);
    } catch {
      // clipboard unavailable
    }
  };

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal solution-modal" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <div>
            <div className="modal-title">Reference Solution</div>
            {bundle?.note && <div className="modal-sub">{bundle.note}</div>}
          </div>
          <button className="btn" onClick={onClose}>
            Close
          </button>
        </div>

        {!bundle ? (
          <div className="solution-body placeholder">
            <span className="loading" style={{ marginRight: 8 }} />
            Loading solution…
          </div>
        ) : !hasAny ? (
          <div className="solution-body placeholder">
            <div style={{ fontSize: 32, marginBottom: 10 }}>🔒</div>
            <div style={{ color: "var(--text-dim)", maxWidth: 420, lineHeight: 1.5 }}>
              {bundle.note}
            </div>
          </div>
        ) : !revealed ? (
          <div className="solution-body placeholder">
            <div style={{ fontSize: 32, marginBottom: 10 }}>⚠️</div>
            <div style={{ maxWidth: 440, lineHeight: 1.5, marginBottom: 18 }}>
              Spoiler warning — once you see the solution, you probably can&apos;t
              unsee it. Give it a real try first; struggling is where the learning
              happens.
            </div>
            <button className="btn success" onClick={() => setRevealed(true)}>
              I understand, show me
            </button>
          </div>
        ) : (
          <>
            <div className="solution-tabs">
              {(LANGS as Language[]).map((l) => {
                const present = !!bundle.solutions[l];
                return (
                  <button
                    key={l}
                    className={`solution-tab ${tab === l ? "active" : ""}`}
                    disabled={!present}
                    onClick={() => setTab(l)}
                    title={present ? "" : "No solution in this language"}
                  >
                    {LANGUAGE_LABELS[l]}
                  </button>
                );
              })}
              <div style={{ flex: 1 }} />
              <button className="btn" onClick={copy} disabled={!code}>
                {copied ? "Copied!" : "Copy"}
              </button>
              <button
                className="btn primary"
                onClick={() => onCopyToEditor(tab, code)}
                disabled={!code}
              >
                Load into editor
              </button>
            </div>
            <pre className="solution-code">{code}</pre>
          </>
        )}
      </div>
    </div>
  );
}

function SetPicker({
  sets,
  activeSlug,
  onPick,
  onClose,
}: {
  sets: ProblemSetSummary[];
  activeSlug: string | null;
  onPick: (slug: string | null) => void;
  onClose: () => void;
}) {
  const [query, setQuery] = useState("");

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [onClose]);

  const q = query.trim().toLowerCase();
  const filtered = q
    ? sets.filter(
        (s) =>
          s.name.toLowerCase().includes(q) ||
          s.description.toLowerCase().includes(q) ||
          s.category.toLowerCase().includes(q),
      )
    : sets;

  // Group by category, preserving insertion order of first occurrence.
  const categoryOrder = [
    "Curated",
    "Company",
    "Pattern",
    "ML/AI",
    "Competitive",
    "Difficulty",
  ];
  const grouped = new Map<string, ProblemSetSummary[]>();
  for (const s of filtered) {
    if (!grouped.has(s.category)) grouped.set(s.category, []);
    grouped.get(s.category)!.push(s);
  }
  const orderedCats = [
    ...categoryOrder.filter((c) => grouped.has(c)),
    ...[...grouped.keys()].filter((c) => !categoryOrder.includes(c)),
  ];

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal set-picker-modal" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <div>
            <div className="modal-title">Problem Sets</div>
            <div className="modal-sub">
              Pick a curated list to focus on — companies, patterns, ML/AI, and more.
            </div>
          </div>
          <button className="btn" onClick={onClose}>
            Close
          </button>
        </div>

        <div className="set-picker-search">
          <input
            className="search"
            autoFocus
            placeholder="Filter sets..."
            value={query}
            onChange={(e) => setQuery(e.target.value)}
          />
          <button
            className={`set-all-btn ${activeSlug === null ? "active" : ""}`}
            onClick={() => onPick(null)}
          >
            Show all problems
          </button>
        </div>

        <div className="set-picker-body">
          {orderedCats.length === 0 && (
            <div
              style={{
                padding: 32,
                textAlign: "center",
                color: "var(--text-dim)",
              }}
            >
              No sets match.
            </div>
          )}
          {orderedCats.map((cat) => (
            <div className="set-category" key={cat}>
              <div className="set-category-title">{cat}</div>
              <div className="set-category-grid">
                {grouped.get(cat)!.map((s) => {
                  const pct =
                    s.available_count > 0
                      ? (s.solved_count / s.available_count) * 100
                      : 0;
                  return (
                    <button
                      key={s.slug}
                      className={`set-card ${activeSlug === s.slug ? "active" : ""}`}
                      onClick={() => onPick(s.slug)}
                    >
                      <div className="set-card-top">
                        <span className="set-card-icon">{s.icon}</span>
                        <span className="set-card-name">{s.name}</span>
                      </div>
                      <div className="set-card-desc">{s.description}</div>
                      <div className="set-card-stats">
                        <span>
                          {s.solved_count} / {s.available_count} solved
                          {s.available_count < s.total_count && (
                            <span
                              style={{ color: "var(--text-dim)", marginLeft: 4 }}
                            >
                              (of {s.total_count})
                            </span>
                          )}
                        </span>
                        <div className="set-card-bar">
                          <div
                            className="set-card-fill"
                            style={{ width: `${pct}%` }}
                          />
                        </div>
                      </div>
                    </button>
                  );
                })}
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

function HintsModal({
  slug,
  bundle,
  onClose,
}: {
  slug: string;
  bundle: HintBundle | null;
  onClose: () => void;
}) {
  const storageKey = `codeoff.hints.revealed.${slug}`;
  const [revealed, setRevealed] = useState<number>(() => {
    if (typeof window === "undefined") return 0;
    const v = window.localStorage.getItem(storageKey);
    const n = v ? parseInt(v, 10) : 0;
    return Number.isFinite(n) && n >= 0 ? n : 0;
  });

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [onClose]);

  const total = bundle?.hints.length ?? 0;
  const shown = Math.min(revealed, total);

  const revealNext = () => {
    const next = Math.min(shown + 1, total);
    setRevealed(next);
    try {
      window.localStorage.setItem(storageKey, String(next));
    } catch {
      // storage may be unavailable; fall through silently
    }
  };

  const resetRevealed = () => {
    setRevealed(0);
    try {
      window.localStorage.removeItem(storageKey);
    } catch {
      // noop
    }
  };

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal hints-modal" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <div>
            <div className="modal-title">Hints</div>
            {bundle?.note && <div className="modal-sub">{bundle.note}</div>}
          </div>
          <button className="btn" onClick={onClose}>
            Close
          </button>
        </div>

        {!bundle ? (
          <div className="solution-body placeholder">
            <span className="loading" style={{ marginRight: 8 }} />
            Loading hints…
          </div>
        ) : !bundle.available || total === 0 ? (
          <div className="solution-body placeholder">
            <div style={{ fontSize: 32, marginBottom: 10 }}>💭</div>
            <div style={{ color: "var(--text-dim)", maxWidth: 440, lineHeight: 1.5 }}>
              {bundle.note}
            </div>
          </div>
        ) : (
          <>
            <div className="hints-progress">
              <span className="hints-count">
                {shown} of {total} revealed
              </span>
              <div className="hints-progress-bar">
                <div
                  className="hints-progress-fill"
                  style={{ width: `${total ? (shown / total) * 100 : 0}%` }}
                />
              </div>
              {shown > 0 && (
                <button
                  className="btn btn-ghost"
                  onClick={resetRevealed}
                  title="Hide all revealed hints"
                >
                  Reset
                </button>
              )}
            </div>

            <div className="hints-list">
              {shown === 0 ? (
                <div className="hint-empty">
                  <div style={{ fontSize: 28, marginBottom: 10 }}>💡</div>
                  <div
                    style={{
                      maxWidth: 440,
                      lineHeight: 1.5,
                      color: "var(--text-dim)",
                      marginBottom: 6,
                    }}
                  >
                    This problem has {total} hint{total === 1 ? "" : "s"}, from gentle
                    nudges to near-solution pseudocode. Reveal them one at a time and
                    stop as soon as you&apos;re unstuck.
                  </div>
                </div>
              ) : (
                bundle.hints.slice(0, shown).map((h, i) => (
                  <div className="hint-card" key={i}>
                    <div className="hint-number">Hint {i + 1}</div>
                    <div className="hint-text">{h}</div>
                  </div>
                ))
              )}
            </div>

            <div className="hints-footer">
              {shown < total ? (
                <button className="btn success" onClick={revealNext}>
                  {shown === 0
                    ? "Reveal first hint"
                    : `Reveal next hint (${shown + 1}/${total})`}
                </button>
              ) : (
                <div
                  style={{
                    color: "var(--text-dim)",
                    fontSize: 13,
                    textAlign: "center",
                    padding: "8px 0",
                  }}
                >
                  All hints revealed. If you&apos;re still stuck, the Solution button
                  shows a full reference implementation.
                </div>
              )}
            </div>
          </>
        )}
      </div>
    </div>
  );
}

function ResultPanel({
  report,
  running,
}: {
  report: RunReport | null;
  running: boolean;
}) {
  if (running && !report) {
    return (
      <div className="result-panel">
        <div className="result-header">
          <span className="verdict-badge neutral">
            <span className="loading" style={{ marginRight: 6 }} />
            Running…
          </span>
        </div>
      </div>
    );
  }
  if (!report) {
    return (
      <div className="result-panel">
        <div className="result-header">
          <span className="verdict-badge neutral">No run yet</span>
          <span style={{ fontSize: 12, color: "var(--text-dim)" }}>
            Press Run samples to test against visible cases, or Submit to run all.
          </span>
        </div>
      </div>
    );
  }
  const isOk = report.verdict === "Accepted";
  const badgeClass = isOk
    ? "ok"
    : report.verdict === "Wrong Answer"
      ? "err"
      : "warn";
  const passed = report.results.filter((r) => r.passed).length;
  return (
    <div className="result-panel">
      <div className="result-header">
        <span className={`verdict-badge ${badgeClass}`}>{report.verdict}</span>
        <span style={{ fontSize: 12, color: "var(--text-dim)" }}>
          {passed}/{report.results.length} passed · {report.total_runtime_ms} ms
        </span>
      </div>
      {isOk && report.points_awarded > 0 && (
        <div className="points-banner">
          <span className="points-banner-trophy">🏆</span>
          <div className="points-banner-text">
            <div className="points-banner-main">
              +{report.points_awarded} points
            </div>
            <div className="points-banner-sub">
              First solve! Total: {report.total_points.toLocaleString()} pts
            </div>
          </div>
        </div>
      )}
      {isOk && report.points_awarded === 0 && report.total_points > 0 && (
        <div className="points-banner subtle">
          <span className="points-banner-trophy">✓</span>
          <div className="points-banner-text">
            <div className="points-banner-main">Already solved</div>
            <div className="points-banner-sub">
              No new points — total: {report.total_points.toLocaleString()} pts
            </div>
          </div>
        </div>
      )}
      {report.compile_error && (
        <div className="compile-error">{report.compile_error}</div>
      )}
      {report.results.map((r) => (
        <div
          key={r.case_index}
          className={`test-case ${r.passed ? "passed" : "failed"}`}
        >
          <div className="tc-head">
            <span className="idx">Case {r.case_index + 1}</span>
            <span style={{ fontSize: 11, color: "var(--text-dim)" }}>
              {r.verdict} · {r.runtime_ms} ms
            </span>
          </div>
          <div className="label">Input</div>
          <pre>{r.input || "(empty)"}</pre>
          <div className="label">Expected</div>
          <pre>{r.expected || "(empty)"}</pre>
          <div className="label">Your Output</div>
          <pre>{r.actual || "(empty)"}</pre>
          {r.stderr && (
            <>
              <div className="label">Stderr</div>
              <pre style={{ color: "var(--red)" }}>{r.stderr}</pre>
            </>
          )}
        </div>
      ))}
    </div>
  );
}

/** ---------- History tab (export / import progress) ---------- */

type VerdictFilter = "All" | "Accepted" | "Wrong Answer" | "Other";

function HistoryModal({
  stats,
  onClose,
  onDataChanged,
  onJumpToProblem,
}: {
  stats: Stats | null;
  onClose: () => void;
  onDataChanged: () => void;
  onJumpToProblem: (slug: string) => void;
}) {
  const [rows, setRows] = useState<SubmissionRecord[] | null>(null);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [search, setSearch] = useState("");
  const [filter, setFilter] = useState<VerdictFilter>("All");
  const [toast, setToast] = useState<string | null>(null);
  const [importReport, setImportReport] = useState<ImportReport | null>(null);
  const [busy, setBusy] = useState(false);
  const fileRef = useRef<HTMLInputElement | null>(null);

  const refresh = useCallback(async () => {
    try {
      const list = await api.listAllSubmissions();
      setRows(list);
      setLoadError(null);
    } catch (e) {
      setLoadError(String(e));
      setRows([]);
    }
  }, []);

  useEffect(() => {
    refresh();
  }, [refresh]);

  const filtered = useMemo(() => {
    if (!rows) return [] as SubmissionRecord[];
    const q = search.trim().toLowerCase();
    return rows.filter((r) => {
      if (q) {
        const hay =
          `${r.problem_title} ${r.problem_slug} ${r.language} ${r.verdict}`.toLowerCase();
        if (!hay.includes(q)) return false;
      }
      if (filter === "All") return true;
      if (filter === "Other") return r.verdict !== "Accepted" && r.verdict !== "Wrong Answer";
      return r.verdict === filter;
    });
  }, [rows, search, filter]);

  const summary = useMemo(() => {
    if (!rows) return null;
    const attempts = rows.length;
    const accepted = rows.filter((r) => r.verdict === "Accepted").length;
    const uniqueSolved = new Set(
      rows.filter((r) => r.verdict === "Accepted").map((r) => r.problem_slug),
    ).size;
    return { attempts, accepted, uniqueSolved };
  }, [rows]);

  async function onExport() {
    setBusy(true);
    setToast(null);
    try {
      const json = await api.exportHistory();
      const blob = new Blob([json], { type: "application/json" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      const stamp = new Date()
        .toISOString()
        .replace(/[:.]/g, "-")
        .slice(0, 19);
      a.href = url;
      a.download = `codeoff-history-${stamp}.json`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);
      setToast("Exported history JSON");
    } catch (e) {
      setToast(`Export failed: ${e}`);
    } finally {
      setBusy(false);
    }
  }

  async function onPickFile(file: File) {
    setBusy(true);
    setToast(null);
    setImportReport(null);
    try {
      const text = await file.text();
      const report = await api.importHistory(text);
      setImportReport(report);
      await refresh();
      onDataChanged();
      setToast(
        `Imported ${report.imported} submission${report.imported === 1 ? "" : "s"}`
          + (report.skipped_duplicate > 0
            ? ` · ${report.skipped_duplicate} duplicate${report.skipped_duplicate === 1 ? "" : "s"} skipped`
            : "")
          + (report.skipped_missing_problem > 0
            ? ` · ${report.skipped_missing_problem} skipped (problem not installed)`
            : ""),
      );
    } catch (e) {
      setToast(`Import failed: ${e}`);
    } finally {
      setBusy(false);
      if (fileRef.current) fileRef.current.value = "";
    }
  }

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div
        className="modal history-modal"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="history-head">
          <div>
            <div className="modal-title">History</div>
            <div className="history-sub">
              Portable submission log · transfer progress between machines
            </div>
          </div>
          <button className="btn" onClick={onClose}>
            Close
          </button>
        </div>

        <div className="history-stats">
          {stats && (
            <>
              <div className="history-stat">
                <div className="history-stat-val">
                  {stats.total_points.toLocaleString()}
                </div>
                <div className="history-stat-label">Points · {stats.tier}</div>
              </div>
              <div className="history-stat">
                <div className="history-stat-val">{stats.solved_total}</div>
                <div className="history-stat-label">
                  Solved ({stats.solved_easy}E · {stats.solved_medium}M ·{" "}
                  {stats.solved_hard}H)
                </div>
              </div>
            </>
          )}
          {summary && (
            <div className="history-stat">
              <div className="history-stat-val">{summary.attempts}</div>
              <div className="history-stat-label">
                Attempts · {summary.accepted} accepted
              </div>
            </div>
          )}
        </div>

        <div className="history-actions">
          <button className="btn primary" onClick={onExport} disabled={busy}>
            Export JSON
          </button>
          <button
            className="btn"
            onClick={() => fileRef.current?.click()}
            disabled={busy}
          >
            Import JSON…
          </button>
          <input
            ref={fileRef}
            type="file"
            accept="application/json,.json"
            style={{ display: "none" }}
            onChange={(e) => {
              const f = e.target.files?.[0];
              if (f) onPickFile(f);
            }}
          />
          <div className="spacer" />
          <input
            className="search"
            placeholder="Search problem / language / verdict"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
          <select
            value={filter}
            onChange={(e) => setFilter(e.target.value as VerdictFilter)}
          >
            <option value="All">All verdicts</option>
            <option value="Accepted">Accepted</option>
            <option value="Wrong Answer">Wrong Answer</option>
            <option value="Other">Other</option>
          </select>
        </div>

        {toast && <div className="history-toast">{toast}</div>}

        {importReport && (
          <div className="history-import-report">
            <div>
              <strong>Import complete</strong> · schema{" "}
              <code>{importReport.schema}</code>
            </div>
            <div>
              +{importReport.imported_points.toLocaleString()} points credited ·{" "}
              {importReport.imported} new row
              {importReport.imported === 1 ? "" : "s"}
            </div>
            {importReport.skipped_missing_problem > 0 && (
              <details>
                <summary>
                  {importReport.skipped_missing_problem} skipped — problem not
                  installed
                </summary>
                <ul>
                  {importReport.missing_slugs.slice(0, 30).map((s) => (
                    <li key={s}>
                      <code>{s}</code>
                    </li>
                  ))}
                  {importReport.missing_slugs.length > 30 && (
                    <li>
                      …and {importReport.missing_slugs.length - 30} more
                    </li>
                  )}
                </ul>
              </details>
            )}
          </div>
        )}

        {loadError && <div className="compile-error">{loadError}</div>}

        <div className="history-table-wrap">
          {!rows ? (
            <div className="empty-state">Loading history…</div>
          ) : filtered.length === 0 ? (
            <div className="empty-state">
              {rows.length === 0
                ? "No submissions yet — go solve a problem!"
                : "No submissions match your filters."}
            </div>
          ) : (
            <table className="history-table">
              <thead>
                <tr>
                  <th>When</th>
                  <th>Problem</th>
                  <th>Lang</th>
                  <th>Verdict</th>
                  <th style={{ textAlign: "right" }}>Time</th>
                  <th style={{ textAlign: "right" }}>Hints</th>
                  <th style={{ textAlign: "right" }}>Pts</th>
                </tr>
              </thead>
              <tbody>
                {filtered.slice(0, 500).map((r) => (
                  <tr key={r.id}>
                    <td className="history-when" title={r.created_at}>
                      {formatTimeAgo(r.created_at)}
                    </td>
                    <td>
                      <button
                        className="history-problem-link"
                        onClick={() => onJumpToProblem(r.problem_slug)}
                        title={`ID: ${r.problem_slug}`}
                      >
                        <span
                          className={`diff-chip diff-${r.difficulty.toLowerCase()}`}
                        >
                          {r.difficulty[0]}
                        </span>
                        <span>{r.problem_title}</span>
                        <code className="problem-slug">{r.problem_slug}</code>
                      </button>
                    </td>
                    <td>{LANGUAGE_LABELS[r.language as Language] ?? r.language}</td>
                    <td>
                      <span
                        className={`verdict-badge ${
                          r.verdict === "Accepted"
                            ? "ok"
                            : r.verdict === "Wrong Answer"
                              ? "err"
                              : "warn"
                        }`}
                      >
                        {r.verdict}
                      </span>
                    </td>
                    <td style={{ textAlign: "right" }}>{r.runtime_ms} ms</td>
                    <td style={{ textAlign: "right" }}>{r.hints_used}</td>
                    <td
                      style={{
                        textAlign: "right",
                        color:
                          r.points > 0 ? "var(--green)" : "var(--text-dim)",
                        fontWeight: r.points > 0 ? 600 : 400,
                      }}
                    >
                      {r.points > 0 ? `+${r.points}` : "—"}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>

        {rows && rows.length > 500 && (
          <div className="history-footnote">
            Showing 500 most-recent submissions. Exported JSON contains all{" "}
            {rows.length}.
          </div>
        )}
      </div>
    </div>
  );
}

function formatTimeAgo(ts: string): string {
  // `ts` may be SQLite-style "YYYY-MM-DD HH:MM:SS" (no timezone) or ISO "…T…Z".
  const iso = ts.includes("T") ? ts : ts.replace(" ", "T") + "Z";
  const then = Date.parse(iso);
  if (!Number.isFinite(then)) return ts;
  const diffSec = Math.floor((Date.now() - then) / 1000);
  if (diffSec < 60) return `${Math.max(diffSec, 0)}s ago`;
  if (diffSec < 3600) return `${Math.floor(diffSec / 60)}m ago`;
  if (diffSec < 86_400) return `${Math.floor(diffSec / 3600)}h ago`;
  if (diffSec < 604_800) return `${Math.floor(diffSec / 86_400)}d ago`;
  return new Date(then).toLocaleDateString();
}
