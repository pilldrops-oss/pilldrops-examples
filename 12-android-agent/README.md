# 12 — An AI agent that uses an Android phone

Claude operates a cloud Android 14 emulator from screenshots: it taps, swipes and types through
Anthropic's computer toolset (`computer_toolset_20260801`), and `main.py` carries each action out
with `adb`. The task here is to turn on Airplane mode; afterwards the script checks the result
with `adb` itself rather than trusting the model's answer. Hosted only: the `android-headless`
template needs a KVM node.

```bash
export PILLDROPS_API_KEY=sf_live_...
export ANTHROPIC_API_KEY=sk-ant-...
pip install "pilldrops>=1.5.2" anthropic
python main.py
```

Expected output, measured on pilldrops.com on 2026-12-01 (about 60 s):

```
emulator ready, before: 0
→ screenshot
→ left_click_drag {'start_coordinate': [360, 1000], 'coordinate': [360, 300]}
→ left_click {'coordinate': [310, 628]}
→ left_click {'coordinate': [630, 933]}
→ screenshot
Airplane mode is now on. I turned it on in Settings under Network & internet.
checked with adb: PASS, Airplane mode is on
```

## How it works

- Taps become `adb shell input tap`, drags and scrolls `input swipe`, text `input text`, keys
  `input keyevent`. Screenshots come from `adb exec-out screencap`.
- Mouse-only members (right click, hover, zoom) are switched off in the toolset's `configs`.
- The screen is 720x1520, and coordinates come back in that space.
- Change `TASK` and `CHECK` for your own app: write the APK to `apks/` in the sandbox (it is
  installed and opened once Android is ready), then describe what to do and how to verify it.
  Over MCP, the `android_screen`, `android_act` and `android_install` tools do the same without code.

See also [11 — Android + Appium](../11-android-appium/) for scripted tests on the same emulator.
