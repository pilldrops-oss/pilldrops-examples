"""Android + Appium: run a test on cloud Android 14 emulators, several at once.

Each run gets its own emulator in its own sandbox. The Appium server is already
running inside it, so the test runs next to the emulator and nothing is exposed.

    export PILLDROPS_API_KEY=sf_live_...
    python main.py
"""
import base64
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from pilldrops import Sandbox

RUNS = 2  # one emulator each; raise it as far as your plan's concurrency allows
TEST = base64.b64encode(Path("test_settings.py").read_bytes()).decode()


def wait_until(sb: Sandbox, cmd: str, want: str, limit: int = 300) -> None:
    deadline = time.time() + limit
    while want not in sb.run(cmd, timeout=30).stdout:
        if time.time() > deadline:
            raise TimeoutError(f"{cmd!r} never printed {want!r}")
        time.sleep(5)


def run(n: int) -> str:
    start = time.time()
    with Sandbox.create(template="android-headless", timeout=900) as sb:
        # boot_completed can say 1 before Android's services are up; wait for the one Appium needs.
        wait_until(sb, "timeout 8 adb shell service check settings", "found")
        wait_until(sb, "python3 -c \"import urllib.request; print(urllib.request.urlopen('http://127.0.0.1:4723/status').status)\"", "200")
        ready = time.time() - start
        sb.run("python3 -m venv ~/v && ~/v/bin/pip install -q Appium-Python-Client", timeout=300).check()
        sb.run(f"echo {TEST} | base64 -d > test_settings.py").check()
        result = sb.run("~/v/bin/python test_settings.py", timeout=300)
        if result.exit_code == 0:
            png = base64.b64decode(sb.run("base64 -w0 screen.png").stdout)
            Path(f"screen-{n}.png").write_bytes(png)
        status = result.stdout.strip() or f"FAIL: {result.stderr.strip()[-300:]}"
        return f"run {n}: emulator ready in {ready:.0f}s, done in {time.time() - start:.0f}s — {status}"


with ThreadPoolExecutor(RUNS) as pool:
    for line in pool.map(run, range(1, RUNS + 1)):
        print(line)
