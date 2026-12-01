# 09 — Agent chat

Your own chat app for a coding agent. Each chat is a conversation with Claude
Code running in a sandbox: it writes files, runs them, and remembers the chat
when you come back. Replies stream in as the agent works. Copy it and make it
yours: one Node server (`server.mjs`) and one page (`index.html`), no
dependencies besides the SDK.

Agent templates run on [pilldrops.com](https://pilldrops.com). Save your
Anthropic key in the dashboard's Vault as `ANTHROPIC_API_KEY` first; the
sandbox gets it by name, so it never passes through this app.

```bash
export PILLDROPS_API_KEY=sf_live_...
npm install @pilldrops/sdk
node server.mjs                     # prints the sandbox id it created
# open http://localhost:3000
```

Run `SANDBOX_ID=sb-... node server.mjs` next time to reuse that sandbox and
its chats. When you are done with it, delete it with
`pilldrops sandbox rm sb-... --confirm` or from the dashboard. An idle sandbox goes on standby and wakes on the next message.
`TEMPLATE=codex` picks another agent; it needs its own key in the vault.

## How it works

| Browser | Server | SDK |
|---|---|---|
| list chats | `GET /api/chats` | `agent.chats()` |
| open a chat | `GET /api/chats/:id` | `agent.turns()`, filtered to that chat |
| send a message | `POST /api/messages` | `agent.ask(message, { thread: chat \|\| 'new' })` |
| watch the reply | `GET /api/stream` (SSE) | `agent.events({ sinceSeq })`, filtered to the turn |
| rename or archive | `PATCH /api/chats/:id` | `agent.updateChat(id, { title, archived })` |

A chat is named by the id of its first turn; send that id as `thread` to
continue it.

The server holds your API key and listens on localhost only. Anyone who can
reach it can spend your credits, so add your own sign-in before you put it on
the internet.
