// Browser automation: scrape Hacker News titles with Playwright.
// The `playwright` template has Chromium pre-baked — no 300 MB download,
// the browser is just there.
//
//   export PILLDROPS_API_KEY=sf_live_...
//   npm install @pilldrops/sdk
//   node index.mjs
import { fileURLToPath } from 'node:url'
import { Sandbox } from '@pilldrops/sdk'

const sb = await Sandbox.create({ template: 'playwright' })
try {
  // upload paths are relative to the sandbox workspace
  await sb.upload(fileURLToPath(new URL('./scrape.js', import.meta.url)), 'scrape.js')
  const r = await sb.run('node scrape.js', '', 90)
  if (r.exitCode !== 0) {
    console.error(`scrape failed (exit ${r.exitCode}):\n${r.stderr}`)
    process.exitCode = 1
  } else {
    console.log(r.stdout)
  }
} finally {
  await sb.kill()
}
