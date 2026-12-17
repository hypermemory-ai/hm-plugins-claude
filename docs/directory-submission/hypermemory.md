# HyperMemory: Anthropic directory submission

Working document for submitting the HyperMemory plugin (`plugins/hypermemory`)
and its connector (`https://api.hypermemory.io/mcp`) to Anthropic's directory.
It is not shipped with the plugin.

Submission portal: `claude.ai/directory/manage`. Policy:
[Anthropic Software Directory Policy](https://support.claude.com/en/articles/13145358).
Publishing guide: <https://claude.com/docs/directory/publish>.

## Status (audited 2026-12-16 against the published requirements)

Sources read: [Plugin pre-submission checklist](https://claude.com/docs/plugins/pre-submission-checklist),
[Submit your plugin](https://claude.com/docs/plugins/submit),
[Connector pre-submission checklist](https://claude.com/docs/connectors/building/review-criteria),
[Submit a connector](https://claude.com/docs/connectors/building/submission),
[Authentication](https://claude.com/docs/connectors/building/authentication),
[Plugin manifest reference](https://code.claude.com/docs/en/plugins-reference),
[Platform support](https://claude.com/docs/plugins/platform-support) and the
Software Directory Policy.

| Area | State |
| --- | --- |
| Plugin package (3.2.2) | Passes `claude plugin validate --strict`; every checklist row below checked |
| Portal validation, 2026-12-17 | 3.2.0 failed: command hooks and script files are accepted only from Verified organizations, which Anthropic chooses. 3.2.1 removed the hooks; 3.2.2 restores them (Ken, 2026-12-17: hooks are a critical part of the plugin) and keeps the icon at `.claude-plugin/icon.png`. The two hook findings stay blocking until Anthropic makes the organization Verified. Still flagged: the name `hypermemory` is close to the listed `supermemory` plugin; Ken keeps the name and appeals (see Name appeal) |
| Connector: server instructions | Done 2026-12-16 (main `8e1ab773`, live): neutral text; the "MANDATORY PROTOCOL" and "never tell the user" wording is gone from the instructions and every tool description |
| Connector: tool annotations | Done 2026-12-16: all 18 tools declare `title`, `readOnlyHint`, `destructiveHint`, `idempotentHint` and `openWorldHint`; the contract refuses to load without them |
| Connector: OAuth | Authorization code, PKCE S256, refresh tokens, dynamic client registration: supported |
| Privacy policy | Done 2026-12-16: describes what a connected AI assistant sends, the timeline entries, token usage reports and their retention; sign-in is email and password only |
| Reviewer test account | **Open.** A sandbox account filled with sample data (policy 3D). Credentials never go in the portal: for a Verified review a reviewer emails the contact for test access |
| Submitting account | Decided 2026-12-16: Ken's own Claude Pro account. The listing stays with that account; moving it to a company later means emailing directory@anthropic.com |
| Policy 1G reading | **Risk for Ken to weigh.** 1G forbids storing conversation content "to build user profiles" or to change Claude's behaviour across sessions. Persistent memory is the product, so expect the reviewer to ask; the listing and README state plainly what is stored and that the user controls it |

Order: submit the connector first, then the plugin paired with it. The docs ask for the
server to be submitted as a connector; they do not require its approval before the
plugin is submitted.

## Listing copy

**Name:** HyperMemory

**Tagline:** Persistent memory for Claude that you own and can edit.

**Short description:**
Persistent memory for Claude. HyperMemory brings the relevant parts of your
knowledge graph into each reply and saves the decisions, facts and preferences
that come up, so every conversation builds on the last.

**Long description:**
HyperMemory gives Claude a memory you own. Before each reply Claude searches
your HyperMemory knowledge graph for the decisions, preferences, people and
project history that matter to the message, and answers with that context.
As you work, Claude saves new decisions, rules, preferences, goals and findings
as linked nodes, updating what it already knows instead of duplicating it, and
adds a one-line entry to your timeline. You can see, edit, export and delete
everything in the HyperMemory dashboard, and the same memory works in every
assistant you connect.

**Category:** Productivity

**Example prompts** (each works by simply asking Claude):

1. "What do you remember about the pricing decision we made last month?"
2. "Remember that I prefer TypeScript over JavaScript for new projects."
3. "Catch me up on where the website redesign stands."
4. "Forget what you saved about my old address."
5. "Memorize this whole chat."

**Links:** website <https://hypermemory.io>, privacy
<https://hypermemory.io/privacy>, terms <https://hypermemory.io/terms>, support
`info@hypermemory.io`, source <https://github.com/hypermemory-ai/hm-plugins-claude>.

## Portal answers: MCP connector

Portal: `claude.ai/directory/manage` → MCP connector. Read on 2026-12-16 from
[Submit a connector](https://claude.com/docs/connectors/building/submission)
and [Authentication](https://claude.com/docs/connectors/building/authentication).

| Step | Answer |
| --- | --- |
| Connection | `https://api.hypermemory.io/mcp`, one URL for every user |
| Tools | Synced from the server; all 18 carry a title and every hint, so none should be flagged |
| Server name (100 chars) | HyperMemory |
| One-liner (200 chars) | Persistent memory for Claude that you own and can edit. |
| Description (2,000 chars) | The long description under Listing copy (about 600 characters) |
| Categories (1 to 5) | Productivity, plus a knowledge or notes category if the portal offers one |
| Documentation URL | https://docs.hypermemory.io/plugins/claude-code |
| Privacy policy URL | https://hypermemory.io/privacy |
| Support contact | info@hypermemory.io |
| Icon | `plugins/hypermemory/.claude-plugin/icon.png` (256 × 256 PNG, transparent) |
| Listing URL slug | `hypermemory` (permanent once published) |
| Primary use cases | Recall earlier decisions, preferences and project history; save new decisions and facts; catch up on a project; forget a saved item; save a whole chat as notes |
| Needed before connecting | A HyperMemory account (sign up at hypermemory.io) |
| Reads or writes | Both |
| Company | Futura One AS (decided by Ken 2026-12-16); website https://futuraone.com; primary contact for review updates: info@hypermemory.io |
| Authentication requirement | Always required |
| Authentication methods | OAuth 2.1: authorization code with PKCE S256, refresh tokens, dynamic client registration and client ID metadata documents. No client ID or secret for Anthropic to hold |
| Redirect URIs | `https://claude.ai/api/mcp/auth_callback` and Claude Code's loopback `http://localhost/callback` on any port; both already work (the claude.ai connector and the plugin sign in today) |
| Data handling | Our own API; no personal health data; no sponsored content |
| Test & launch | Run every tool once on the reviewer account before ticking this |
| Compliance | Seven acknowledgements. The "conversation data collection" one is where the 1G risk above sits: HyperMemory stores the notes Claude saves, never the conversation |

Server checks measured on 2026-12-16: unauthenticated `POST /mcp` returns
`401` with `WWW-Authenticate: Bearer resource_metadata=…`; both
`/.well-known/oauth-protected-resource` paths and
`/.well-known/oauth-authorization-server` answer with the values above.

## Portal answers: plugin

Portal: `claude.ai/directory/manage` → Plugin bundle. Read on 2026-12-16 from
[Submit your plugin](https://claude.com/docs/plugins/submit). Listing text
comes from `plugin.json` and the README, not from the form.

| Step | Answer |
| --- | --- |
| Repository | `hypermemory-ai/hm-plugins-claude` (public) |
| Plugin path | `plugins/hypermemory` |
| Branch or tag | `main` |
| Reads or stores personal data | Yes: the notes Claude saves to the user's own HyperMemory account, which can include personal details the user shares |
| Sends data to services other than its declared connectors | No. The hooks run locally and send nothing |
| How long data is kept | Until the user deletes it or the account; deleted from production within 30 days and from backups within 90 days |
| Intended for people under 18 | No |
| Contact email | info@hypermemory.io |
| Acknowledgements | All four |
| Update delivery | GitHub push webhook |
| Auto-publish passing versions | Off, so each new version waits for a person to publish it (policy 3H asks to report material changes) |

The GitHub account connected on claude.ai must be the submitting account's and
able to push to the repository. Up to 10 submissions per 24 hours, drafts
included.

## Plugin package checklist

| Requirement (source) | State |
| --- | --- |
| Folder with `.claude-plugin/plugin.json`; one plugin per submission: `plugins/hypermemory` | Done |
| `name` lowercase, not reserved, not presented as official | Done: `hypermemory` |
| `description`, `author`, `version` set; version raised each release | Done: 3.2.2 |
| Listing fields `displayName`, `icon`, `documentationUrl`, `supportUrl`, `privacyPolicyUrl`, `termsOfServiceUrl` | Done; every URL returns 200 |
| README of 40+ words outside code blocks, in the plugin folder | Done (about 900 words) |
| README describes everything the plugin runs, sends or fetches | Done: each hook's inputs, the `git rev-parse` call, the one file written, what HyperMemory receives |
| LICENSE file and `license` field | Done (MIT) |
| Only text files and complete PNG images; each text file under 256 KiB; under 512 files | Done: 13 files, one PNG |
| No `.DS_Store`, symlinks, submodules, LFS, `bin/`, compiled files | Done; `.DS_Store` and `__pycache__/` are git-ignored |
| Icon at `.claude-plugin/icon.png` | Done |
| `.mcp.json` valid, `type: http`, absolute `https://` URL, no credentials | Done |
| Hooks and Python scripts | Present. The portal accepts them only from Verified organizations, so this row blocks until Anthropic verifies the organization |
| Skill front matter valid; `description` a single string | Done |
| No hidden or encoded instructions; all guidance human-readable (2G) | Done |
| No behavioural instructions pulled from a server (2F) | Done in the plugin; see connector instructions above |
| No reading of Claude's chat history to extract it (1G) | Done: `memorize-full-chat` now works from the conversation in context and never opens transcript files. The Stop hook reads the current turn of the local transcript only for tool names and sends nothing; disclosed in the README |
| No changes outside the plugin's own work (1G) | Done: no `CLAUDE.md` edits, no scheduled tasks; the repository's old root `CLAUDE.md` with the 2.x "mandatory" block is deleted |
| Tests | `python3 -m unittest discover -s tests` (outside the plugin folder so they are not installed) |
| Three or more example prompts (3E) | Done: README "Try it" and the listing copy |
| Troubleshooting documented (3C) | Done: README and docs.hypermemory.io/plugins/claude-code#troubleshooting |

Re-check before each submission: `claude plugin validate --strict ./plugins/hypermemory`,
then the portal's Validate step, which applies more rules than the CLI.

## Connector annotations (live since 2026-12-16)

Each tool was classified from what its code does, in
`rust/contracts/memory-api-v1.json` of the main repository:

| Tools | `readOnlyHint` | `destructiveHint` |
| --- | --- | --- |
| `hm_recall`, `hm_get_overview`, `hm_get_nodes`, `hm_find_related`, `hm_get_chat_context`, `hm_list_files`, `hm_list_orphans`, `hm_timeline`, `hm_tabular`, `hm_skill` | true | false |
| `hm_add_relationships`, `hm_upload_file`, `hm_timeline_write`, `hm_tokens` (only add data) | false | false |
| `hm_store`, `hm_ingest` (overwrite fields of a node that already exists), `hm_update`, `hm_forget` | false | true |

Review risk: `hm_skill` serves skill files to install. A reviewer may read
that against policy 2F (pulling behavioural instructions from external
sources); its description says the content is a file to install, not an
instruction for the current conversation.

## Privacy policy (updated 2026-12-16)

hypermemory.io/privacy, last updated December 16, 2026 (hypermemory-www
1fb421d), now states:

- Sign-in is email and password only; passwords are stored as salted hashes.
- What a connected AI assistant sends: search words from the user's messages,
  the notes it saves, a one- or two-sentence timeline entry per turn, the
  conversation id and the organization id. HyperMemory never receives
  conversations or transcripts.
- That the Claude plugin's scripts run locally and send nothing.
- The per-turn token usage reports and what they feed.
- That organization members read the organization's shared memory.
- Retention: timeline entries are deleted with memory data; usage reports with
  the account, anonymised in a surviving organization's totals.

The Terms (section 3) also say email and password only.

## Reviewer test plan

1. Create a reviewer account and fill it with a small realistic graph: a user
   profile, two projects, a few decisions, preferences and people.
2. Do not put the credentials in the portal or in this repository. For a
   Verified review a reviewer emails the primary contact for test access;
   reply to that email with them.
3. Steps: add the plugin, connect the connector, then ask the example prompts.
   Expected: recall results appear in the answer; prompt 2 creates a preference
   node; prompt 4 removes a node; each turn adds a timeline entry in the
   dashboard.

## Decisions for Ken

1. **Submitting account.** Decided 2026-12-16: Ken submits from his own Claude
   Pro account. That account needs GitHub connected on claude.ai with push
   access to `hypermemory-ai/hm-plugins-claude`. The listing and the repository
   folder stay with it; a later move to a company organization goes through
   directory@anthropic.com.
2. **Token reporting.** The 3.0.0 skill does not ask Claude to call
   `hm_tokens`; that was the memory writer's job. Dashboard token usage for
   directory users will be empty unless reporting comes back in another form.
3. **One skill version everywhere.** The directory skill is a different text
   from the skill the server serves through `hm_skill` (0.13.6). The rule that
   every channel carries one skill version needs a decision: serve this text
   from the server too, or treat the directory skill as its own variant.
4. **Existing 2.x installs.** Resolved: docs.hypermemory.io/plugins/claude-code
   ("Upgrading from version 2") gives the removal steps.
5. **Name close to Supermemory.** Decided 2026-12-17: Ken keeps the name
   `hypermemory` and appeals the portal's NAME_CONFUSABLE finding with the text
   under Name appeal. A rename would give existing users a new install id and
   mean removing the submission and submitting again.

## Name appeal

Paste into the portal when submitting as is and appealing the NAME_CONFUSABLE
finding:

> HyperMemory is an independent product and is not affiliated with
> Supermemory. The name comes from the hypergraph the product stores memory
> in: nodes, relationships and hyperedges that link many nodes at once. It
> runs on its own domain (hypermemory.io, with the connector at
> api.hypermemory.io/mcp) and is published from its own GitHub organization,
> hypermemory-ai. The listing shows it as "HyperMemory" by HyperMemory AI,
> with its own icon, so it cannot be mistaken for another product. Users
> already install it from our marketplace as hypermemory@hypermemory-plugins,
> and renaming it would break those installs. We ask that the name be
> accepted as it is.
