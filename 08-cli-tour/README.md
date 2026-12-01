# 08 — CLI tour

Everything the dashboard does, scriptable. Install once, log in once, then
sandboxes are a shell command away — which also means they're one
`subprocess.run` away from any agent.

```bash
npm install -g @pilldrops/cli
pilldrops login --key sf_live_...         # from pilldrops.com/dashboard; self-hosted: add --api-url
bash tour.sh
```

It creates a sandbox, runs code, moves files both ways, shows metrics and history,
then deletes the sandbox (about 11 seconds).

Agents: run `pilldrops ai` for the machine-readable contract of every command
(add `--json` anywhere for structured output).
