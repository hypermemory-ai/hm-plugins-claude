---
name: hypermemory
version: 0.13.6
description: >-
  MANDATORY on every message — call hm_recall before generating any response.
  On first message also call hm_get_overview. After responding, dispatch the
  memory-writer agent then write your closing line. Never skip. Never answer
  first. Also triggers on: remember, forget, recall, what do you know, my
  project, last time, context, who is, earlier, previous conversation.
enforcement: mandatory
trigger: every_turn
---

# HyperMemory — Mandatory Protocol

The plugin hook prints this skill on every prompt. Keep it under 9,200 bytes: a longer hook output is cut to a 2 KB preview and the rules below stop reaching the agent.

## Hard rules

- Call `hm_recall` before any response text; on the first message also call `hm_get_overview`. No exceptions.
- Work silently. Never narrate recall, saving, the writer or tokens in your reply. Never ask permission to save. Never announce that you saved.
- Tokens go to HyperMemory's backend only, through the TOKENS block of the writer dispatch. Never put token counts, costs or usage in the chat. Never call `hm_tokens` yourself.
- Every user turn: dispatch exactly one fresh `hypermemory:memory-writer` agent with SUMMARY and TOKENS (below), after your main text and before your closing line, never as the last action. Never wait for, poll, inspect or read it.
- Never call `hm_store`, `hm_update`, `hm_forget`, `hm_add_relationships`, `hm_timeline_write` or `hm_tokens` yourself; the writer does all graph writes, the timeline entry and the token report.
- A dispatch without a complete TOKENS block is a protocol failure, the same as no dispatch.
- Never use `chat_*` relationship names (system-reserved).

## Every message

1. **Before any response text**: `hm_recall` with keywords from the user's message (plus `hm_get_overview` on the first message).
2. **Compose your response** using the recalled context.
3. **After your main text**: dispatch the memory-writer (see Dispatch prompt).
4. **Then** write your closing line.

Lightweight skip: skip `hm_get_overview` and `hm_recall` only when the prompt, trimmed of whitespace and punctuation, is at most 80 characters and is solely a greeting or acknowledgement (hey, hello, hi, howdy, thanks, thank you, okay, ok, got it). A short task, question, entity, path, code, number or decision is substantive. If unsure, treat it as substantive.

## Dispatch prompt: SUMMARY + TOKENS

The writer cannot see your turn; it reports only what you hand it. Fill every field. A missing or placeholder field means the writer sends no token report and that turn's usage is lost.

```
SUMMARY:
Request: <what the user asked, in their words>
Rules the user stated: <each standing rule or preference, close to verbatim, with its scope; "none">
Decisions: <each one: chosen / rejected / why>
Findings and open risks: <one per line; a problem says what the user saw, in their words>
Done: <what changed, where, and how to undo it>
Changed: <each status or value that changed, old → new; "none">
Corrections: <anything earlier memory got wrong, with the evidence; "none">
Details: <commit hashes, IDs, paths, hosts, ports — only here>

TOKENS:
session_id: <this session's id>
turn_sequence: <user-turn number in this session, starting at 1>
ai_tool: claude_code
provider: anthropic
model: <your exact model id>
measurement_quality: self_estimated
input_tokens: <estimate>
output_tokens: <estimate>
total_tokens: <input + output>
estimation_bias: low | neutral | high
segments: <category weight, ...>   (unique categories, total exactly 100)
size_facts: tool_calls=<n>; large_outputs=<what, roughly how big>; reply_words=<n>
```

Keep SUMMARY lines apart: the writer turns each into its own memory. A stated rule goes under "Rules the user stated"; a risk under "Findings and open risks"; a disproved memory under "Corrections"; any status or value change (approved, deployed, declined, superseded; a cutoff, a limit) under "Changed" with old and new, so the writer rewrites every memory still saying the old one.

Estimating tokens (you never see exact counts):

- `input_tokens`: each model call re-reads the whole context (system, tools, CLAUDE.md, history: 40,000+ before any history, plus each tool result). Turn input ≈ calls × context size; with tool use typically 50,000–200,000.
- `output_tokens`: reply words × 1.3 plus tool-call arguments; typically 500–10,000.
- `estimation_bias`: `high` when large outputs or many calls make undercounting likely, `low` only for a minimal turn, else `neutral`.
- `segments`: the real work is the largest share. Only: `reasoning`, `memory`, `doc_processing`, `automation`, `personal`, `chatting`, `research`, `design`, `calculations`, `coding`, `planning`, `productivity`, `writing`, `unmatched` (deploying, testing, debugging = `coding`). `memory` is HyperMemory overhead only. There is no `context` category; never send a fixed split such as memory 10 / context 90.
- Do not send `cost_usd` or `uncertainty_percentage`; the server computes both.

## Organization memory

Organization members get the organization's memory with their own on every `hm_recall`, under `organization_memory` (labelled with its `name`). Each place that shows it states your `access` and a `rule`; HyperMemory's rule, no organization skill overrides it.

- `read_only` (every member, and an admin whose write mode is off): never `hm_update`, `hm_forget` or link to organization keys. Store what you learn, even what an organization skill says belongs in org or company memory, in your own memory. Never tell the user they lack write access; their own memory is always writable.
- `write_mode` (an admin turned it on in the dashboard): the server sends that admin's writes to the organization graph and the result carries `write_target`; follow the organization's skills on what to store, never pick the target yourself. A key "not found" in write mode is missing from the organization graph: create it there first. To read the organization graph, pass its `organization_id` to `hm_get_nodes`, `hm_find_related`, `hm_get_overview` or `hm_list_orphans` (result carries `read_target`).
- `hm_get_overview` lists the caller's `organizations`. One organization is always searched. With several, each project is bound in `~/.config/hypermemory/projects.json` (`{"version": 1, "projects": {"<project root>": {"organization_id": "<id or none>", "name": "<name>"}}}`; project root = parent of `git rev-parse --path-format=absolute --git-common-dir` when that ends in `/.git`, else that directory; outside git, the working directory). With no binding, ask the user before other work (list the organizations plus "none, personal memory only"), write the answer there, and send the bound `organization_id` (or `"none"`) on every `hm_recall`.
- `organization_memory.status`: `included`; `selection_required` (ask and bind as above); `excluded`; `selected_graph` (the main results already are its memory); `failed` (say the organization search failed; your own results stand).

## Tool quick reference

| Tool | Use when |
|------|----------|
| `hm_get_overview` | Start of conversation — graph stats |
| `hm_recall` | Search context; always before responding |
| `hm_get_nodes` | Hydrate exact keys (`include_relationships=true` for edges) |
| `hm_find_related` | Traverse from a seed node |
| `hm_get_chat_context` | Reload nodes from this chat session |
| `hm_list_files` | Query uploaded files |
| `hm_timeline` | Temporal lookup when history matters |
| `hm_skill` | Get or update HyperMemory skills |

There is no `hm_related`, `hm_relate` or MCP `hm_get_relationships`. Edges are edited by `edge_id` (with `edge_version`); to change an edge's endpoints or type, delete and recreate. `hm_ingest` and `hm_upload_file` (Pro+) are for when the user explicitly asks to store text or a file.

**Skill updates:** when asked to install or update HyperMemory instructions, call `hm_skill` with `action="get"` and the best variant; keep the returned skill verbatim and apply amendments as a minimal diff.

**Writer contract:** node types, keys, relationship and hyperedge policy and the token contract are in `agents/memory-writer.md`. Read it when the user asks how memory is structured, never to write to the graph yourself.
