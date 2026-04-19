import { invoke } from "@tauri-apps/api/core";
import type {
  HintBundle,
  ImportReport,
  Problem,
  ProblemSetDetail,
  ProblemSetSummary,
  ProblemSummary,
  RunReport,
  SolutionBundle,
  Stats,
  Submission,
  SubmissionRecord,
  TestCase,
  ToolchainStatus,
} from "./types";

export const api = {
  listProblems: () => invoke<ProblemSummary[]>("list_problems"),
  getProblem: (slug: string) => invoke<Problem | null>("get_problem", { slug }),
  getSampleTests: (problemId: number) =>
    invoke<TestCase[]>("get_sample_tests", { problemId }),
  saveDraft: (problemId: number, language: string, source: string) =>
    invoke<void>("save_draft", { problemId, language, source }),
  loadDraft: (problemId: number, language: string) =>
    invoke<string | null>("load_draft", { problemId, language }),
  listSubmissions: (problemId: number) =>
    invoke<Submission[]>("list_submissions", { problemId }),
  detectToolchains: () => invoke<ToolchainStatus>("detect_toolchains"),
  getSolution: (slug: string) =>
    invoke<SolutionBundle>("get_solution", { slug }),
  getHints: (slug: string) => invoke<HintBundle>("get_hints", { slug }),
  listProblemSets: () => invoke<ProblemSetSummary[]>("list_problem_sets"),
  getProblemSet: (slug: string) =>
    invoke<ProblemSetDetail | null>("get_problem_set", { slug }),
  runCode: (args: {
    problemId: number;
    language: string;
    source: string;
    runAllTests: boolean;
    customInput?: string | null;
    hintsUsed?: number;
  }) =>
    invoke<RunReport>("run_code", {
      problemId: args.problemId,
      language: args.language,
      source: args.source,
      runAllTests: args.runAllTests,
      customInput: args.customInput ?? null,
      hintsUsed: args.hintsUsed ?? 0,
    }),
  getStats: () => invoke<Stats>("get_stats"),
  listAllSubmissions: () => invoke<SubmissionRecord[]>("list_all_submissions"),
  exportHistory: () => invoke<string>("export_history"),
  importHistory: (json: string) => invoke<ImportReport>("import_history", { json }),
};
