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
  shared memory is searched along with your own. If you belong to several,
  Claude answers your first message, then asks once per project which one the
  project belongs to (or none) and remembers the answer.
- **Whole-conversation capture.** Say "memorize this whole chat" to save a
  conversation in full detail.

## Install

In Claude (claude.ai or the Claude desktop app), open **Customize > Plugins**,
select **Add > Add marketplace** and enter `hypermemory-ai/hm-plugins-claude`.
Install **hypermemory**, then open the plugin's **Connectors** tab and connect
HyperMemory. You sign in with your HyperMemory account, and Claude uses that
sign-in for every HyperMemory request. Installed this way, the plugin works in
Claude chat, Cowork and Claude Code.

For Claude Code on one computer only, run:

```
/plugin marketplace add hypermemory-ai/hm-plugins-claude
/plugin install hypermemory@hypermemory-plugins
```

Then restart Claude Code and use `/mcp` to sign in to the `hypermemory` server.

You need a HyperMemory account; sign up at
[hypermemory.io](https://hypermemory.io). Full instructions:
[docs.hypermemory.io/plugins/claude-code](https://docs.hypermemory.io/plugins/claude-code).

## What runs where

| Part | Claude chat | Cowork and Claude Code |
| --- | --- | --- |
| `hypermemory` skill: when and how to recall and save | Yes | Yes |
| `memorize-full-chat` skill | Yes | Yes |
| HyperMemory connector (`https://api.hypermemory.io/mcp`) | Yes | Yes |
| Prompt hook: adds a short reminder to use memory on each message, with the conversation's id and the project's organization | No | Yes |
| Recall hook: saves the organization you chose for the project | No | Yes |
| Stop hook: if a turn ends without its timeline entry, asks Claude once to finish the memory step | No | Yes |

The hooks are short Python 3 scripts in `hooks/`. The prompt hook reads the
current prompt and the project's organization choice; the recall hook reads
the result of `hm_recall`; the Stop hook reads the local conversation
transcript at the end of a turn to check whether `hm_timeline_write` was
called. They make no network requests. The only file they change is
`~/.config/hypermemory/projects.json`, which records the organization each
project uses (shared with the HyperMemory CLI); delete an entry, or the file,
to be asked again.

## Your data

- Claude sends HyperMemory the search words of each message, and the notes it
  saves: short descriptions of decisions, facts and preferences, plus a one- or
  two-sentence timeline entry per turn. In Claude Code and Cowork it also sends
  the conversation's id, so the notes from one conversation stay together. HyperMemory does not receive your full
  conversation unless you ask Claude to save it.
- Recall results are ranked with a reranking model through OpenRouter using
  zero-data-retention routing. HyperMemory does not train models on your data.
- You can view, edit, export and delete any memory in the dashboard, or ask
  Claude to forget something.
- Full details: [Privacy Policy](https://hypermemory.io/privacy) and
  [Terms](https://hypermemory.io/terms).

## Remove

Remove the plugin from **Customize > Plugins** in Claude, or run
`/plugin uninstall hypermemory@hypermemory-plugins` for a Claude Code
command-line install. Your memory stays in your HyperMemory account
until you delete it there.

## Support

Email [info@hypermemory.io](mailto:info@hypermemory.io). Security reports:
see [SECURITY.md](https://github.com/hypermemory-ai/hm-plugins-claude/blob/main/SECURITY.md).

Licensed under the MIT License; see [LICENSE](LICENSE).
