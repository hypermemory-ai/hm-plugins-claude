# HyperMemory for Claude

HyperMemory gives Claude a persistent memory that you own. Each reply starts
from the parts of your knowledge graph that matter to the message: your
decisions, preferences, people, projects and history. Claude saves the new
decisions, facts and preferences that come up, so the next conversation
builds on this one instead of starting over.

Your memory is a knowledge graph you can see and edit in the HyperMemory
dashboard at [hypermemory.io](https://hypermemory.io). The same memory works
in Claude, Claude Code, Cowork and any other assistant you connect to
HyperMemory.

## What you get

- **Recall before each reply.** Claude searches your memory with the words of
  your message and answers with that context in mind.
- **Saving as you work.** Decisions, rules, preferences, goals, findings and
  corrections become linked nodes in your graph, and existing nodes are
  updated rather than duplicated.
- **A timeline.** Each turn adds a one- or two-sentence entry describing what
  you asked and what came of it, which you can read in the dashboard.
- **Organization memory.** If you belong to a HyperMemory organization, its
  shared memory is searched along with your own.
- **Whole-conversation capture.** Say "memorize this whole chat" to save a
  conversation in full detail.

## Install

In Claude, Claude Desktop or Cowork, open **Customize > Plugins**, find
HyperMemory and select **Add**. Then open the plugin's **Connectors** tab and
connect HyperMemory. You sign in with your HyperMemory account, and Claude
uses that sign-in for every HyperMemory request.

In Claude Code, run `/plugin install hypermemory@claude-plugins-official`, then
use `/mcp` to sign in to the `hypermemory` server.

You need a HyperMemory account; sign up at
[hypermemory.io](https://hypermemory.io).

## What runs where

| Part | Claude chat | Cowork and Claude Code |
| --- | --- | --- |
| `hypermemory` skill: when and how to recall and save | Yes | Yes |
| `memorize-full-chat` skill | Yes | Yes |
| HyperMemory connector (`https://api.hypermemory.io/mcp`) | Yes | Yes |
| Prompt hook: adds a six-line reminder to use memory on each message | No | Yes |
| Stop hook: if a turn ends without its timeline entry, asks Claude once to finish the memory step | No | Yes |

The hooks are short Python 3 scripts in `hooks/`. They read only the current
prompt and, at the end of a turn, the local conversation transcript to check
whether `hm_timeline_write` was called. They make no network requests and
change no files.

## Your data

- Claude sends HyperMemory the search words of each message, and the notes it
  saves: short descriptions of decisions, facts and preferences, plus a one- or
  two-sentence timeline entry per turn. HyperMemory does not receive your full
  conversation unless you ask Claude to save it.
- Recall results are ranked with a reranking model through OpenRouter using
  zero-data-retention routing. HyperMemory does not train models on your data.
- You can view, edit, export and delete any memory in the dashboard, or ask
  Claude to forget something.
- Full details: [Privacy Policy](https://hypermemory.io/privacy) and
  [Terms](https://hypermemory.io/terms).

## Remove

Remove the plugin from **Customize > Plugins** (or `/plugin uninstall
hypermemory` in Claude Code). Your memory stays in your HyperMemory account
until you delete it there.

## Support

Email [info@hypermemory.io](mailto:info@hypermemory.io). Security reports:
see [SECURITY.md](https://github.com/hypermemory-ai/hm-plugins-claude/blob/main/SECURITY.md).

Licensed under the MIT License; see [LICENSE](LICENSE).
