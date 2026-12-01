# 14 — browser-use with a cloud browser

[browser-use](https://github.com/browser-use/browser-use) runs on your machine; the browser runs
in a PillDrops sandbox. The `browser` template starts Chromium and returns a `cdp_url`, which
browser-use connects to. Nothing is installed or opened locally, and every run starts from a
clean browser.

```bash
export PILLDROPS_API_KEY=sf_live_...
export ANTHROPIC_API_KEY=sk-ant-...
pip install "pilldrops>=1.5.3" browser-use==1.0.9   # the version this was tested with
python main.py
```

Expected output, measured on pilldrops.com on 2026-12-01 (about 20 s; the titles change):

```
These are the top 3 stories on the Hacker News front page right now:
1. ...
2. ...
3. ...
```

Pass your own task as the first argument. The same `sb.cdp_url` works with Playwright
(`chromium.connect_over_cdp(sb.cdp_url)`) and Puppeteer (`puppeteer.connect({ browserWSEndpoint })`).

## Notes

- `cdp_url` carries its own token. Treat it like a password while the sandbox is running.
- browser-use's own LLM settings apply; this example uses `claude-opus-5-5`.
- On macOS with python.org Python, run "Install Certificates.command" once if the connection
  fails with `CERTIFICATE_VERIFY_FAILED`.

Full guide: [pilldrops.com/guides/browser-automation](https://pilldrops.com/guides/browser-automation)
