use anyhow::{anyhow, Context, Result};
use serde::{Deserialize, Serialize};
use std::io::Write;
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};
use std::time::{Duration, Instant};

#[derive(Debug, Serialize, Deserialize, Clone, Copy, PartialEq, Eq)]
#[serde(rename_all = "lowercase")]
pub enum Language {
    Python,
    C,
    Cpp,
    Java,
}

impl Language {
    pub fn from_str(s: &str) -> Option<Self> {
        match s.to_lowercase().as_str() {
            "python" | "py" => Some(Self::Python),
            "c" => Some(Self::C),
            "cpp" | "c++" | "cxx" => Some(Self::Cpp),
            "java" => Some(Self::Java),
            _ => None,
        }
    }
}

#[derive(Debug, Serialize, Deserialize, Clone)]
pub struct TestResult {
    pub case_index: usize,
    pub passed: bool,
    pub input: String,
    pub expected: String,
    pub actual: String,
    pub stderr: String,
    pub runtime_ms: u128,
    pub verdict: String,
}

#[derive(Debug, Serialize, Deserialize, Clone)]
pub struct RunReport {
    pub verdict: String,
    pub compile_error: Option<String>,
    pub results: Vec<TestResult>,
    pub total_runtime_ms: u128,
    /// Points awarded by this run, if any. Non-zero only on the first
    /// Accepted submission for a given problem.
    #[serde(default)]
    pub points_awarded: i64,
    /// The user's total points after this submission.
    #[serde(default)]
    pub total_points: i64,
}

#[derive(Debug, Serialize, Deserialize, Clone)]
pub struct CaseInput {
    pub input: String,
    pub expected: String,
}

pub fn run_all(
    lang: Language,
    source: &str,
    cases: &[CaseInput],
    time_limit_ms: u64,
    workdir: &Path,
) -> Result<RunReport> {
    std::fs::create_dir_all(workdir).context("create workdir")?;
    let compiled = match compile(lang, source, workdir) {
        Ok(c) => c,
        Err(e) => {
            return Ok(RunReport {
                verdict: "Compile Error".into(),
                compile_error: Some(e.to_string()),
                results: vec![],
                total_runtime_ms: 0,
                points_awarded: 0,
                total_points: 0,
            });
        }
    };

    let mut results = Vec::with_capacity(cases.len());
    let mut verdict = "Accepted".to_string();
    let mut total = 0u128;

    for (i, case) in cases.iter().enumerate() {
        let r = execute_once(&compiled, &case.input, time_limit_ms)?;
        total += r.runtime_ms;
        let passed = r.timed_out == false
            && r.exit_ok
            && outputs_match(&r.stdout, &case.expected);
        let case_verdict = if r.timed_out {
            "Time Limit Exceeded"
        } else if !r.exit_ok {
            "Runtime Error"
        } else if passed {
            "Accepted"
        } else {
            "Wrong Answer"
        };
        if verdict == "Accepted" && case_verdict != "Accepted" {
            verdict = case_verdict.to_string();
        }
        results.push(TestResult {
            case_index: i,
            passed,
            input: case.input.clone(),
            expected: case.expected.clone(),
            actual: r.stdout,
            stderr: r.stderr,
            runtime_ms: r.runtime_ms,
            verdict: case_verdict.to_string(),
        });
    }

    Ok(RunReport {
        verdict,
        compile_error: None,
        results,
        total_runtime_ms: total,
        points_awarded: 0,
        total_points: 0,
    })
}

fn normalize(s: &str) -> String {
    s.lines()
        .map(|l| l.trim_end().to_string())
        .collect::<Vec<_>>()
        .join("\n")
        .trim_end()
        .to_string()
}

/// Compare actual vs expected output with two passes:
///
/// 1. Line- and whitespace-normalized exact string match (fast, strict).
/// 2. Fallback numeric-tolerance comparison: if both outputs tokenize into
///    the same number of whitespace-separated tokens and every token on
///    both sides parses as an `f64`, compare pairwise with a small abs+rel
///    tolerance. This lets floating-point problems work across languages
///    without every solution having to agree on ULPs.
///
/// Non-numeric tokens (e.g. "YES", "Fizz") cause the numeric fallback to
/// bail out, preserving strict comparison for string problems.
fn outputs_match(actual: &str, expected: &str) -> bool {
    let a = normalize(actual);
    let e = normalize(expected);
    if a == e {
        return true;
    }
    let at: Vec<&str> = a.split_ascii_whitespace().collect();
    let et: Vec<&str> = e.split_ascii_whitespace().collect();
    if at.len() != et.len() || at.is_empty() {
        return false;
    }
    const ABS_TOL: f64 = 1e-6;
    const REL_TOL: f64 = 1e-4;
    for (aa, ee) in at.iter().zip(et.iter()) {
        match (aa.parse::<f64>(), ee.parse::<f64>()) {
            (Ok(av), Ok(ev)) => {
                if !av.is_finite() || !ev.is_finite() {
                    if av != ev {
                        return false;
                    }
                    continue;
                }
                let diff = (av - ev).abs();
                let tol = ABS_TOL.max(REL_TOL * av.abs().max(ev.abs()));
                if diff > tol {
                    return false;
                }
            }
            _ => return false,
        }
    }
    true
}

