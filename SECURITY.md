# Security policy

## Reporting a vulnerability

Do not open a public issue for a vulnerability, credential exposure, or tenant
isolation concern. Email `info@hypermemory.io` with a concise description,
affected component, reproduction steps, and impact. Do not include live access
tokens or personal data.

## Security boundaries

- HyperMemory MCP authentication uses OAuth. The plugin contains no API key or
  bearer token.
- The HyperMemory plugin has no hooks or scripts: it runs nothing on the
  user's computer and writes no local files.
- The HyperMemory plugin has no sub-agent and sends no usage telemetry.

## Supported versions

Security fixes target the latest version of the plugin on the default branch.
