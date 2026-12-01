# 19 — Streaming code tool in a chat UI

A chat page where Claude's reply, the code it decides to run, and that code's output all appear
as they happen. Claude gets a `run_python` tool. Its code runs in a PillDrops sandbox, and the
server relays each line of output to the page the moment it is printed, instead of after the
program ends.

```bash
export PILLDROPS_API_KEY=sf_live_... ANTHROPIC_API_KEY=sk-ant-...
npm install @pilldrops/sdk@1.5.2 @anthropic-ai/sdk@1.15.0
node server.mjs
# open http://localhost:3000
```

`server.mjs` is the whole backend: about 120 lines with no framework. `index.html` is the page.
Both stream with Server-Sent Events:

- Claude's text comes from `anthropic.messages.stream()`.
- Code output comes from the sandbox's streaming exec endpoint, `POST /v1/sandboxes/{id}/exec/stream`,
  which sends `stdout`, `stderr` and `exit` frames as the program runs. The SDKs do not wrap it
  yet, so the server calls it with `fetch`.

Measured on pilldrops.com on 2026-12-01 with "Estimate pi with 10 batches of 2 million random
points, printing each estimate":

```
2.4 s  the code appears
3.3 s  Batch 1: 3.139416
 ...   one line per batch, each sent on its own
3.8 s  Mean: 3.141595, error: +0.000003, std of batches: 0.001220
3.9 s  exit code 0
8.5 s  Claude's summary has finished streaming
```

A program that sleeps between prints shows the same thing in the page: a 12-second countdown
arrived one line per second.

## Notes

- One sandbox and one conversation serve the whole server, which suits one person running it
  locally. For several users, keep a sandbox and a `messages` list per session.
- The sandbox lives for an hour (`timeout: 3600`) and is deleted on Ctrl-C. Files Claude writes
  stay there between messages, so it can build on earlier results.
- Python runs with `-u`, so `print` reaches the page at once; without it, output is buffered
  until the program ends.
- The code is shown when it starts running, not while Claude writes it.
