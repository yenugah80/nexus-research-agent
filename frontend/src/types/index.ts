export type AgentStatus =
  | "planning"
  | "researching"
  | "analyzing"
  | "synthesizing"
  | "complete"
  | "error";

export interface ToolCall {
  tool_name: string;
  input: Record<string, unknown>;
  output?: unknown;
  duration_ms?: number;
}

export interface AgentEvent {
  event_type: string;
  agent: string;
  status: AgentStatus;
  content?: string;
  tool_call?: ToolCall;
  sources?: Array<{ title: string; url: string; relevance?: string }>;
}

export interface ResearchTask {
  id: string;
  agent: "researcher" | "analyst";
  query: string;
  context: string;
}

export interface StreamEvent {
  type:
    | "session"
    | "status"
    | "plan"
    | "agent_event"
    | "report_token"
    | "complete"
    | "error";
  data: Record<string, unknown>;
}
