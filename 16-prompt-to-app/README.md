# 16 — Prompt to live app

The core of an AI app builder in one file. Claude writes a React app from your prompt, Vite
serves it from a sandbox on a public URL, and every further prompt rewrites it. The page you have
open updates in place through Vite's hot reload, with no refresh.

```bash
export PILLDROPS_API_KEY=sf_live_...
export ANTHROPIC_API_KEY=sk-ant-...
npm install @anthropic-ai/sdk@1.15.0 @pilldrops/sdk@1.6.0   # the versions this was tested with
node main.mjs "A tip calculator with a dark theme" "Let people split the bill between 1 to 10 people"
```

Each argument is one change, applied in order. Run in a terminal, it then asks for the next change
until you press Enter on an empty line; the sandbox is deleted when it stops.

Expected output, measured on pilldrops.com on 2026-12-01:

```
Live at https://5173-sb-....pilldrops.app/  (open it now; it updates as each change lands)
Applied in 35 s: A tip calculator with a dark theme
Applied in 39 s: Let people split the bill between 1 to 10 people
Next change (empty to stop):
```

## How it works

1. A `node` sandbox gets a minimal Vite + React project and runs `npm install`.
2. `npm run dev` serves it on port 5173; the preview is made public so anyone with the URL can
   open it.
3. For each prompt, Claude returns the whole new `src/App.jsx`. Writing it into the sandbox is
   enough: Vite notices the change and pushes it to every open page.

## Notes

- `vite.config.js` sets `allowedHosts: true` (the preview is another host name) and
  `hmr.clientPort: 443` (the page is served over https on the standard port).
- The preview is public: anyone with the URL can open the app while the sandbox runs. Drop
  `public: true` from `Sandbox.create` to keep it private; then open it from the sandbox's Preview tab in the
  dashboard.
- Claude is told only React is installed. To let it use more, add packages to `package.json`
  before `npm install`, and say so in the system prompt.
- Ask for one change at a time; each one rewrites the whole file, so small steps keep it on track.
