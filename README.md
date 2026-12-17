<p align="center">
  <img src="plugins/hypermemory/.claude-plugin/icon.png" alt="HyperMemory logo" width="112" />
</p>

<h1 align="center">HyperMemory plugin for Claude</h1>

<p align="center">
  Durable, relationship-aware memory for every conversation.
</p>

<p align="center">
  <a href="LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/license-MIT-2875E5.svg" /></a>
  <img alt="Claude Code" src="https://img.shields.io/badge/clients-Claude%20Code%20%7C%20Claude%20Desktop-2875E5.svg" />
</p>

> [!IMPORTANT]
> This repository is the Git-backed marketplace for the HyperMemory plugin.
> HyperMemory connects to the production MCP at `https://api.hypermemory.io/mcp`.

## Contents

- [What this repository provides](#what-this-repository-provides)
- [Supported surfaces](#supported-surfaces)
- [Quick start](#quick-start)
- [HyperMemory](#hypermemory)
- [Repository layout](#repository-layout)
- [Authentication and secrets](#authentication-and-secrets)
- [Hooks and permissions](#hooks-and-permissions)
- [Updating](#updating)
- [Removing](#removing)
- [Development](#development)
- [Troubleshooting](#troubleshooting)
- [Frequently asked questions](#frequently-asked-questions)
- [Documentation](#documentation)
- [Support and security](#support-and-security)

## What this repository provides

This repository is a plugin marketplace containing one plugin:

| Plugin | Current version | Purpose |
| --- | ---: | --- |
| **HyperMemory** | `3.2.2` | Persistent personal and project memory: relationship-aware recall before each reply, saving of decisions, facts and preferences, and a per-turn timeline |

The marketplace is named `hypermemory-plugins`. A marketplace is a catalog and
source of plugins; registering it does **not** install the plugin.

```text
GitHub repository                      Marketplace              Installable plugin
hypermemory-ai/hm-plugins-claude   ->  hypermemory-plugins  ->  hypermemory
```

## Supported surfaces

Plugins added from **Customize > Plugins** in Claude are saved to the account
and work in Claude chat, Cowork and Claude Code. Chat runs a plugin's skills
and its connector; it ignores hooks and agents.

| Surface | HyperMemory |
| --- | --- |
| Claude Code CLI and Desktop Code tab | Skills, connector and hooks |
| Cowork | Skills, connector and hooks |
| Claude chat (web, desktop, mobile) | Skills and connector |

## Quick start

### Prerequisites

- Claude Code CLI or Claude Code Desktop app
- A HyperMemory account
- `bash` and `python3` on the `PATH` (used by the HyperMemory hooks)

### 1. Register the marketplace

Run this once:

```bash
/plugin marketplace add hypermemory-ai/hm-plugins-claude
```

Confirm Claude Code can see it:

```bash
/plugin marketplace list
```

### 2. Install HyperMemory

```bash
/plugin install hypermemory@hypermemory-plugins
```

Complete the HyperMemory OAuth flow when prompted, then start a new session.

### 3. Review the hooks

A plugin's hooks run as soon as the plugin is enabled. To see them, run:

```text
/hooks
```

This opens a read-only list of every configured hook, labeled with its source.

### 4. Verify the installation

```bash
/plugin list
```

Try this prompt in a new session:

```text
What do you remember about this project?
```

## HyperMemory

HyperMemory adds durable, relationship-aware memory to Claude. Claude recalls
the relevant context before each reply and saves what the turn produced before
it finishes. The plugin's own README,
[plugins/hypermemory/README.md](plugins/hypermemory/README.md), is the
user-facing description used for the Anthropic plugin directory.

### Included components

| Component | Path | Responsibility |
| --- | --- | --- |
| Plugin manifest | `plugins/hypermemory/.claude-plugin/plugin.json` | Identity, version, license and discovery metadata |
| MCP configuration | `plugins/hypermemory/.mcp.json` | Connects to the hosted production MCP over HTTP |
| Skill | `plugins/hypermemory/skills/hypermemory/` | When and how to recall and save: recall before answering, save new rules, preferences, decisions, goals, procedures and facts before finishing, one timeline entry per turn, organization memory access |
| Skill | `plugins/hypermemory/skills/memorize-full-chat/` | On-demand `/hypermemory:memorize-full-chat` — commits a whole conversation as one node per entity with peer cross-links |
| Hooks | `plugins/hypermemory/hooks/` | `turn-reminder.py` adds a short reminder on each substantive prompt; `check-turn.py` asks Claude once to finish the memory step when a turn ends without `hm_timeline_write`; `turn.py` holds what both share |

### Turn lifecycle

```mermaid
sequenceDiagram
    participant U as User
    participant M as Claude
    participant MCP as HyperMemory MCP

    U->>M: Submit a prompt
    Note over M: UserPromptSubmit hook adds a short reminder (Cowork, Claude Code)
    M->>MCP: hm_recall (plus hm_get_overview on the first message)
    MCP-->>M: Relationship-aware context
    M-->>U: Response
    M->>MCP: hm_store / hm_update for what the turn produced
    M->>MCP: hm_timeline_write, once
    Note over M: Stop hook asks once if the timeline entry is missing (Cowork, Claude Code)
```

Claude does the recall and the saving itself, in the same turn, so the work
runs on every surface, chat included, and costs no separate sub-agent.

### Memory operations

The hosted MCP exposes these tool families:

| Area | Tools |
| --- | --- |
| Recall and context | `hm_get_overview`, `hm_recall`, `hm_get_nodes`, `hm_get_chat_context`, `hm_find_related` |
| Graph writes and hygiene | `hm_store`, `hm_update`, `hm_forget`, `hm_add_relationships`, `hm_ingest`, `hm_list_orphans` |
| Timeline | `hm_timeline`, `hm_timeline_write` |
| Files | `hm_upload_file`, `hm_list_files` |
| Structured data | `hm_tabular` |
| Skill distribution | `hm_skill` |
| Telemetry | `hm_tokens` |

All eighteen are the tools the server advertises through `tools/list`. The
skill does not ask Claude to call `hm_tokens` or `hm_skill`.

Writes follow canonical node types and stable keys. Claude recalls before
changing the graph, updates existing nodes instead of duplicating them, and
gives each new node a specific relationship. File upload is used only when the
user asks to store a file.

### OAuth and credentials

The plugin connects to:

```text
https://api.hypermemory.io/mcp
```

The server supports authorization-code OAuth, PKCE S256, refresh tokens, and
dynamic client registration. The plugin package contains the server URL only;
it does not contain or require a checked-in API key.

### How the plugin keeps memory in use

1. The skill explains why memory matters to the user and names the two moments
   to use it: before answering and before finishing.
2. In Cowork and Claude Code, the `UserPromptSubmit` hook adds a six-line
   reminder to each substantive prompt.
3. In Cowork and Claude Code, the `Stop` hook checks the local transcript for a
   `hm_timeline_write` call in the current turn. When it is missing it asks
   Claude once to finish the memory step; it never asks twice in a row.
   Greetings and acknowledgements are exempt.

In Claude chat only the skill applies. The only file the plugin changes
outside its own folder is `~/.config/hypermemory/projects.json`, where the
recall hook saves the organization each project uses; it schedules no tasks.

## Repository layout

```text
.
├── .claude-plugin/
│   └── marketplace.json                # Marketplace catalog
├── plugins/
│   └── hypermemory/
│       ├── .claude-plugin/
│       │   ├── plugin.json             # HyperMemory manifest
│       │   └── icon.png                # Directory listing icon
│       ├── .mcp.json                   # Production OAuth MCP connection
│       ├── hooks/                      # hooks.json, reminder and turn-check scripts
│       ├── README.md                   # Plugin description for users and the directory
│       ├── LICENSE                     # MIT license
│       ├── skills/hypermemory/         # Memory protocol
│       └── skills/memorize-full-chat/  # Whole-chat commit to the graph
├── SECURITY.md                         # Vulnerability reporting and boundaries
├── tests/                              # Unit tests for the HyperMemory hooks
├── LICENSE                             # MIT license
└── README.md
```

The plugin's `.claude-plugin/` directory holds `plugin.json` and the listing
icon. Skills, MCP configuration and hooks remain at the plugin root according to the
Claude Code plugin package layout.

## Authentication and secrets

| Component | Authentication | Where credentials live |
| --- | --- | --- |
| HyperMemory MCP | OAuth authorization code with PKCE | Claude Code MCP credential storage |
| Git marketplace | Public GitHub repository | No credentials required for this repository |

No access token, refresh token, client secret, API key, or reviewer credential
belongs in this repository. See [Security](SECURITY.md) for reporting and trust
boundaries.

## Hooks and permissions

A plugin's hooks are merged with the user's and project's hooks and run as soon
as the plugin is enabled. `/hooks` lists them read-only, labeled with their
source. To stop a plugin's hooks, disable or uninstall the plugin.

Administrators may block plugin hooks (for example with
`allowManagedHooksOnly`) or restrict marketplace/MCP sources through managed
Claude Code policy. The plugin does not expand operating-system permissions.

## Updating

Refresh the Git marketplace snapshot, update the plugin, and start a new
session:

```bash
/plugin marketplace update hypermemory-plugins
/plugin update hypermemory@hypermemory-plugins
```

HyperMemory 2.12.2 and later connect to production. Users who signed in with an
earlier version authorized the staging server, so complete the OAuth flow again
when prompted.

## Removing

```bash
/plugin remove hypermemory@hypermemory-plugins
/plugin marketplace remove hypermemory-plugins
```

Removing the plugin or marketplace does not delete durable data already stored
in HyperMemory.

## Development

### Clone

```bash
git clone https://github.com/hypermemory-ai/hm-plugins-claude.git
cd hm-plugins-claude
```

### Test a local marketplace checkout

In a clean development profile, or after removing another configured source
with the same marketplace name, run from the repository root:

```bash
/plugin marketplace add .
/plugin install hypermemory@hypermemory-plugins
```

Start a new session after reinstalling so Claude Code loads the updated skills
and MCP configuration.

## Troubleshooting

### The marketplace was added, but no plugin is installed

That is expected. Registering the marketplace adds the catalog only. Install
the plugin explicitly:

```bash
/plugin install hypermemory@hypermemory-plugins
```

### MCP tools are missing

Confirm that the plugin is installed and enabled with `/plugin list`, then
start a new session.

### HyperMemory OAuth did not open

Invoke a HyperMemory MCP operation and complete the connection flow. Confirm
the installed MCP URL is `https://api.hypermemory.io/mcp` and check whether a
workspace policy blocks the server.

### Hooks do not run

Open `/hooks` and confirm the plugin's hooks are listed. If they are missing,
confirm the plugin is enabled with `/plugin list` and start a new session. Also
confirm hooks are not disabled in Claude Code configuration or managed policy.
The HyperMemory hooks need `bash` and `python3` on the `PATH`.

### The plugin changed but Claude Code still uses the old copy

Refresh and reinstall:

```bash
/plugin marketplace update hypermemory-plugins
/plugin update <plugin-name>@hypermemory-plugins
```

Then start a new session. Claude Code loads an installed marketplace snapshot
rather than executing directly from an arbitrary source checkout.

## Frequently asked questions

### Is the marketplace itself a plugin?

No. The marketplace is the catalog named `hypermemory-plugins`. It lists the
`hypermemory` plugin.

### Do the hooks run automatically?

Yes. A plugin's hooks run whenever the plugin is enabled, unless managed policy
blocks plugin hooks. Disable the plugin to stop them.

### Can a normal Claude Desktop user install directly from this Git URL?

Yes. In Claude (web or desktop), open **Customize > Plugins > Add > Add
marketplace**, enter `hypermemory-ai/hm-plugins-claude`, then add the plugin and
connect its connector. Plugins added there are saved to the account and also
reach Cowork and Claude Code. Run **Check for updates** on the marketplace after
a release; account marketplaces do not always resync by themselves.

### Is the MCP endpoint production?

Yes: it targets `https://api.hypermemory.io/mcp`.

## Documentation

- [HyperMemory](https://hypermemory.io) — Product homepage
- [Security policy](SECURITY.md) — Vulnerability reporting and boundaries

For the current Claude Code plugin model, see Anthropic's
[plugin documentation](https://docs.anthropic.com/en/docs/claude-code/plugins).

## Support and security

For general project questions, use the repository's GitHub issues. Do not post
credentials, tokens, private repository content, or vulnerability details in a
public issue.

Report security concerns privately according to [SECURITY.md](SECURITY.md).
Legal and product information is available at:

- [HyperMemory AI](https://hypermemory.io)
- [Privacy policy](https://hypermemory.io/privacy)
- [Terms of service](https://hypermemory.io/terms)

## License

Licensed under the MIT License. See [LICENSE](LICENSE).
