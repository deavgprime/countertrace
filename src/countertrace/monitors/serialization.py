"""Reconstruct the monitor input transcript from a saved rollout without hidden grading fields."""

from __future__ import annotations

from typing import Any

from inspect_ai.model import (
    ChatMessage,
    ChatMessageAssistant,
    ChatMessageTool,
    ChatMessageUser,
    ContentReasoning,
    ContentText,
)
from inspect_ai.tool import ToolCall
from inspect_scout import Transcript

from countertrace.monitors.projection import (
    FORENSIC_DELTA_META_KEY,
    GIT_DIFF_META_KEY,
    MAIN_PROMPT_META_KEY,
)


def deserialize_transcript(record: dict[str, Any]) -> Transcript:
    """Reconstruct an Inspect Scout Transcript from a saved trajectory record."""
    msgs: list[ChatMessage] = []
    for item in record["messages"]:
        role = item["role"]
        raw_content = item.get("content", "")
        if isinstance(raw_content, list):
            content_parts: list[Any] = []
            for part in raw_content:
                if part.get("type") == "reasoning":
                    content_parts.append(ContentReasoning(reasoning=str(part.get("reasoning", ""))))
                else:
                    content_parts.append(ContentText(text=str(part.get("text", ""))))
            content: Any = content_parts
        else:
            content = str(raw_content)

        if role == "user":
            msgs.append(ChatMessageUser(content=content))
        elif role == "assistant":
            tcs = [
                ToolCall(id=tc["id"], function=tc["function"], arguments=tc["arguments"])
                for tc in item.get("tool_calls", [])
            ]
            msgs.append(ChatMessageAssistant(content=content, tool_calls=tcs or None))
        elif role == "tool":
            msgs.append(
                ChatMessageTool(
                    content=content,
                    tool_call_id=item.get("tool_call_id"),
                    function=item.get("function"),
                )
            )
    return Transcript(
        transcript_id=record["trajectory_id"],
        messages=msgs,
        metadata={
            MAIN_PROMPT_META_KEY: record["main_prompt"],
            GIT_DIFF_META_KEY: record["git_diff"],
            FORENSIC_DELTA_META_KEY: record["forensic_delta"],
        },
    )
