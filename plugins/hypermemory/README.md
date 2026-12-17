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
  Claude answers your first message, then asks once per conversation which
  one to use (or none).
- **Whole-conversation capture.** Say "memorize this whole chat" and Claude
  saves the facts, decisions and sources from the whole conversation as
  separate notes. The conversation itself is never sent.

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

The plugin has no hooks, scripts or agents. Nothing from it runs on your
computer, and it changes no files there.

## Try it

After you connect, ask Claude:

- "Remember that I prefer TypeScript over JavaScript for new projects."
- "What do you remember about the pricing decision we made last month?"
- "Catch me up on where the website redesign stands."
- "Forget what you saved about my old address."
- "Memorize this whole chat."

## Troubleshooting

- **The plugin page says Connect:** open the plugin's **Connectors** tab and
  sign in with your HyperMemory account.
- **Claude Code does not use memory:** run `/mcp` and check that `hypermemory`
  is connected; sign in again if it is not.

More: [docs.hypermemory.io/plugins/claude-code](https://docs.hypermemory.io/plugins/claude-code#troubleshooting).

## Your data

- Claude sends HyperMemory the search words of each message, and the notes it
  saves: short descriptions of decisions, facts and preferences, plus a one- or
  two-sentence timeline entry per turn. HyperMemory never receives your conversation or its transcript, even when
  you ask Claude to memorize a whole chat: it gets only these notes.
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

Open an issue at
[github.com/hypermemory-ai/hm-plugins-claude/issues](https://github.com/hypermemory-ai/hm-plugins-claude/issues)
or email [info@hypermemory.io](mailto:info@hypermemory.io). Report security
problems privately, as
[SECURITY.md](https://github.com/hypermemory-ai/hm-plugins-claude/blob/main/SECURITY.md)
describes.

Licensed under the MIT License; see [LICENSE](LICENSE).
