export type Difficulty = "Easy" | "Medium" | "Hard";

export interface ProblemSummary {
  id: number;
  slug: string;
  title: string;
  difficulty: Difficulty;
  topics: string[];
  company_tags: string[];
  solved: boolean;
  attempted: boolean;
}

export interface ProblemSetSummary {
  slug: string;
  name: string;
  description: string;
  category: string;
  icon: string;
  available_count: number;
  total_count: number;
  solved_count: number;
}

export interface ProblemSetDetail extends ProblemSetSummary {
  problem_slugs: string[];
}

export interface Problem {
  id: number;
  slug: string;
  title: string;
  difficulty: Difficulty;
  topics: string[];
  description: string;
  constraints: string;
  examples: string;
  starter_code: Record<string, string>;
  time_limit_ms: number;
  memory_limit_mb: number;
}

export interface TestCase {
  id: number;
  problem_id: number;
  input: string;
  expected_output: string;
  is_sample: boolean;
  ordering: number;
}

export interface TestResult {
  case_index: number;
  passed: boolean;
  input: string;
  expected: string;
  actual: string;
  stderr: string;
  runtime_ms: number;
  verdict: string;
}

export interface RunReport {
  verdict: string;
  compile_error: string | null;
  results: TestResult[];
  total_runtime_ms: number;
  points_awarded: number;
  total_points: number;
}

export interface Stats {
  total_points: number;
  solved_easy: number;
  solved_medium: number;
  solved_hard: number;
  solved_total: number;
  tier: string;
  next_tier: string | null;
  next_tier_at: number | null;
  progress_pct: number;
}

export interface ToolchainStatus {
  python: string | null;
  c: string | null;
  cpp: string | null;
  java: string | null;
}

export interface SolutionBundle {
  solutions: Record<string, string>;
  available: boolean;
  note: string;
}

export interface HintBundle {
  hints: string[];
  available: boolean;
  note: string;
}

export interface Submission {
  id: number;
  problem_id: number;
  language: string;
  source: string;
  verdict: string;
  runtime_ms: number;
  created_at: string;
  hints_used: number;
  points: number;
}

export interface SubmissionRecord {
  id: number;
  problem_slug: string;
  problem_title: string;
  difficulty: Difficulty;
  language: string;
  source: string;
  verdict: string;
  runtime_ms: number;
  hints_used: number;
  points: number;
  created_at: string;
}

export interface ImportReport {
  imported: number;
  skipped_duplicate: number;
  skipped_missing_problem: number;
  missing_slugs: string[];
  imported_points: number;
  schema: string;
}

export type Language = "python" | "c" | "cpp" | "java";

export const LANGUAGE_LABELS: Record<Language, string> = {
  python: "Python",
  c: "C",
  cpp: "C++",
  java: "Java",
};

export const MONACO_LANGUAGE: Record<Language, string> = {
  python: "python",
  c: "c",
  cpp: "cpp",
  java: "java",
};
