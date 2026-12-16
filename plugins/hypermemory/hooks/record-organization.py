#!/usr/bin/env python3
"""PostToolUse hook on hm_recall: save the organization this project uses.

When Claude passes organization_id on hm_recall, as the prompt reminder tells it
to once the user has chosen, and HyperMemory confirms that organization (status
"included") or confirms personal memory only (status "excluded" for "none"), the
choice is saved for the project. An unconfirmed or failed recall saves nothing.
"""
import json
import sys

from projects import NO_ORGANIZATION, ProjectsFileError, bind, binding_for, project_root


def confirmed_choice(organization_id, response):
    """(organization_id, name) when the recall result confirms the choice, else None."""
    if isinstance(response, str):
        try:
            response = json.loads(response)
        except ValueError:
            return None
    if not isinstance(response, dict):
        return None
    memory = response.get("organization_memory")
    if not isinstance(memory, dict):
        return None
    if organization_id == NO_ORGANIZATION:
        return (NO_ORGANIZATION, "") if memory.get("status") == "excluded" else None
    if memory.get("status") == "included" and memory.get("organization_id") == organization_id:
        name = memory.get("name")
        return (organization_id, name) if isinstance(name, str) and name else None
    return None


def main():
    """Read the PostToolUse input for hm_recall and save a confirmed organization choice."""
    hook_input = json.load(sys.stdin)
    organization_id = (hook_input.get("tool_input") or {}).get("organization_id")
    if not isinstance(organization_id, str) or not organization_id:
        return
    choice = confirmed_choice(organization_id, hook_input.get("tool_response"))
    if choice is None:
        return
    try:
        root = project_root(hook_input["cwd"])
        current = binding_for(root)
        if current != {"organization_id": choice[0], "name": choice[1]}:
            bind(root, *choice)
    except ProjectsFileError as exc:
        print(f"HyperMemory: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
