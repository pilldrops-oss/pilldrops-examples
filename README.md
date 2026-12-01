# PillDrops examples

Runnable examples for [PillDrops](https://pilldrops.com): disposable computers
for AI agents, hosted at pilldrops.com or on your own servers with the
[open-source engine](https://github.com/pilldrops-oss/pilldrops). Every sandbox
is an isolated Linux machine (a microVM on KVM nodes, a container on Docker
nodes) that can host apps on a preview URL.

## Setup (once)

Get a key from [pilldrops.com/dashboard](https://pilldrops.com/dashboard), then
install what the example uses (see the "Needs" column below):

```bash
export PILLDROPS_API_KEY=sf_live_...

pip install pilldrops                 # Python examples
npm install @pilldrops/sdk            # JavaScript examples
npm install -g @pilldrops/cli         # shell examples
pilldrops login --key "$PILLDROPS_API_KEY"

export ANTHROPIC_API_KEY=sk-ant-...   # examples that call Claude
```

Self-hosting the [open-source engine](https://github.com/pilldrops-oss/pilldrops)?
Also set `PILLDROPS_API_URL` to your server and pass `--api-url` to `pilldrops login`.
Examples marked "hosted only" need templates that run on pilldrops.com.

## Examples

| # | Example | Shows | Needs | Run |
|---|---------|-------|-------|-----|
| 01 | [Code interpreter](01-code-interpreter/) | Upload a CSV, run model-written pandas, download the chart | Python SDK | `python main.py` |
| 02 | [Browser automation](02-browser-automation/) | Scrape a page with Playwright — Chromium pre-baked in the template | JS SDK | `node index.mjs` |
| 03 | [Untrusted code](03-untrusted-code/) | Run user-submitted code in an isolated sandbox with CPU/RAM/time caps | Python SDK | `python main.py` |
| 04 | [Coding agent](04-coding-agent/) | Give Claude Code a real machine: clone a repo, let it work, pull the diff (hosted only: needs the `claude` template) | CLI + Anthropic key | `bash run.sh` |
| 05 | [App preview](05-app-preview/) | Run a Node server and get a public, shareable URL | CLI | `bash run.sh` |
| 06 | [Evals at scale](06-evals-at-scale/) | Fan out one sandbox per rollout — clean state every time | Python SDK | `python main.py` |
| 07 | [MCP for agents](07-mcp-for-agents/) | Let Claude / Cursor drive sandboxes directly — one line | An MCP client | README |
| 08 | [CLI tour](08-cli-tour/) | The whole journey from the terminal: create → exec → preview → history | CLI | `bash tour.sh` |
| 09 | [Agent chat](09-agent-chat/) | Your own chat app for a coding agent: chats it remembers, replies streamed live (hosted only) | JS SDK + Anthropic key in your Vault | `node server.mjs` |
| 10 | [Private networking](10-private-networking/) | Reach a service on your own network from a sandbox, through a connector, and revoke it | CLI | `bash demo.sh` |
| 11 | [Android + Appium](11-android-appium/) | Run an Appium test on cloud Android 14 emulators, two at once (hosted only) | Python SDK | `python main.py` |
| 12 | [Android agent](12-android-agent/) | Claude operates a cloud Android phone from screenshots, then adb checks the result (hosted only) | Python SDK + Anthropic key | `python main.py` |
| 13 | [Computer use](13-computer-use/) | Claude drives a Linux desktop with Anthropic's computer toolset and xdotool | Python SDK + Anthropic key | `python main.py` |
| 14 | [browser-use](14-browser-use/) | browser-use runs locally and drives the sandbox's Chromium over CDP | Python SDK + browser-use + Anthropic key | `python main.py` |
| 15 | [Agent frameworks](15-agent-frameworks/) | A sandboxed `run_python` tool for the Vercel AI SDK, OpenAI Agents SDK and smolagents | Python or JS SDK + the framework + Anthropic key | `node ai_sdk.mjs` |
| 16 | [Prompt to live app](16-prompt-to-app/) | Claude writes a React app, Vite serves it on a public URL, and each prompt updates the open page live | JS SDK + Anthropic key | `node main.mjs "..."` |
| 17 | [Thread workspace](17-thread-workspace/) | A chat agent's files, packages and processes survive between messages: one sandbox per thread, paused in between | Python SDK + Anthropic key | `python main.py --thread demo "..."` |

## The 30-second version

```python
from pilldrops import Sandbox

with Sandbox.create(template="python-3.11") as sb:
    print(sb.run("python -c 'print(2 + 2)'").stdout)   # 4
```

## Links

- [Examples gallery](https://pilldrops.com/examples) and [templates](https://pilldrops.com/templates)
- [Guides](https://pilldrops.com/guides): step-by-step walkthroughs, one per use case
- [API reference](https://pilldrops.com/docs): every endpoint runnable in the browser
- SDKs: [Python](https://github.com/pilldrops-oss/pilldrops-python) ·
  [JavaScript/TypeScript](https://github.com/pilldrops-oss/pilldrops-js) ·
  [CLI](https://github.com/pilldrops-oss/pilldrops-cli)
- [The engine](https://github.com/pilldrops-oss/pilldrops): run your own server

## Contributing

Adding an example? Follow the existing pattern:

1. Create a folder named `NN-short-slug/` (next number, kebab-case).
2. Add a `README.md` with the setup steps, the exact run command, and the
   expected output so a reader can tell when it worked.
3. Add a row to the [Examples](#examples) table: number, linked title, what it
   shows, what it needs, and the run command.

Keep examples self-contained and runnable from their own folder.

## License

MIT — use these however you like.
