// Agent chat: your own chat app for a coding agent, in one small server.
// The server holds the API key; the browser only talks to this server.
//
//   export PILLDROPS_API_KEY=sf_live_...
//   npm install @pilldrops/sdk
//   node server.mjs                      # creates a claude sandbox
//   SANDBOX_ID=sb-... node server.mjs    # reuses one, chats included
import { createServer } from 'node:http'
import { readFileSync } from 'node:fs'
import { Sandbox, Agent } from '@pilldrops/sdk'

const port = Number(process.env.PORT || 3000)
const page = readFileSync(new URL('./index.html', import.meta.url))

let sandboxId = process.env.SANDBOX_ID
if (!sandboxId) {
  const sb = await Sandbox.create({
    template: process.env.TEMPLATE || 'claude',
    secretRefs: ['ANTHROPIC_API_KEY'],
    agentMode: 'autonomous',
  })
  sandboxId = sb.id
  console.log(`created ${sandboxId}; next time run SANDBOX_ID=${sandboxId} node server.mjs`)
}
const agent = new Agent(sandboxId)

async function readJSON(req) {
  let body = ''
  for await (const chunk of req) body += chunk
  return JSON.parse(body || '{}')
}

function send(res, status, value) {
  res.writeHead(status, { 'Content-Type': 'application/json' })
  res.end(JSON.stringify(value))
}

// Relays one turn's output as Server-Sent Events, then its final state.
async function streamTurn(res, turnId, sinceSeq) {
  res.writeHead(200, { 'Content-Type': 'text/event-stream', 'Cache-Control': 'no-cache' })
  const abort = new AbortController()
  res.on('close', () => abort.abort())
  try {
    for await (const ev of agent.events({ sinceSeq, signal: abort.signal })) {
      if (ev.turn_id !== turnId) continue
      if (ev.type === 'turn.output') {
        res.write(`event: text\ndata: ${JSON.stringify(ev.payload.text)}\n\n`)
      }
      if (['turn.finished', 'turn.failed', 'turn.interrupted'].includes(ev.type)) break
    }
    res.write(`event: done\ndata: ${JSON.stringify(await agent.turn(turnId))}\n\n`)
  } catch (err) {
    if (!abort.signal.aborted) res.write(`event: failed\ndata: ${JSON.stringify(String(err.message))}\n\n`)
  }
  res.end()
}

createServer(async (req, res) => {
  const url = new URL(req.url, 'http://localhost')
  const chatPath = url.pathname.match(/^\/api\/chats\/([^/]+)$/)
  try {
    if (req.method === 'GET' && url.pathname === '/') {
      res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' })
      return res.end(page)
    }
    if (req.method === 'GET' && url.pathname === '/api/chats') {
      return send(res, 200, (await agent.chats()).filter((c) => !c.archived))
    }
    if (req.method === 'GET' && chatPath) {
      const turns = (await agent.turns()).filter((t) => (t.chat || t.id) === chatPath[1]).reverse()
      return send(res, 200, turns.map((t) => ({ id: t.id, request: t.request, response: t.response, state: t.state, error: t.error })))
    }
    if (req.method === 'PATCH' && chatPath) {
      return send(res, 200, await agent.updateChat(chatPath[1], await readJSON(req)))
    }
    if (req.method === 'POST' && url.pathname === '/api/messages') {
      const { message, chat } = await readJSON(req)
      if (typeof message !== 'string' || !message.trim()) return send(res, 400, { error: 'message is required' })
      const turn = await agent.ask(message, { thread: chat || 'new' })
      // A chat is named by the turn that started it.
      return send(res, 202, { turn: turn.turn_id, seq: turn.seq, chat: chat || turn.turn_id })
    }
    if (req.method === 'GET' && url.pathname === '/api/stream') {
      return streamTurn(res, url.searchParams.get('turn'), Number(url.searchParams.get('since') || 0))
    }
    send(res, 404, { error: 'not found' })
  } catch (err) {
    send(res, err.status || 500, { error: err.message })
  }
}).listen(port, '127.0.0.1', () => console.log(`chat on http://localhost:${port}`))
