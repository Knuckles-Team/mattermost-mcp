# Mattermost

Connects to Mattermost so you can post messages, create channels, add members to teams, and run compliance reports.

**Ask your agent**

- Which channels are covered by the retention policy?
- Can you post a reminder in the release channel tonight?
- Who has not joined the design team yet?

**Use it through Arbora.** Connect your assistant once with `arbora plugin install --harness <your harness>`,
then ask in plain words, or look for its tools with `find(intent="Mattermost tools")`. [How to use Arbora](/use/).

**Install it on its own**

```
pip install mattermost-mcp
```

**What needs your approval.** Anything that changes data asks first, for example `mattermost_create_post`, `mattermost_create_post_ephemeral`, `mattermost_create_scheduled_post`, `mattermost_burn_post`.

## Overview

`mattermost-mcp` wraps the Mattermost Server v4 REST API with a dynamic-facade client

- **`Api`** — a multi-inheritance REST facade (`mattermost_mcp.api_client`) covering
  channels, teams, posts, users, bots, files, and the full administrative surface.
- **A broad MCP tool set** — FastMCP tools tagged under the `MM` prefix, with runtime
  toolset selection and visibility filtering to keep the model's context window lean.
  serve a web UI for conversational operations.

The package connects to Mattermost when credentials are provided and remains inactive
when those credentials are absent.

## Explore the documentation

<div class="grid cards" markdown>

- :material-rocket-start: **[Installation](installation.md)** — pip, source, extras, and the prebuilt Docker image.
- :material-server-network: **[Deployment](deployment.md)** — run the MCP server and agent, Docker Compose, Caddy + Technitium.
- :material-console: **[Usage](usage.md)** — the MCP tools, the `Api` client, and the CLI.
- :material-database-cog: **[Backing Platform](platform.md)** — deploy Mattermost with Docker.
- :material-tag-multiple: **[Concepts](concepts.md)** — the `CONCEPT:MM-*` registry.

</div>

## Quick start

```bash
pip install "mattermost-mcp[mcp]"
mattermost-mcp                   # stdio MCP server (default transport)
```

Connect it to a Mattermost server:

```bash
export MATTERMOST_URL=http://your-mattermost:8065
export MATTERMOST_TOKEN=your_personal_access_token
mattermost-mcp --transport streamable-http --host 0.0.0.0 --port 8000
```

See **[Installation](installation.md)** and **[Deployment](deployment.md)** for the
proxy, DNS).

## Spec delivery

[Spec delivery dashboard](spec-delivery/). No owned specs are recorded yet.
Missing requirement and code mappings remain unknown.
