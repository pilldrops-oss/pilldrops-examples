# 07 — MCP: let your agent drive sandboxes itself

No SDK, no code. One line connects Claude Code (or Cursor, or any MCP client)
to PillDrops, then you just ask for things.

## Connect

```bash
# Hosted: nothing to install
claude mcp add --transport http pilldrops https://pilldrops.com/mcp \
  --header "Authorization: Bearer $PILLDROPS_API_KEY"

# Or over stdio through the CLI, which keeps the key in its own login
npm install -g @pilldrops/cli
pilldrops login --key sf_live_...
claude mcp add pilldrops -- pilldrops mcp

# Self-hosted: use https://<your server>/mcp, or add --api-url to the login
```

## Then just ask, in plain language

> "Create a sandbox and run my test suite in it."

> "Spin up a Python sandbox, fetch this CSV, and tell me which month had the
> highest revenue."

> "Write a small Flask API for a todo list, run it in a sandbox, and give me
> the preview URL."

> "Show me the logs from the last sandbox and destroy it."

Verified on 2026-12-01: an MCP client lists 89 tools, creates a sandbox, runs
Python in it and deletes it, in about 5 seconds. The server exposes the full
toolkit: create / pause / resume / destroy
sandboxes, run commands, read & write files, start servers with public
preview URLs, logs, metrics, and usage.

## For CLI-driving agents

Hand your agent the CLI instead and have it run `pilldrops ai` first — it
prints the complete machine-readable command contract (workflows, JSON output,
exit codes, error→fix table) so the agent can operate everything itself.
