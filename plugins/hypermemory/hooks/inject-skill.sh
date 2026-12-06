#!/usr/bin/env bash
# SessionStart + UserPromptSubmit: print the full HyperMemory skill so it is in
# context at every session start, after every compaction and on every prompt,
# instead of relying on the agent to choose to load it.
skill="${1:-${CLAUDE_PLUGIN_ROOT:-}}/skills/hypermemory/SKILL.md"
if [ ! -f "$skill" ]; then
  echo "HYPERMEMORY SKILL MISSING at $skill. Tell the user the HyperMemory skill could not be loaded."
  exit 0
fi
# Claude Code inlines a hook's stdout only while it stays under about 10,000
# characters; past that the model gets a 2 KB preview and the rest of the skill
# (silence, token and writer rules) never reaches it. Keep SKILL.md at or under
# 9,200 bytes so this whole output stays near 9,500, and say so loudly if not.
size=$(wc -c < "$skill")
if [ "$size" -gt 9200 ]; then
  echo "HYPERMEMORY SKILL TOO LARGE: $size bytes (limit 9200). Claude Code will show only a 2 KB preview of it. Tell the user the HyperMemory skill must be trimmed."
fi
echo "MANDATORY: Call hm_recall NOW, before generating any response text. On first message also call hm_get_overview."
echo "=== /hypermemory SKILL (auto-loaded by the HyperMemory plugin hook; this IS the skill — follow every rule in it this turn) ==="
cat "$skill"
echo "=== end /hypermemory SKILL ==="
