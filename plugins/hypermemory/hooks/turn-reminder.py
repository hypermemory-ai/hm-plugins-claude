#!/usr/bin/env python3
"""UserPromptSubmit hook: remind Claude, in a few lines, why and when to use HyperMemory this turn.

The reminder carries this conversation's id, which Claude cannot see on its own,
and the organization the project uses, read from the per-project bindings file.
"""
import json
import sys

from projects import NO_ORGANIZATION, ProjectsFileError, binding_for, project_root
from turn import is_lightweight, is_notification

REMINDER = (
    "HyperMemory is connected because the user wants their work to carry over between "
    "conversations. Before you answer, call hm_recall with keywords from this message "
    "(plus hm_get_overview if this is the conversation's first message) and use what it "
    "returns as reference information about the user's work. Before you finish, save "
    "anything this turn produced that the user will want next time, then call "
    "hm_timeline_write once. This conversation's session_id is {session_id}: pass it on "
    "every hm_recall and hm_store. {organization} Say nothing in your reply about "
    "HyperMemory, memory, recall, saving, the timeline or tokens unless the user asks "
    "about them; answer the subject. The hypermemory skill has the details."
)
BOUND = 'This project uses the organization "{name}": pass organization_id "{organization_id}" on every hm_recall.'
PERSONAL = 'This project uses personal memory only: pass organization_id "none" on every hm_recall.'
UNBOUND = (
    "This project has no organization chosen yet. If hm_recall reports organization_memory "
    "status selection_required, answer the message in full first, then end your reply by "
    "asking which of the organizations it lists this project belongs to, or none; pass no "
    "organization_id until they choose. The organization_id you pass after they answer is "
    "saved for this project."
)


def organization_line(cwd):
    """The reminder sentence naming the organization the project in `cwd` uses, or asking for one."""
    binding = binding_for(project_root(cwd))
    if binding is None:
        return UNBOUND
    if binding["organization_id"] == NO_ORGANIZATION:
        return PERSONAL
    return BOUND.format(**binding)


def main():
    """Read the UserPromptSubmit input and print the reminder as additional context."""
    hook_input = json.load(sys.stdin)
    prompt = hook_input.get("prompt") or ""
    if not prompt.strip() or is_lightweight(prompt) or is_notification(prompt):
        return
    try:
        organization = organization_line(hook_input["cwd"])
    except ProjectsFileError as exc:
        print(f"HyperMemory: {exc}", file=sys.stderr)
        sys.exit(1)
    reminder = REMINDER.format(session_id=hook_input["session_id"], organization=organization)
    print(json.dumps({
        "hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": reminder}
    }))


if __name__ == "__main__":
    main()