#[cfg(test)]
mod compare_tests {
    use super::outputs_match;

    #[test]
    fn exact_string_match() {
        assert!(outputs_match("YES\n", "YES\n"));
        assert!(outputs_match("1 2 3\n", "1 2 3\n"));
    }

    #[test]
    fn trailing_whitespace_tolerated() {
        assert!(outputs_match("1 2 3   \n", "1 2 3\n"));
        assert!(outputs_match("hello\n\n", "hello\n"));
    }

    #[test]
    fn numeric_tolerance_accepts_small_drift() {
        assert!(outputs_match("0.500001\n", "0.5\n"));
        assert!(outputs_match(
            "0.333333 0.666667 1.000000\n",
            "0.333333 0.666666 1.0\n"
        ));
    }

    #[test]
    fn numeric_tolerance_rejects_large_drift() {
        assert!(!outputs_match("0.6\n", "0.5\n"));
        assert!(!outputs_match("1 3\n", "1 2\n"));
    }

    #[test]
    fn string_mismatches_do_not_fall_through_to_numeric() {
        assert!(!outputs_match("YES\n", "NO\n"));
        assert!(!outputs_match("1 FOO\n", "1 BAR\n"));
    }

    #[test]
    fn different_token_counts_fail() {
        assert!(!outputs_match("1 2 3\n", "1 2\n"));
    }

    #[test]
    fn negative_zero_matches_zero() {
        assert!(outputs_match("-0.0\n", "0.0\n"));
    }
}

struct Compiled {
    cmd: String,
    args: Vec<String>,
    cwd: PathBuf,
}

fn compile(lang: Language, source: &str, workdir: &Path) -> Result<Compiled> {
    match lang {
        Language::Python => {
            let src_path = workdir.join("solution.py");
            std::fs::write(&src_path, source)?;
            let py = find_python()?;
            Ok(Compiled {
                cmd: py,
                args: vec![src_path.to_string_lossy().to_string()],
                cwd: workdir.to_path_buf(),
            })
        }
        Language::C => {
            let src_path = workdir.join("solution.c");
            std::fs::write(&src_path, source)?;
            let bin = workdir.join(if cfg!(windows) { "solution.exe" } else { "solution" });
            let cc = which_any(&["gcc", "clang", "cc"])
                .ok_or_else(|| anyhow!("No C compiler found (need gcc/clang)"))?;
            let output = Command::new(&cc)
                .args([
                    "-O2",
                    "-std=c11",
                    src_path.to_string_lossy().as_ref(),
                    "-o",
                    bin.to_string_lossy().as_ref(),
                ])
                .output()?;
            if !output.status.success() {
                return Err(anyhow!(
                    "{}",
                    String::from_utf8_lossy(&output.stderr)
                ));
            }
            Ok(Compiled {
                cmd: bin.to_string_lossy().to_string(),
                args: vec![],
                cwd: workdir.to_path_buf(),
            })
        }
        Language::Cpp => {
            let src_path = workdir.join("solution.cpp");
            std::fs::write(&src_path, source)?;
            let bin = workdir.join(if cfg!(windows) { "solution.exe" } else { "solution" });
            let cxx = which_any(&["g++", "clang++", "c++"])
                .ok_or_else(|| anyhow!("No C++ compiler found (need g++/clang++)"))?;
            let output = Command::new(&cxx)
                .args([
                    "-O2",
                    "-std=c++17",
                    src_path.to_string_lossy().as_ref(),
                    "-o",
                    bin.to_string_lossy().as_ref(),
                ])
                .output()?;
            if !output.status.success() {
                return Err(anyhow!(
                    "{}",
                    String::from_utf8_lossy(&output.stderr)
                ));
            }
            Ok(Compiled {
                cmd: bin.to_string_lossy().to_string(),
                args: vec![],
                cwd: workdir.to_path_buf(),
            })
        }
        Language::Java => {
            let class_name = extract_java_class(source).unwrap_or_else(|| "Main".to_string());
            let src_path = workdir.join(format!("{}.java", class_name));
            std::fs::write(&src_path, source)?;
            let javac = which_any(&["javac"])
                .ok_or_else(|| anyhow!("javac not found (install a JDK)"))?;
            let output = Command::new(&javac)
                .current_dir(workdir)
                .arg(src_path.to_string_lossy().as_ref())
                .output()?;
            if !output.status.success() {
                return Err(anyhow!(
                    "{}",
                    String::from_utf8_lossy(&output.stderr)
                ));
            }
            let java = which_any(&["java"])
                .ok_or_else(|| anyhow!("java not found (install a JDK)"))?;
            Ok(Compiled {
                cmd: java,
                args: vec!["-cp".into(), ".".into(), class_name],
                cwd: workdir.to_path_buf(),
            })
        }
    }
}

