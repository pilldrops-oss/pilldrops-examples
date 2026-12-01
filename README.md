# PillDrops examples

Runnable examples for [PillDrops](https://pilldrops.com): disposable computers
for AI agents, hosted at pilldrops.com or on your own servers with the
[open-source engine](https://github.com/pilldrops-oss/pilldrops). Every sandbox
is an isolated Linux machine (a microVM on KVM nodes, a container on Docker
nodes) that can host apps on a preview URL.

## Setup (once)

```bash
# Hosted: a key from https://pilldrops.com/dashboard is all you need
export PILLDROPS_API_KEY=sf_live_...

# Self-hosted: your server and its key (see the engine's README, Quick start)
export PILLDROPS_API_URL=http://localhost:8080
export PILLDROPS_API_KEY=$(cat /var/lib/sandboxd/bootstrap.key)

# Python examples
pip install pilldrops

# JavaScript examples
npm install @pilldrops/sdk
```

Already using the CLI? `pilldrops login` stores a credential that the SDKs
pick up automatically — no env var needed.

## Examples

| # | Example | Shows | Run |
|---|---------|-------|-----|
| 01 | [Code interpreter](01-code-interpreter/) | Upload a CSV, run model-written pandas, download the chart | `python main.py` |
| 02 | [Browser automation](02-browser-automation/) | Scrape a page with Playwright — Chromium pre-baked in the template | `node index.mjs` |
| 03 | [Untrusted code](03-untrusted-code/) | Run user-submitted code behind a hardware boundary with CPU/RAM/time caps | `python main.py` |
| 04 | [Coding agent](04-coding-agent/) | Give Claude Code a real machine: clone a repo, let it work, pull the diff (hosted only: needs the `claude` template) | `bash run.sh` |
| 05 | [App preview](05-app-preview/) | Run a Node server and get a public, shareable URL | `bash run.sh` |
| 06 | [Evals at scale](06-evals-at-scale/) | Fan out one sandbox per rollout — clean state every time | `python main.py` |
| 07 | [MCP for agents](07-mcp-for-agents/) | Let Claude / Cursor drive sandboxes directly — one line | README |
| 08 | [CLI tour](08-cli-tour/) | The whole journey from the terminal: create → exec → preview → history | `bash tour.sh` |
| 09 | [Agent chat](09-agent-chat/) | Your own chat app for a coding agent: chats it remembers, replies streamed live (hosted only) | `node server.mjs` |
| 10 | [Private networking](10-private-networking/) | Reach a service on your own network from a sandbox, through a connector, and revoke it | `bash demo.sh` |
| 11 | [Android + Appium](11-android-appium/) | Run an Appium test on cloud Android 14 emulators, two at once (hosted only) | `python main.py` |
| 12 | [Android agent](12-android-agent/) | Claude operates a cloud Android phone from screenshots, then adb checks the result (hosted only) | `python main.py` |
| 13 | [Computer use](13-computer-use/) | Claude drives a Linux desktop with Anthropic's computer toolset and xdotool | `python main.py` |
| 14 | [browser-use](14-browser-use/) | browser-use runs locally and drives the sandbox's Chromium over CDP | `python main.py` |

## The 30-second version

```python
from pilldrops import Sandbox

with Sandbox.create(template="python-3.11") as sb:
    print(sb.run("python -c 'print(2 + 2)'").stdout)   # 4
```

## Links

- [The engine](https://github.com/pilldrops-oss/pilldrops) — run your own server
- `/docs` on your server — the interactive API reference, every endpoint runnable in the browser
- `/guides` on your server — step-by-step walkthroughs, one per use case
- SDKs: [Python](https://github.com/pilldrops-oss/pilldrops-python) ·
  [JavaScript/TypeScript](https://github.com/pilldrops-oss/pilldrops-js) ·
  [CLI](https://github.com/pilldrops-oss/pilldrops-cli)

## License

MIT — use these however you like.
