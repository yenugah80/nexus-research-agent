"use client";

import { useState, useRef, useCallback } from "react";
import { streamResearch } from "@/lib/api";
import { AgentTrace } from "./AgentTrace";
import { SourceCard } from "./SourceCard";
import type { AgentEvent, ResearchTask, StreamEvent } from "@/types";

const EXAMPLE_QUERIES = [
  "What are the latest advances in multimodal LLMs in 2024?",
  "Compare transformer attention vs state space models like Mamba",
  "How does RAG differ from fine-tuning for domain adaptation?",
];

export function ResearchPanel() {
  const [query, setQuery] = useState("");
  const [sessionId, setSessionId] = useState<string | undefined>();
  const [isStreaming, setIsStreaming] = useState(false);
  const [report, setReport] = useState("");
  const [tasks, setTasks] = useState<ResearchTask[]>([]);
  const [events, setEvents] = useState<AgentEvent[]>([]);
  const [sources, setSources] = useState<Array<{ title: string; url: string }>>([]);
  const [error, setError] = useState("");
  const abortRef = useRef<AbortController | null>(null);

  const handleSubmit = useCallback(async () => {
    if (!query.trim() || isStreaming) return;

    setIsStreaming(true);
    setReport("");
    setTasks([]);
    setEvents([]);
    setSources([]);
    setError("");

    try {
      for await (const event of streamResearch(query, sessionId)) {
        handleStreamEvent(event);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unknown error");
    } finally {
      setIsStreaming(false);
    }
  }, [query, sessionId, isStreaming]);

  const handleStreamEvent = (event: StreamEvent) => {
    switch (event.type) {
      case "session":
        setSessionId(event.data.session_id as string);
        break;
      case "plan":
        setTasks((event.data.tasks as ResearchTask[]) ?? []);
        break;
      case "agent_event": {
        const ae = event.data as unknown as AgentEvent;
        setEvents((prev) => [...prev, ae]);
        break;
      }
      case "report_token":
        setReport((prev) => prev + (event.data.text as string));
        break;
      case "complete": {
        const completionSources = (event.data.sources as Array<{ title: string; url: string }>) ?? [];
        setSources(completionSources);
        break;
      }
      case "error":
        setError(event.data.message as string);
        break;
    }
  };

  return (
    <div className="min-h-screen bg-[var(--bg)] text-[var(--text)]">
      {/* Header */}
      <header className="border-b border-[var(--border)] px-6 py-4 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 rounded-lg bg-violet-600 flex items-center justify-center text-white font-bold">N</div>
          <span className="font-semibold text-lg">Nexus</span>
          <span className="text-xs text-[var(--muted)] border border-[var(--border)] rounded px-2 py-0.5">Research Intelligence</span>
        </div>
        {sessionId && (
          <span className="text-xs font-mono text-[var(--muted)]">Session: {sessionId.slice(0, 8)}</span>
        )}
      </header>

      <div className="max-w-5xl mx-auto px-6 py-8 space-y-6">
        {/* Query Input */}
        <div className="space-y-3">
          <div className="relative">
            <textarea
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter" && (e.metaKey || e.ctrlKey)) handleSubmit();
              }}
              placeholder="Ask a research question... (⌘+Enter to submit)"
              rows={3}
              disabled={isStreaming}
              className="w-full rounded-xl border border-[var(--border)] bg-[var(--surface)] px-4 py-3 text-sm resize-none outline-none focus:border-violet-500 transition-colors disabled:opacity-50 placeholder:text-[var(--muted)]"
            />
            <button
              onClick={handleSubmit}
              disabled={!query.trim() || isStreaming}
              className="absolute bottom-3 right-3 px-4 py-1.5 rounded-lg bg-violet-600 hover:bg-violet-500 disabled:opacity-40 disabled:cursor-not-allowed text-sm font-medium transition-colors"
            >
              {isStreaming ? "Researching..." : "Research →"}
            </button>
          </div>

          <div className="flex gap-2 flex-wrap">
            {EXAMPLE_QUERIES.map((q) => (
              <button
                key={q}
                onClick={() => setQuery(q)}
                className="text-xs px-3 py-1.5 rounded-full border border-[var(--border)] hover:border-violet-500/60 text-[var(--muted)] hover:text-[var(--text)] transition-colors"
              >
                {q.slice(0, 50)}…
              </button>
            ))}
          </div>
        </div>

        {error && (
          <div className="rounded-xl border border-red-500/30 bg-red-900/20 px-4 py-3 text-sm text-red-400">
            {error}
          </div>
        )}

        {/* Main layout: report + sidebar */}
        {(isStreaming || report || events.length > 0) && (
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {/* Report */}
            <div className="lg:col-span-2 space-y-4">
              <div className="rounded-xl border border-[var(--border)] bg-[var(--surface)] p-6 min-h-48">
                {!report && isStreaming && (
                  <div className="flex items-center gap-3 text-[var(--muted)] text-sm">
                    <span className="flex gap-1">
                      {[0, 1, 2].map((i) => (
                        <span key={i} className="thinking-dot w-2 h-2 rounded-full bg-violet-400 inline-block" />
                      ))}
                    </span>
                    Orchestrating research agents...
                  </div>
                )}
                {report && (
                  <div
                    className="prose-dark text-sm leading-relaxed whitespace-pre-wrap"
                    dangerouslySetInnerHTML={{ __html: simpleMarkdown(report) }}
                  />
                )}
              </div>

              {sources.length > 0 && (
                <div>
                  <h3 className="text-xs font-semibold text-[var(--muted)] uppercase tracking-wider mb-3">
                    Sources ({sources.length})
                  </h3>
                  <div className="grid grid-cols-2 gap-2">
                    {sources.map((s, i) => (
                      <SourceCard key={i} source={s} />
                    ))}
                  </div>
                </div>
              )}
            </div>

            {/* Sidebar: Agent Trace */}
            <div>
              <AgentTrace tasks={tasks} events={events} isStreaming={isStreaming} />
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

function simpleMarkdown(text: string): string {
  return text
    .replace(/^### (.+)$/gm, "<h3>$1</h3>")
    .replace(/^## (.+)$/gm, "<h2>$1</h2>")
    .replace(/^# (.+)$/gm, "<h1>$1</h1>")
    .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
    .replace(/`([^`]+)`/g, "<code>$1</code>")
    .replace(/\n/g, "<br/>");
}