fn extract_java_class(src: &str) -> Option<String> {
    for line in src.lines() {
        let t = line.trim();
        if let Some(rest) = t.strip_prefix("public class ") {
            let name: String = rest
                .chars()
                .take_while(|c| c.is_alphanumeric() || *c == '_')
                .collect();
            if !name.is_empty() {
                return Some(name);
            }
        }
    }
    for line in src.lines() {
        let t = line.trim();
        if let Some(rest) = t.strip_prefix("class ") {
            let name: String = rest
                .chars()
                .take_while(|c| c.is_alphanumeric() || *c == '_')
                .collect();
            if !name.is_empty() {
                return Some(name);
            }
        }
    }
    None
}

struct ExecOut {
    stdout: String,
    stderr: String,
    exit_ok: bool,
    timed_out: bool,
    runtime_ms: u128,
}

fn execute_once(c: &Compiled, stdin_data: &str, time_limit_ms: u64) -> Result<ExecOut> {
    let start = Instant::now();
    let mut child = Command::new(&c.cmd)
        .args(&c.args)
        .current_dir(&c.cwd)
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()
        .with_context(|| format!("failed to spawn {}", c.cmd))?;

    if let Some(mut stdin) = child.stdin.take() {
        let _ = stdin.write_all(stdin_data.as_bytes());
    }

    let timeout = Duration::from_millis(time_limit_ms);
    let deadline = start + timeout;
    loop {
        match child.try_wait()? {
            Some(status) => {
                let output = child.wait_with_output()?;
                return Ok(ExecOut {
                    stdout: String::from_utf8_lossy(&output.stdout).to_string(),
                    stderr: String::from_utf8_lossy(&output.stderr).to_string(),
                    exit_ok: status.success(),
                    timed_out: false,
                    runtime_ms: start.elapsed().as_millis(),
                });
            }
            None => {
                if Instant::now() >= deadline {
                    let _ = child.kill();
                    let output = child.wait_with_output().ok();
                    return Ok(ExecOut {
                        stdout: output
                            .as_ref()
                            .map(|o| String::from_utf8_lossy(&o.stdout).to_string())
                            .unwrap_or_default(),
                        stderr: output
                            .as_ref()
                            .map(|o| String::from_utf8_lossy(&o.stderr).to_string())
                            .unwrap_or_default(),
                        exit_ok: false,
                        timed_out: true,
                        runtime_ms: time_limit_ms as u128,
                    });
                }
                std::thread::sleep(Duration::from_millis(10));
            }
        }
    }
}

fn find_python() -> Result<String> {
    which_any(&["python3", "python"]).ok_or_else(|| anyhow!("No Python interpreter found"))
}

fn which_any(names: &[&str]) -> Option<String> {
    for name in names {
        if let Ok(output) = Command::new(if cfg!(windows) { "where" } else { "which" })
            .arg(name)
            .output()
        {
            if output.status.success() {
                let s = String::from_utf8_lossy(&output.stdout);
                if let Some(first) = s.lines().next() {
                    let t = first.trim();
                    if !t.is_empty() {
                        return Some(t.to_string());
                    }
                }
            }
        }
    }
    None
}

#[derive(Debug, Serialize, Deserialize, Clone)]
pub struct ToolchainStatus {
    pub python: Option<String>,
    pub c: Option<String>,
    pub cpp: Option<String>,
    pub java: Option<String>,
}

pub fn detect_toolchains() -> ToolchainStatus {
    ToolchainStatus {
        python: which_any(&["python3", "python"]),
        c: which_any(&["gcc", "clang", "cc"]),
        cpp: which_any(&["g++", "clang++", "c++"]),
        java: which_any(&["javac"]).and(which_any(&["java"])),
    }
}
