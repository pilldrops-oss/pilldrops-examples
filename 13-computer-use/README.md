# 13 — Computer use on a cloud Linux desktop

Claude operates a real Linux desktop: it looks at screenshots and sends clicks and keystrokes
through Anthropic's computer toolset (`computer_toolset_20260801`). The `desktop` template gives
you the screen; `main.py` carries out each action with `xdotool` and returns screenshots with
`scrot`.

```bash
export PILLDROPS_API_KEY=sf_live_...
export ANTHROPIC_API_KEY=sk-ant-...
pip install "pilldrops>=1.5.2" anthropic
python main.py
```

Expected output, measured on pilldrops.com on 2026-12-01 (about 15 s):

```
desktop: https://6080-sb-....pilldrops.app/  (private; open it from the dashboard to watch)
→ screenshot
→ left_click {'coordinate': [800, 62]}
→ type {'text': 'https://example.com\n'}
→ screenshot
The page title is "Example Domain".
```

Pass your own task as the first argument: `python main.py "Open a terminal and run uname -a"`.

## How it works

- One `tools` entry, `{"type": "computer_toolset_20260801"}`, with the members this loop does not
  carry out switched off in `configs`.
- Each `tool_use` block's `name` is the action (`screenshot`, `left_click`, `type`, ...). Every
  `tool_result` echoes `"toolset_name": "computer"`; only screenshots carry an image.
- The screen is 1920x1080, and coordinates come back in that space.
- `fallbacks="default"` lets the API retry on another model in the same call if a request is
  declined.

Full guide: [pilldrops.com/guides/computer-use](https://pilldrops.com/guides/computer-use)
