"""What the HyperMemory hooks share: which prompts are turns, and where the current turn starts.

A turn starts at the last prompt the user typed. Background-task notifications,
app status notes and events, compaction summaries and tool results are not
turns. A prompt of at most 80 characters that is only a greeting or an
acknowledgement needs no memory work.
"""
import json
import re

ACKNOWLEDGEMENTS = {"hey", "hello", "hi", "howdy", "thanks", "thank you", "okay", "ok", "got it"}


def is_lightweight(text):
    """True for a short prompt that is only a greeting or an acknowledgement, such as "thanks" or "ok"."""
    words = re.sub(r"[^a-z ]+", " ", text.lower()).split()
    return len(text.strip()) <= 80 and bool(words) and " ".join(words) in ACKNOWLEDGEMENTS


# Messages the client adds on its own (background-task results, app status notes and
# events, interruption markers), not prompts the user typed.
NOTIFICATION_TAGS = (
    "<task-notification>",
    "<system-reminder>",
    "<side-sessions-event>",
    "<ci-monitor-event>",
    "[Request interrupted by user",
)


def is_notification(text):
    """True for a message the client added on its own rather than one the user typed."""
    return text.lstrip().startswith(NOTIFICATION_TAGS)


def user_text(message):
    """The text of a user message, or None when the message carries tool results instead of a prompt."""
    content = message.get("content")
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        if any(part.get("type") == "tool_result" for part in content):
            return None
        return " ".join(part.get("text", "") for part in content if part.get("type") == "text")
    return None


def read_transcript(path):
    """Every entry of the local JSONL conversation transcript at `path`; unreadable lines are skipped."""
    entries = []
    with open(path, encoding="utf-8") as transcript:
        for line in transcript:
            try:
                entries.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return entries


def current_turn(entries):
    """Return (prompt text, entries after it) for the last user-typed prompt, or (None, [])."""
    start = None
    for index, entry in enumerate(entries):
        if entry.get("type") != "user" or entry.get("isMeta") or entry.get("isCompactSummary"):
            continue
        text = user_text(entry.get("message") or {})
        if text and text.strip() and not is_notification(text):
            start = index
    if start is None:
        return None, []
    return user_text(entries[start]["message"]), entries[start + 1:]


def tool_calls(entries):
    """Yield the name of every tool the assistant called in these entries."""
    for entry in entries:
        if entry.get("type") != "assistant":
            continue
        for part in (entry.get("message") or {}).get("content") or []:
            if part.get("type") == "tool_use":
                yield part.get("name", "")
