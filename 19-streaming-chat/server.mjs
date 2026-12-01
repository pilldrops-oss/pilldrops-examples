// A chat page where Claude's reply, the code it writes and that code's output all stream in
// as they happen. The code runs in a PillDrops sandbox; this server only relays.
//
//   node server.mjs        then open http://localhost:3000
import Anthropic from '@anthropic-ai/sdk'
import { Sandbox } from '@pilldrops/sdk'
import { createServer } from 'node:http'
import { readFile } from 'node:fs/promises'

const PORT = Number(process.env.PORT || 3000)
const API = process.env.PILLDROPS_API_URL || 'https://pilldrops.com'
const MODEL = 'claude-opus-5-5'
const SYSTEM = 'You can run Python 3 in a Linux sandbox with the run_python tool; numpy, pandas and ' +
  'matplotlib are installed. Use it whenever an answer needs computing. Print progress for long jobs. ' +
  'Answer in plain text without Markdown; the page shows your reply as is.'
const TOOLS = [{
  name: 'run_python',
  description: 'Run Python 3 code in the sandbox. Its output streams to the user as it is printed. ' +
    'Files persist between calls.',
  input_schema: { type: 'object', properties: { code: { type: 'string' } }, required: ['code'] },
}]

const anthropic = new Anthropic()
// ponytail: one sandbox and one conversation for the whole server; key both by a session id
// when more than one person uses it.
const sb = await Sandbox.create({ template: 'code-interpreter', timeout: 3600 })
const messages = []

// Runs code in the sandbox through the streaming exec endpoint, calling onOutput with each
// chunk of stdout or stderr as it arrives. Resolves with the full output and exit code.
async function runPython(code, onOutput) {
  const file = `cell_${Date.now()}.py`
  await sb.writeFile(file, code)
  const res = await fetch(`${API}/v1/sandboxes/${sb.id}/exec/stream`, {
    method: 'POST',
    headers: { Authorization: `Bearer ${process.env.PILLDROPS_API_KEY}`, 'Content-Type': 'application/json' },
    body: JSON.stringify({ cmd: `python3 -u ${file}`, timeout: 300 }),
  })
  if (!res.ok) throw new Error(`exec/stream: ${res.status} ${await res.text()}`)
  let output = ''
  let exitCode = -1
  let buffered = ''
  for await (const chunk of res.body.pipeThrough(new TextDecoderStream())) {
    buffered += chunk
    const events = buffered.split('\n\n')
    buffered = events.pop()
    for (const event of events) {
      if (!event.startsWith('data: ')) continue
      const frame = JSON.parse(event.slice(6))
      if (frame.type === 'stdout' || frame.type === 'stderr') {
        output += frame.data
        onOutput(frame.type, frame.data)
      } else if (frame.type === 'exit') {
        exitCode = frame.code
      } else if (frame.type === 'error') {
        throw new Error(frame.error)
      }
    }
  }
  return { output, exitCode }
}

// One user message: streams Claude's turns and every tool run to send() until Claude stops.
async function chat(text, send) {
  messages.push({ role: 'user', content: text })
  for (;;) {
    const stream = anthropic.messages.stream({ model: MODEL, max_tokens: 16000, system: SYSTEM, tools: TOOLS, messages })
    stream.on('text', (delta) => send({ type: 'text', delta }))
    const message = await stream.finalMessage()
    messages.push({ role: 'assistant', content: message.content })
    const calls = message.content.filter((b) => b.type === 'tool_use')
    if (calls.length === 0) return
    if (message.stop_reason === 'max_tokens') throw new Error('Claude ran out of tokens while writing code')

    const results = []
    for (const call of calls) {
      if (typeof call.input?.code !== 'string') {
        results.push({ type: 'tool_result', tool_use_id: call.id, is_error: true, content: 'code must be a string' })
        continue
      }
      send({ type: 'run', code: call.input.code })
      try {
        const { output, exitCode } = await runPython(call.input.code, (stream, data) => send({ type: stream, data }))
        send({ type: 'exit', code: exitCode })
        results.push({ type: 'tool_result', tool_use_id: call.id, content: `exit code ${exitCode}\n${output}` })
      } catch (err) {
        // Answer the tool call anyway, or the conversation cannot continue.
        send({ type: 'stderr', data: `${err.message}\n` })
        results.push({ type: 'tool_result', tool_use_id: call.id, is_error: true, content: err.message })
      }
    }
    messages.push({ role: 'user', content: results })
  }
}

const page = await readFile(new URL('./index.html', import.meta.url))

const server = createServer(async (req, res) => {
  if (req.method === 'GET' && req.url === '/') {
    res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' }).end(page)
    return
  }
  if (req.method === 'POST' && req.url === '/chat') {
    let body = ''
    for await (const chunk of req) body += chunk
    res.writeHead(200, { 'Content-Type': 'text/event-stream', 'Cache-Control': 'no-cache' })
    const send = (event) => res.write(`data: ${JSON.stringify(event)}\n\n`)
    try {
      await chat(JSON.parse(body).message, send)
    } catch (err) {
      send({ type: 'error', error: String(err.message || err) })
    }
    send({ type: 'done' })
    res.end()
    return
  }
  res.writeHead(404).end()
})

server.listen(PORT, () => console.log(`Chat on http://localhost:${PORT}  (sandbox ${sb.id}; Ctrl-C to stop)`))

process.on('SIGINT', async () => {
  await sb.kill()
  process.exit(0)
})
