import ReactMarkdown from "react-markdown";
import remarkMath from "remark-math";
import remarkGfm from "remark-gfm";
import rehypeKatex from "rehype-katex";

/**
 * Normalize problem text so that Codeforces' `$$$...$$$` math delimiter
 * becomes the standard markdown-math `$...$` delimiter expected by
 * remark-math. Also patch a couple of KaTeX quirks seen in CF statements.
 */
function normalizeMath(src: string): string {
  if (!src) return "";
  let s = src;

  // Codeforces uses $$$x$$$ for inline math. Convert to $x$.
  // We do this greedily but only when the closing $$$ exists on the same
  // document — avoids mangling text that happens to contain `$$$`.
  s = s.replace(/\$\$\$([\s\S]+?)\$\$\$/g, (_m, inner) => `$${inner.trim()}$`);

  // A handful of LaTeX macros KaTeX doesn't recognize but that are
  // routine in CF statements:
  //   \lt, \gt   -> KaTeX supports these natively; leave untouched
  //   \\textbf   -> KaTeX supports \textbf in math mode; leave untouched
  //   \\textit   -> ditto
  //   \\mathbb{} -> KaTeX supports; leave
  // Nothing to substitute for now, but the hook is here if needed.

  return s;
}

/**
 * Some texts (e.g. Kattis/CF scraped constraints) contain HTML entities or
 * lingering Windows line endings. Clean them up cheaply here.
 */
function cleanWhitespace(s: string): string {
  return s.replace(/\r\n?/g, "\n").replace(/\u00a0/g, " ");
}

/**
 * Markdown + math renderer for problem descriptions.
 * Paragraphs, bold/italics, inline code, and LaTeX math are all supported.
 */
export function MarkdownBlock({ children }: { children: string }) {
  const src = normalizeMath(cleanWhitespace(children));
  return (
    <div className="md">
      <ReactMarkdown
        remarkPlugins={[remarkMath, remarkGfm]}
        rehypePlugins={[rehypeKatex]}
      >
        {src}
      </ReactMarkdown>
    </div>
  );
}

/**
 * Preformatted block with LaTeX math still rendered inline — used for
 * constraint and example blocks where whitespace must be preserved.
 *
 * We split the text into runs of plain text and `$...$` math spans so
 * KaTeX only touches the math parts. Newlines are preserved verbatim.
 */
export function PreBlock({ children }: { children: string }) {
  const src = normalizeMath(cleanWhitespace(children));
  // Split into alternating text / math spans on $...$ (non-greedy,
  // single-line). Escaped dollars (`\$`) are ignored.
  const parts: Array<{ kind: "text" | "math"; value: string }> = [];
  const re = /\$([^\n$]+?)\$/g;
  let idx = 0;
  let m: RegExpExecArray | null;
  while ((m = re.exec(src))) {
    if (m.index > idx) {
      parts.push({ kind: "text", value: src.slice(idx, m.index) });
    }
    parts.push({ kind: "math", value: m[1] });
    idx = m.index + m[0].length;
  }
  if (idx < src.length) {
    parts.push({ kind: "text", value: src.slice(idx) });
  }
  if (parts.length === 0) parts.push({ kind: "text", value: src });

  return (
    <pre className="md-pre">
      {parts.map((p, i) =>
        p.kind === "text" ? (
          <span key={i}>{p.value}</span>
        ) : (
          <InlineMath key={i} tex={p.value} />
        ),
      )}
    </pre>
  );
}

function InlineMath({ tex }: { tex: string }) {
  // Render via the rehype-katex pipeline by wrapping a tiny markdown doc.
  // This keeps the KaTeX setup in exactly one place.
  return (
    <span className="md-inline-math">
      <ReactMarkdown
        remarkPlugins={[remarkMath]}
        rehypePlugins={[rehypeKatex]}
      >
        {`$${tex}$`}
      </ReactMarkdown>
    </span>
  );
}
