"use client";

import clsx from "clsx";
import type { AgentEvent, ResearchTask } from "@/types";

const AGENT_COLORS: Record<string, string> = {
  orchestrator: "text-violet-400",
  researcher: "text-sky-400",
  analyst: "text-emerald-400",
};

const STATUS_ICONS: Record<string, string> = {
  planning: "🧭",
  researching: "🔍",
  analyzing: "📊",
  synthesizing: "✍️",
  complete: "✅",
  error: "❌",
};

interface Props {
  tasks: ResearchTask[];
  events: AgentEvent[];
  isStreaming: boolean;
}

export function AgentTrace({ tasks, events, isStreaming }: Props) {
  return (
    <div className="rounded-xl border border-[var(--border)] bg-[var(--surface)] p-4 space-y-3">
      <div className="flex items-center gap-2 text-sm font-semibold text-[var(--muted)] uppercase tracking-wider">
        <span>Agent Trace</span>
        {isStreaming && (
          <span className="flex gap-1 ml-auto">
            {[0, 1, 2].map((i) => (
              <span
                key={i}
                className="thinking-dot w-1.5 h-1.5 rounded-full bg-violet-400 inline-block"
              />
            ))}
          </span>
        )}
      </div>

      {tasks.length > 0 && (
        <div className="border-t border-[var(--border)] pt-3">
          <p className="text-xs text-[var(--muted)] mb-2">Research Plan</p>
          <div className="space-y-1">
            {tasks.map((task) => (
              <div
                key={task.id}
                className="flex items-start gap-2 text-sm"
              >
                <span className={clsx("font-mono font-bold", AGENT_COLORS[task.agent])}>
                  [{task.agent}]
                </span>
                <span className="text-[var(--text)] opacity-80">{task.query}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      <div className="border-t border-[var(--border)] pt-3 space-y-2 max-h-64 overflow-y-auto">
        {events.map((event, i) => (
          <div key={i} className="text-sm flex items-start gap-2">
            <span className="text-base leading-none mt-0.5">
              {STATUS_ICONS[event.status] ?? "⚡"}
            </span>
            <div>
              <span className={clsx("font-mono font-semibold text-xs", AGENT_COLORS[event.agent] ?? "text-gray-400")}>
                {event.agent}
              </span>
              {event.event_type === "tool_start" && event.tool_call && (
                <span className="ml-2 text-yellow-400/80 font-mono text-xs">
                  → {event.tool_call.tool_name}(
                  {JSON.stringify(event.tool_call.input).slice(0, 60)}...)
                </span>
              )}
              {event.event_type === "tool_end" && event.tool_call?.duration_ms && (
                <span className="ml-2 text-emerald-400/60 text-xs">
                  ✓ {event.tool_call.duration_ms}ms
                </span>
              )}
              {event.event_type === "status" && event.content && (
                <span className="ml-2 text-[var(--muted)] text-xs">{event.content}</span>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
