# 11 — Android + Appium in the cloud

Run an Appium test on a real Android 14 emulator without installing Android
Studio, and run several at once. Each run gets its own emulator in its own
sandbox, so tests never share state. Hosted only: the `android-headless`
template needs a KVM node.

```bash
export PILLDROPS_API_KEY=sf_live_...
pip install pilldrops
python main.py
```

Expected output, one line per emulator, plus `screen-1.png` and `screen-2.png`:

```
run 1: emulator ready in 21s, done in 56s — PASS: Settings → Network & internet
run 2: emulator ready in 21s, done in 57s — PASS: Settings → Network & internet
```

Measured on pilldrops.com on 2026-12-01. The screen is 720x1520.

## How it works

- `android-headless` boots an Android 14 emulator with Appium 3 and the
  UiAutomator2 driver already running on port 4723 inside the sandbox.
- The test in `test_settings.py` is plain Appium. It runs inside the sandbox,
  next to the emulator, so the Appium port is never exposed.
- Swap in your own test: copy your suite in the same way and write your APK to
  `apks/` in the sandbox (`pilldrops cp app.apk <id>:apks/`). It is installed and
  opened as soon as Android is ready, and `pilldrops/status.json` reports the result.

## Notes

- `sys.boot_completed` can report 1 before Android's services are up. The
  script waits for the `settings` service, which Appium needs.
- Files go in and out through `run()` with base64.
- Want to watch the screen? Use the `android` template instead: its preview URL
  shows the emulator in the browser.

Full guide: [pilldrops.com/guides/mobile-testing](https://pilldrops.com/guides/mobile-testing)
