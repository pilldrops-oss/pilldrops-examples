"""Files that survive between chat turns: one sandbox per thread, paused between turns.

    python main.py --thread demo "Make cities.csv with five cities and their populations"
    python main.py --thread demo "Add a column with the population in millions and show the file"
    python main.py --thread demo --forget

Each run is one turn. The second turn resumes the same sandbox, so cities.csv, installed
packages and running processes are still there, and Claude sees the earlier turns. Threads
are remembered in threads.json; --forget deletes the thread and its sandbox.
"""
import argparse
import json
import pathlib

import anthropic
from pilldrops import APIError, Sandbox

STATE = pathlib.Path("threads.json")
MODEL = "claude-opus-5-5"
KEEP_SECONDS = 24 * 3600  # how long a quiet thread keeps its sandbox
SYSTEM = ("You work in a Linux sandbox through the run_python tool. Files you write stay there "
          "between the user's messages, so build on what earlier turns made.")
TOOLS = [{
    "name": "run_python",
    "description": "Run Python 3 code in the sandbox and return what it prints. Print every result you need.",
    "input_schema": {"type": "object", "properties": {"code": {"type": "string"}}, "required": ["code"]},
}]


def sandbox_for(thread):
    """The thread's sandbox, resumed; a new one if it has none or it has expired."""
    if thread.get("sandbox"):
        try:
            sb = Sandbox.connect(thread["sandbox"])
            if sb.status == "paused":
                sb.resume()
            return sb
        except APIError:
            print("(this thread's sandbox has expired; starting a new one)")
            thread["messages"] = []
    sb = Sandbox.create(template="code-interpreter")
    thread["sandbox"] = sb.id
    return sb


def answer(sb, messages, client):
    """Runs Claude, and every tool call it makes, until it replies in text."""
    while True:
        resp = client.messages.create(model=MODEL, max_tokens=8000, system=SYSTEM, tools=TOOLS, messages=messages)
        messages.append({"role": "assistant", "content": [b.model_dump(exclude_none=True) for b in resp.content]})
        if resp.stop_reason != "tool_use":
            return "".join(b.text for b in resp.content if b.type == "text")
        results = []
        for block in resp.content:
            if block.type == "tool_use":
                r = sb.run_code(block.input["code"], "python")
                results.append({
                    "type": "tool_result", "tool_use_id": block.id,
                    "content": f"exit code {r.exit_code}\nstdout:\n{r.stdout}\nstderr:\n{r.stderr}",
                })
        messages.append({"role": "user", "content": results})


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("message", nargs="?")
    p.add_argument("--thread", default="default")
    p.add_argument("--forget", action="store_true", help="delete the thread and its sandbox")
    args = p.parse_args()

    threads = json.loads(STATE.read_text()) if STATE.exists() else {}
    thread = threads.setdefault(args.thread, {"messages": []})

    if args.forget:
        if thread.get("sandbox"):
            try:
                Sandbox.connect(thread["sandbox"]).kill()
            except APIError:
                pass  # already gone
        del threads[args.thread]
        STATE.write_text(json.dumps(threads, indent=1))
        print(f"forgot thread {args.thread}")
        return
    if not args.message:
        p.error("give a message, or --forget")

    sb = sandbox_for(thread)
    thread["messages"].append({"role": "user", "content": args.message})
    try:
        print(answer(sb, thread["messages"], anthropic.Anthropic()))
    finally:
        # A sandbox is deleted at its expiry even while paused, so each turn pushes that out.
        # The server caps it at the plan's session length (4 h on the free plan).
        sb.set_timeout(KEEP_SECONDS)
        # Paused, it keeps its memory and disk and is billed for storage only.
        sb.pause()
        STATE.write_text(json.dumps(threads, indent=1))
        print(f"\n[thread {args.thread}: sandbox {sb.id} paused]")


if __name__ == "__main__":
    main()
