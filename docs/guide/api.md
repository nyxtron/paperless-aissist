# Automation API and MCP

[Back to the README](../../README.md)

Two ways to control Paperless-AIssist from outside: a small REST API and an MCP server. Both use the same token.

## Automation API

External tools can control the same "Process all" workflow that is available in the web UI. This is useful for cron jobs, webhook tools, custom scripts, and [Home Assistant RESTful Command](https://www.home-assistant.io/integrations/rest_command/) automations.

Generate a dedicated token in **Configuration → Advanced → Automation API**. The token is shown once and stored only as a hash.

Use the token as a bearer token:

```bash
curl -H "Authorization: Bearer paia_..." \
  http://localhost:8000/api/automation/status
```

Available endpoints:

| Method | Endpoint | Purpose |
|--------|----------|---------|
| `GET` | `/api/automation/status` | Current processing state and last automation result |
| `POST` | `/api/automation/process/start` | Start processing tagged documents in the background |
| `POST` | `/api/automation/process/stop` | Request stop for an automation-owned processing run |

`start` is idempotent: if processing is already running, it returns `already_running` instead of starting a second run. The Automation API token is required even when web UI login is disabled.

The status response includes `is_processing`, `current_document_ids`,
`active_documents` with trigger tags, active step, and runtime. `last_result`
contains the last completed Automation API run and is `null` until the first
API-triggered run finishes. A run stopped by a missing review tag (see
[Decision mode](decision-mode.md)) ends with `success: false`, and the stopped document's entry in
`results` names the tag; for `ai-process` documents `last_result.stop` holds the
reason as well. Live progress while a run is active is reported via
`active_documents`.

Home Assistant example:

```yaml
rest_command:
  paperless_aissist_process_all:
    url: "http://paperless-aissist.local:8000/api/automation/process/start"
    method: post
    headers:
      Authorization: "Bearer paia_your_token_here"
      Content-Type: "application/json"
```

## MCP server

Paperless-AIssist exposes an MCP server so you can control document processing directly from Claude Desktop or any other MCP-compatible client.

### Enable it

Enable it in **Configuration → Advanced → MCP Server**. It takes effect immediately, no restart needed. The server is off by default. You can also set the `MCP_ENABLED=true` environment variable as a fallback.

Once enabled, the MCP endpoint is available at `/mcp/` (note the trailing slash) on the same port as the web UI. It uses the [streamable HTTP transport](https://modelcontextprotocol.io/specification/2025-03-26/basic/transports#streamable-http), so a persistent connection is not required.

### Token

All MCP requests must carry a valid Automation API token in the `Authorization` header. Generate a `paia_` token in **Configuration → Advanced → Automation API**, the same token used for the REST Automation API.

### Tools

| Tool | What it does |
|------|-------------|
| `list_pending` | List documents currently tagged for AI processing |
| `list_prompts` | List all configured prompts |
| `get_prompt` | Get the content of a specific prompt by name |
| `get_status` | Get the current processing status and last run result |
| `preview_processing` | Preview what AI processing would do to a document without modifying Paperless |
| `process_document` | Trigger processing for a single document |
| `process_all` | Start processing all pending tagged documents |
| `stop_processing` | Request a stop for the current processing run |
| `test_prompt` | Test a prompt against a document without writing any results |

### Claude Desktop

Add the following to your `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "paperless-aissist": {
      "url": "http://paperless-aissist.local:8000/mcp/",
      "headers": { "Authorization": "Bearer paia_your_token_here" }
    }
  }
}
```

Replace `paperless-aissist.local:8000` with the hostname and port where Paperless-AIssist is reachable from your desktop.

### opencode

Add the server to your `opencode.json`. Because it authenticates with a bearer token rather than OAuth, set `oauth` to `false`:

```json
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "paperless-aissist": {
      "type": "remote",
      "url": "http://paperless-aissist.local:8000/mcp/",
      "oauth": false,
      "headers": {
        "Authorization": "Bearer paia_your_token_here"
      }
    }
  }
}
```

opencode supports `{env:VAR}` interpolation in headers, so you can keep the token out of the file, for example `"Authorization": "Bearer {env:PAPERLESS_AISSIST_TOKEN}"`.

Any MCP client that supports remote streamable-HTTP servers with custom headers can connect the same way. Point it at `/mcp/` and send the `paia_` token as a `Bearer` `Authorization` header.
