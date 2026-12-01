"""Computer use: Claude drives a real Linux desktop in a PillDrops sandbox.

Claude sees screenshots and sends clicks and keystrokes through Anthropic's computer toolset;
this loop carries them out on the sandbox's desktop with xdotool.

    export PILLDROPS_API_KEY=sf_live_...
    export ANTHROPIC_API_KEY=sk-ant-...
    python main.py "Open https://example.com in the browser and tell me the page title."
"""
import sys

import anthropic
from pilldrops import Sandbox

TASK = sys.argv[1] if len(sys.argv) > 1 else "Open https://example.com in the browser and tell me the page title."
X = "DISPLAY=:0 xdotool"
SCROLL_BUTTON = {"up": 4, "down": 5, "left": 6, "right": 7}
# Members this loop does not carry out; the toolset leaves them out of Claude's choices.
OFF = ["zoom", "hold_key", "left_mouse_down", "left_mouse_up", "cursor_position", "middle_click"]


def act(sb: Sandbox, name: str, args: dict) -> list | str:
    """Carry out one toolset call on the desktop and return its tool_result content."""
    x, y = args.get("coordinate", (None, None))
    click = {"left_click": "click 1", "right_click": "click 3", "double_click": "click --repeat 2 1", "triple_click": "click --repeat 3 1"}
    if name == "screenshot":
        png = sb.run("DISPLAY=:0 scrot -o /tmp/s.png && base64 -w0 /tmp/s.png").stdout
        return [{"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": png}}]
    if name in click:
        move = f"mousemove {x} {y} " if x is not None else ""
        sb.run(f"{X} {move}{click[name]}").check()
    elif name == "mouse_move":
        sb.run(f"{X} mousemove {x} {y}").check()
    elif name == "left_click_drag":
        sx, sy = args["start_coordinate"]
        sb.run(f"{X} mousemove {sx} {sy} mousedown 1 mousemove {x} {y} mouseup 1").check()
    elif name == "type":
        sb.run(f"{X} type --delay 20 -- {quote(args['text'])}").check()
    elif name == "key":
        sb.run(f"{X} key --repeat {args.get('repeat') or 1} -- {quote(args['text'])}").check()
    elif name == "scroll":
        move = f"mousemove {x} {y} " if x is not None else ""
        sb.run(f"{X} {move}click --repeat {args['scroll_amount']} {SCROLL_BUTTON[args['scroll_direction']]}").check()
    elif name == "wait":
        sb.run(f"sleep {min(args['duration'], 10)}")
    return "OK"


def quote(s: str) -> str:
    return "'" + s.replace("'", "'\\''") + "'"


client = anthropic.Anthropic()
with Sandbox.create(template="desktop", timeout=900) as sb:
    print(f"desktop: {sb.url}  (private; open it from the dashboard to watch)")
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
            results.append({"type": "tool_result", "tool_use_id": call.id, "toolset_name": "computer",
                            "content": act(sb, call.name, call.input or {})})
        messages.append({"role": "user", "content": results})
    else:
        print("stopped after 30 turns")
