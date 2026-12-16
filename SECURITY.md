# Security policy

## Reporting a vulnerability

Do not open a public issue for a vulnerability, credential exposure, or tenant
isolation concern. Email `info@hypermemory.io` with a concise description,
affected component, reproduction steps, and impact. Do not include live access
tokens or personal data.

## Security boundaries

- HyperMemory MCP authentication uses OAuth. The plugin contains no API key or
  bearer token.
- Non-managed plugin hooks require explicit trust in Claude Code.
- The HyperMemory hooks make no network requests. They read the prompt, the
  `hm_recall` result and the local transcript of the current turn, and the only
  file they write is `~/.config/hypermemory/projects.json`, created with
  owner-only permissions.
- The HyperMemory plugin has no sub-agent and sends no usage telemetry.

## Supported versions

Security fixes target the latest version of the plugin on the default branch.
