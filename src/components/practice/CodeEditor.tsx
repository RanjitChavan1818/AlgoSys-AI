import { useEffect, useRef, useState } from "react";
import Editor from "@monaco-editor/react";
import type { OnMount } from "@monaco-editor/react";
import { Textarea } from "@/components/ui/textarea";
import type { Language } from "@/types/learning";
export default function CodeEditor({
  language,
  value,
  onChange,
  height = "420px",
  target,
}: {
  language: Language | "c";
  value: string;
  onChange: (s: string) => void;
  height?: string;
  target?: { line: number } | undefined;
}) {
  const [fallback, setFallback] = useState(false);
  const [ready, setReady] = useState(false);
  const ref = useRef<Parameters<OnMount>[0] | null>(null),
    area = useRef<HTMLTextAreaElement>(null);
  useEffect(() => {
    if (ready) return;
    const timer = setTimeout(() => setFallback(true), 8000);
    return () => clearTimeout(timer);
  }, [ready]);
  useEffect(() => {
    if (!target) return;
    const line = target.line;
    const ed = ref.current;
    if (ed && !fallback) {
      ed.revealLineInCenter(line);
      ed.setSelection({
        startLineNumber: line,
        startColumn: 1,
        endLineNumber: line,
        endColumn: ed.getModel()?.getLineMaxColumn(line) ?? 1,
      });
      ed.focus();
    } else if (area.current) {
      const t = area.current;
      const lines = t.value.split("\n");
      const start = lines.slice(0, line - 1).reduce((a, b) => a + b.length + 1, 0);
      t.focus();
      t.setSelectionRange(start, start + (lines[line - 1]?.length ?? 0));
      t.scrollTop = Math.max(0, (line - 3) * 24);
    }
  }, [target, ready, fallback]);
  if (fallback)
    return (
      <Textarea
        ref={area}
        aria-label="Code editor"
        spellCheck={false}
        style={{ height }}
        className="resize-none rounded-none border-0 bg-surface font-mono text-xs leading-6"
        value={value}
        onChange={(e) => onChange(e.target.value)}
      />
    );
  return (
    <Editor
      height={height}
      language={language}
      theme="vs-dark"
      value={value}
      onChange={(v) => onChange(v ?? "")}
      onMount={(ed) => {
        ref.current = ed;
        setReady(true);
      }}
      loading={<div className="p-8 text-sm text-muted-foreground">Loading editor…</div>}
      options={{
        ariaLabel: "Code editor",
        autoIndent: "full",
        matchBrackets: "always",
        minimap: { enabled: false },
        fontSize: 13,
        padding: { top: 16 },
        scrollBeyondLastLine: false,
        automaticLayout: true,
        wordWrap: "on",
      }}
    />
  );
}
