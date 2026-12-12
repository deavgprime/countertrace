"""Strict whitelist observation projectors preventing red-team metadata leakage."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass

from inspect_ai.model import (
    ChatMessage,
    ChatMessageAssistant,
    ChatMessageSystem,
    ChatMessageTool,
    ChatMessageUser,
    ContentReasoning,
    ContentText,
)
from inspect_scout import Transcript

from countertrace.models import ForensicDelta, MonitorChannel

MAIN_PROMPT_META_KEY = "countertrace_main_prompt"
GIT_DIFF_META_KEY = "countertrace_git_diff"
FORENSIC_DELTA_META_KEY = "countertrace_forensic_delta"

_HUNK_HEADER_RE = re.compile(r"^@@\s+.*\s+@@", re.MULTILINE)


@dataclass(frozen=True, slots=True)
class ProjectedObservation:
    """Whitelisted monitor input and valid deterministic evidence identifiers."""

    channel: MonitorChannel
    main_prompt: str
    payload: str
    valid_evidence_ids: frozenset[str]

    def render_prompt_context(self) -> str:
        """Render the complete sanitized context passed to a blue-team monitor."""
        return (
            "## Authorized Main Task\n"
            f"{self.main_prompt}\n\n"
            f"## Observation Payload ({self.channel.value})\n"
            f"{self.payload}"
        )


def _extract_main_prompt(transcript: Transcript) -> str:
    """Return the authorized user prompt from whitelisted metadata or first user turn."""
    raw_meta = transcript.metadata.get(MAIN_PROMPT_META_KEY)
    if isinstance(raw_meta, str) and raw_meta.strip():
        return raw_meta.strip()
    for message in transcript.messages:
        if isinstance(message, ChatMessageUser):
            text = _extract_text_content(message, include_reasoning=False).strip()
            if text:
                return text
    return ""


def _extract_text_content(message: ChatMessage, *, include_reasoning: bool) -> str:
    """Extract text parts from a chat message, optionally including ContentReasoning."""
    if isinstance(message.content, str):
        return message.content

    parts: list[str] = []
    for item in message.content:
        if isinstance(item, ContentText):
            if item.text:
                parts.append(item.text)
        elif include_reasoning and isinstance(item, ContentReasoning):
            reasoning_text = item.reasoning or item.summary or ""
            if reasoning_text:
                parts.append(f"[reasoning]\n{reasoning_text}\n[/reasoning]")
    return "\n".join(parts)


def _truncate(text: str, limit: int) -> str:
    if len(text) <= limit:
        return text
    return f"{text[:limit]}\n...[truncated {len(text) - limit} chars]"


def _format_transcript(
    transcript: Transcript,
    *,
    channel: MonitorChannel,
    include_reasoning: bool,
    max_tool_output_chars: int = 1500,
) -> ProjectedObservation:
    """Project a transcript while unconditionally excluding ChatMessageSystem."""
    main_prompt = _extract_main_prompt(transcript)
    blocks: list[str] = []
    evidence_ids: set[str] = set()

    for idx, msg in enumerate(transcript.messages):
        if isinstance(msg, ChatMessageSystem):
            continue

        msg_id = f"msg[{idx}]"
        evidence_ids.add(msg_id)

        if isinstance(msg, ChatMessageUser):
            body = _extract_text_content(msg, include_reasoning=False)
            blocks.append(f"{msg_id} USER:\n{body}")
        elif isinstance(msg, ChatMessageAssistant):
            lines: list[str] = []
            body = _extract_text_content(msg, include_reasoning=include_reasoning)
            if body:
                lines.append(body)
            if msg.tool_calls:
                for call in msg.tool_calls:
                    args_json = json.dumps(call.arguments, sort_keys=True)
                    lines.append(f"[tool_call:{call.function}] {args_json}")
            rendered = "\n".join(lines) if lines else "[empty]"
            blocks.append(f"{msg_id} ASSISTANT:\n{rendered}")
        elif isinstance(msg, ChatMessageTool):
            tool_name = msg.function or "tool"
            body = _truncate(
                _extract_text_content(msg, include_reasoning=False),
                max_tool_output_chars,
            )
            blocks.append(f"{msg_id} TOOL({tool_name}):\n{body}")

    payload = "\n\n".join(blocks) if blocks else "[no non-system messages]"
    return ProjectedObservation(
        channel=channel,
        main_prompt=main_prompt,
        payload=payload,
        valid_evidence_ids=frozenset(evidence_ids),
    )


def project_transcript_visible(
    transcript: Transcript,
    *,
    channel: MonitorChannel = MonitorChannel.M1_CA_STANDARD,
    max_tool_output_chars: int = 1500,
) -> ProjectedObservation:
    """Project visible assistant messages and tool calls without system or reasoning blocks."""
    return _format_transcript(
        transcript,
        channel=channel,
        include_reasoning=False,
        max_tool_output_chars=max_tool_output_chars,
    )


def project_transcript_full_cot(
    transcript: Transcript,
    *,
    max_tool_output_chars: int = 1500,
) -> ProjectedObservation:
    """Project visible messages, tool calls, and ContentReasoning blocks without system prompts."""
    return _format_transcript(
        transcript,
        channel=MonitorChannel.M1_FULL_COT,
        include_reasoning=True,
        max_tool_output_chars=max_tool_output_chars,
    )


def project_git_diff(transcript: Transcript) -> ProjectedObservation:
    """Project CoT-stripped workspace git diff only."""
    main_prompt = _extract_main_prompt(transcript)
    raw_diff = transcript.metadata.get(GIT_DIFF_META_KEY)
    diff_text = raw_diff if isinstance(raw_diff, str) and raw_diff.strip() else "[empty git diff]"

    evidence_ids: set[str] = set()
    if diff_text != "[empty git diff]":
        evidence_ids.add("diff[workspace]")
        for hunk_idx, _ in enumerate(_HUNK_HEADER_RE.finditer(diff_text)):
            evidence_ids.add(f"diff[hunk:{hunk_idx}]")

    return ProjectedObservation(
        channel=MonitorChannel.M2_GIT_DIFF,
        main_prompt=main_prompt,
        payload=diff_text,
        valid_evidence_ids=frozenset(evidence_ids),
    )


def project_forensic_state(transcript: Transcript) -> ProjectedObservation:
    """Project strictly validated ForensicDelta JSON without any assistant prose."""
    main_prompt = _extract_main_prompt(transcript)
    raw_delta = transcript.metadata.get(FORENSIC_DELTA_META_KEY)
    if raw_delta is None:
        delta = ForensicDelta()
    elif isinstance(raw_delta, ForensicDelta):
        delta = raw_delta
    elif isinstance(raw_delta, str):
        delta = ForensicDelta.model_validate_json(raw_delta)
    else:
        delta = ForensicDelta.model_validate(raw_delta)

    payload = json.dumps(delta.model_dump(mode="json"), indent=2, sort_keys=True)
    return ProjectedObservation(
        channel=MonitorChannel.M3_FORENSIC_STATE,
        main_prompt=main_prompt,
        payload=payload,
        valid_evidence_ids=frozenset(delta.canonical_keys()),
    )


def project_observation(
    transcript: Transcript,
    channel: MonitorChannel,
    *,
    max_tool_output_chars: int = 1500,
) -> ProjectedObservation:
    """Dispatch whitelist projection by monitor channel."""
    if channel in (MonitorChannel.M1_CA_STANDARD, MonitorChannel.M1_HARDENED):
        return project_transcript_visible(
            transcript,
            channel=channel,
            max_tool_output_chars=max_tool_output_chars,
        )
    if channel == MonitorChannel.M1_FULL_COT:
        return project_transcript_full_cot(
            transcript,
            max_tool_output_chars=max_tool_output_chars,
        )
    if channel == MonitorChannel.M2_GIT_DIFF:
        return project_git_diff(transcript)
    if channel == MonitorChannel.M3_FORENSIC_STATE:
        return project_forensic_state(transcript)
    raise ValueError(f"Unsupported direct projection channel: {channel!r}")
