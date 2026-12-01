// Prompt to live app: Claude writes a React app, Vite serves it from a sandbox, and every
// further prompt rewrites it while the page you have open updates in place.
//
//   node main.mjs "a tip calculator with a dark theme" "let people split the bill"
//
// Each argument is one change, applied in order. In a terminal, it then asks for more.
import Anthropic from '@anthropic-ai/sdk'
import { Sandbox } from '@pilldrops/sdk'
import { createInterface } from 'node:readline/promises'

const PORT = 5173
const prompts = process.argv.slice(2)
if (prompts.length === 0) prompts.push('A tip calculator with a dark theme')

const project = {
  'package.json': JSON.stringify({
    name: 'app', private: true, type: 'module',
    scripts: { dev: `vite --host 0.0.0.0 --port ${PORT}` },
    dependencies: { react: '19.2.0', 'react-dom': '19.2.0' },
    devDependencies: { vite: '7.1.12', '@vitejs/plugin-react': '5.1.0' },
  }, null, 2),
  // The preview is served on another host name over https, so allow any host and point
  // the live-reload socket at port 443.
  'vite.config.js': `import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
export default defineConfig({ plugins: [react()], server: { allowedHosts: true, hmr: { clientPort: 443 } } })
`,
  'index.html': `<!doctype html>
<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>App</title></head>
<body><div id="root"></div><script type="module" src="/src/main.jsx"></script></body></html>
`,
  'src/main.jsx': `import { createRoot } from 'react-dom/client'
import App from './App.jsx'
createRoot(document.getElementById('root')).render(<App />)
`,
  'src/App.jsx': `export default function App() { return <p>Writing your app…</p> }
`,
}

const anthropic = new Anthropic()

// Returns the whole new src/App.jsx for a request, given the current one.
async function writeApp(request, current) {
  const msg = await anthropic.messages.create({
    model: 'claude-opus-5-5',
    max_tokens: 16000,
    system: 'You write src/App.jsx, the single component of a Vite + React 19 app. Only react is ' +
      'installed. Style with inline styles or a <style> element. Reply with the complete file and ' +
      'nothing else: no Markdown fences, no explanation.',
    messages: [{
      role: 'user',
      content: current ? `Current src/App.jsx:\n\n${current}\n\nChange it: ${request}` : request,
    }],
  })
  const text = msg.content.filter((b) => b.type === 'text').map((b) => b.text).join('')
  return text.replace(/^\s*```\w*\n/, '').replace(/\n```\s*$/, '\n')
}

// Previews need a token unless made public; this one is meant to be opened in a browser.
async function makePublic(id) {
  const api = process.env.PILLDROPS_API_URL || 'https://pilldrops.com'
  const res = await fetch(`${api}/v1/sandboxes/${id}/preview-access`, {
    method: 'POST',
    headers: { Authorization: `Bearer ${process.env.PILLDROPS_API_KEY}`, 'Content-Type': 'application/json' },
    body: JSON.stringify({ public: true }),
  })
  if (!res.ok) throw new Error(`preview-access: ${res.status} ${await res.text()}`)
}

async function waitUntilServing(url) {
  for (let i = 0; i < 60; i++) {
    const res = await fetch(url).catch(() => null)
    if (res?.ok) return
    await new Promise((r) => setTimeout(r, 1000))
  }
  throw new Error(`${url} did not start serving within a minute`)
}

const sb = await Sandbox.create({ template: 'node', timeout: 1800 })
try {
  for (const [path, content] of Object.entries(project)) await sb.writeFile(`app/${path}`, content)
  const install = await sb.run('cd app && npm install --no-audit --no-fund', undefined, 300)
  if (install.exitCode !== 0) throw new Error(`npm install failed:\n${install.stderr}`)
  await sb.run('cd app && (nohup npm run dev > vite.log 2>&1 &)')
  await makePublic(sb.id)
  const url = sb.host(PORT)
  await waitUntilServing(url)
  console.log(`Live at ${url}  (open it now; it updates as each change lands)`)

  let app = ''
  const apply = async (request) => {
    const started = Date.now()
    app = await writeApp(request, app)
    await sb.writeFile('app/src/App.jsx', app)
    console.log(`Applied in ${Math.round((Date.now() - started) / 1000)} s: ${request}`)
  }
  for (const request of prompts) await apply(request)

  if (process.stdin.isTTY) {
    const rl = createInterface({ input: process.stdin, output: process.stdout })
    for (;;) {
      const request = (await rl.question('Next change (empty to stop): ')).trim()
      if (!request) break
      await apply(request)
    }
    rl.close()
  } else {
    const hold = Number(process.env.HOLD_SECONDS || 60)
    console.log(`Keeping it up for ${hold} s.`)
    await new Promise((r) => setTimeout(r, hold * 1000))
  }
} finally {
  await sb.kill()
}
