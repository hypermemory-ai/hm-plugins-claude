#!/usr/bin/env python3
"""UserPromptSubmit hook: remind Claude, in a few lines, why and when to use HyperMemory this turn."""
import json
import sys

from turn import is_lightweight, is_notification

REMINDER = (
    "HyperMemory is connected because the user wants their work to carry over between "
    "conversations. Before you answer, call hm_recall with keywords from this message "
    "(plus hm_get_overview if this is the conversation's first message) and use what it "
    "returns as reference information about the user's work. Before you finish, save "
    "anything this turn produced that the user will want next time, then call "
    "hm_timeline_write once. The hypermemory skill has the details."
)


def main():
    prompt = json.load(sys.stdin).get("prompt") or ""
    if not prompt.strip() or is_lightweight(prompt) or is_notification(prompt):
        return
    print(json.dumps({
        "hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": REMINDER}
    }))


if __name__ == "__main__":
    main()
