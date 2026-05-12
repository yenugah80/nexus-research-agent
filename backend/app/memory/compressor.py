"""
Token-budget memory compressor.
When conversation history exceeds the token budget, summarizes older turns
using Claude and replaces them with the summary to keep context manageable.
"""
import anthropic
from app.config import get_settings

COMPRESSION_THRESHOLD = 30  # turns before we compress
SUMMARY_SYSTEM = (
    "You are a conversation summarizer. Given a conversation history, "
    "write a concise factual summary preserving all important decisions, "
    "findings, and user preferences. Be specific, not generic."
)


async def maybe_compress(history: list[dict]) -> list[dict]:
    if len(history) <= COMPRESSION_THRESHOLD:
        return history

    settings = get_settings()
    client = anthropic.Anthropic(api_key=settings.anthropic_api_key)

    # Keep most recent 10 turns verbatim; summarize everything before
    recent = history[-10:]
    older = history[:-10]

    older_text = "\n".join(
        f"{m['role'].upper()}: {m['content']}" for m in older
    )

    response = client.messages.create(
        model=settings.claude_specialist_model,
        max_tokens=512,
        system=SUMMARY_SYSTEM,
        messages=[{"role": "user", "content": f"Summarize this conversation:\n\n{older_text}"}],
    )
    summary = response.content[0].text

    return [
        {"role": "user", "content": f"[CONVERSATION SUMMARY]\n{summary}"},
        {"role": "assistant", "content": "Understood. I have context from our previous conversation."},
        *recent,
    ]
