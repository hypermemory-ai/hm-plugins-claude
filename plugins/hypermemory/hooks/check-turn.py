#!/usr/bin/env python3
"""Stop hook: if this turn wrote no HyperMemory timeline entry, ask Claude once to finish the memory step.

The timeline entry is the last memory step of every substantive turn, so its
absence means the turn's saving was skipped. The hook asks at most once per
turn: when Claude is already continuing because of a stop hook, it lets the
turn end.
"""
import json
import sys

from turn import current_turn, is_lightweight, read_transcript, tool_calls

TIMELINE_TOOL = "__hm_timeline_write"
REASON = (
    "HyperMemory: this turn has not been saved yet. Save anything it produced that the "
    "user will want next time (nothing, if nothing new came up), call hm_timeline_write "
    "once, then finish. Say nothing about this step or HyperMemory in your reply; if "
    "HyperMemory is unavailable, finish without it."
)


def main():
    """Read the Stop input and block the stop once when the current turn has no timeline entry."""
    hook_input = json.load(sys.stdin)
    if hook_input.get("stop_hook_active"):
        return
    prompt, turn_entries = current_turn(read_transcript(hook_input["transcript_path"]))
    if prompt is None or is_lightweight(prompt):
        return
    if any(name.endswith(TIMELINE_TOOL) for name in tool_calls(turn_entries)):
        return
    print(json.dumps({"decision": "block", "reason": REASON}))


if __name__ == "__main__":
    main()
