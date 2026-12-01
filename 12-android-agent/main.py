"""Android agent: Claude operates a cloud Android 14 emulator from screenshots.

Claude sees the phone screen and sends taps and keystrokes through Anthropic's computer toolset;
this loop carries them out on the emulator with adb. The script then checks the result itself.

    export PILLDROPS_API_KEY=sf_live_...
    export ANTHROPIC_API_KEY=sk-ant-...
    python main.py
"""
import shlex
import time

import anthropic
from pilldrops import Sandbox

TASK = "Turn on Airplane mode in Settings. Tell me when it is on."
CHECK = "adb shell settings get global airplane_mode_on"  # prints 1 when it is on
KEYS = {"Return": "KEYCODE_ENTER", "Enter": "KEYCODE_ENTER", "Escape": "KEYCODE_BACK", "BackSpace": "KEYCODE_DEL",
        "Home": "KEYCODE_HOME", "Tab": "KEYCODE_TAB", "space": "KEYCODE_SPACE"}
# Members a touch screen has no use for; the toolset leaves them out of Claude's choices.
OFF = ["zoom", "hold_key", "left_mouse_down", "left_mouse_up", "cursor_position", "middle_click",
       "right_click", "triple_click", "mouse_move"]


def act(sb: Sandbox, name: str, args: dict) -> list | str:
    """Carry out one toolset call on the emulator and return its tool_result content."""
    x, y = args.get("coordinate", (None, None))
    if name == "screenshot":
        png = sb.run("adb exec-out screencap -p | base64 -w0").stdout
        return [{"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": png}}]
    if name == "left_click":
        sb.run(f"adb shell input tap {x} {y}").check()
    elif name == "double_click":
        sb.run(f"adb shell input tap {x} {y} && adb shell input tap {x} {y}").check()
    elif name == "left_click_drag":
        sx, sy = args["start_coordinate"]
        sb.run(f"adb shell input swipe {sx} {sy} {x} {y} 400").check()
    elif name == "scroll":
        x, y = x or 360, y or 760
        d = 150 * args["scroll_amount"]
        dx, dy = {"up": (0, d), "down": (0, -d), "left": (d, 0), "right": (-d, 0)}[args["scroll_direction"]]
        sb.run(f"adb shell input swipe {x} {y} {x + dx} {y + dy} 300").check()
    elif name == "type":
        # adb hands the command to the device's shell, so quote for both shells.
        text = shlex.quote(args["text"].replace(" ", "%s"))
        sb.run(f"adb shell {shlex.quote('input text ' + text)}").check()
    elif name == "key":
        sb.run(f"adb shell input keyevent {KEYS.get(args['text'], 'KEYCODE_' + args['text'].upper())}").check()
    elif name == "wait":
        time.sleep(min(args["duration"], 10))
    else:
        raise ValueError(f"{name} is not supported on a phone")
    return "OK"


client = anthropic.Anthropic()
with Sandbox.create(template="android-headless", timeout=900) as sb:
    # sys.boot_completed can say 1 before Android's services are up; wait for the one Settings needs.
    deadline = time.time() + 300
    while "found" not in sb.run("timeout 8 adb shell service check settings", timeout=30).stdout:
        if time.time() > deadline:
            raise SystemExit("the emulator did not become ready within 5 minutes")
        time.sleep(5)
    print("emulator ready, before:", sb.run(CHECK).stdout.strip())
    messages = [{"role": "user", "content": TASK}]
    for turn in range(30):
        response = client.beta.messages.create(
            model="claude-opus-5-5",
            max_tokens=16000,
            output_config={"effort": "medium"},
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",  # on a policy refusal, the API retries on another model in the same call
            tools=[{"type": "computer_toolset_20260801", "configs": {m: {"enabled": False} for m in OFF}}],
            messages=messages,
        )
        messages.append({"role": "assistant", "content": response.content})
        if response.stop_reason in ("refusal", "max_tokens"):
            print(f"stopped: {response.stop_reason}")
            break
        calls = [b for b in response.content if b.type == "tool_use"]
        if not calls:
            print("\n".join(b.text for b in response.content if b.type == "text"))
            break
        results = []
        for call in calls:
            print(f"→ {call.name} {call.input or ''}")
            try:
                content, is_error = act(sb, call.name, call.input or {}), False
            except Exception as err:  # tell Claude what failed so it can try something else
                content, is_error = str(err), True
            results.append({"type": "tool_result", "tool_use_id": call.id, "toolset_name": "computer",
                            "content": content, "is_error": is_error})
        messages.append({"role": "user", "content": results})
    else:
        print("stopped after 30 turns")
    on = sb.run(CHECK).stdout.strip() == "1"
    print("checked with adb:", "PASS, Airplane mode is on" if on else "FAIL, Airplane mode is off")
