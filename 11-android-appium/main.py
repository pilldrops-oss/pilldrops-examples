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
HERE = Path(__file__).parent
TEST = base64.b64encode((HERE / "test_settings.py").read_bytes()).decode()


def wait_until(sb: Sandbox, cmd: str, want: str, limit: int = 300) -> None:
    deadline = time.time() + limit
    while want not in sb.run(cmd, timeout=30).stdout:
        if time.time() > deadline:
            raise TimeoutError(f"{cmd!r} never printed {want!r}")
        time.sleep(5)


def run_long(sb: Sandbox, cmd: str, limit: int = 600) -> tuple[int, str]:
    """Run cmd in the background and poll for it: a single request through pilldrops.com
    is cut off after about 100 s, and pip installs or test suites can take longer."""
    sb.run(f"nohup sh -c '({cmd}) > job.log 2>&1; echo $? > job.done' > /dev/null 2>&1 &")
    deadline = time.time() + limit
    while not sb.run("cat job.done 2>/dev/null").stdout.strip():
        if time.time() > deadline:
            raise TimeoutError(f"{cmd!r} still running after {limit}s")
        time.sleep(3)
    code = int(sb.run("cat job.done").stdout)
    out = sb.run("cat job.log; rm -f job.log job.done").stdout
    return code, out


def run(n: int) -> str:
    start = time.time()
    with Sandbox.create(template="android-headless", timeout=900) as sb:
        # boot_completed can say 1 before Android's services are up; wait for the one Appium needs.
        wait_until(sb, "timeout 8 adb shell service check settings", "found")
        wait_until(sb, "python3 -c \"import urllib.request; print(urllib.request.urlopen('http://127.0.0.1:4723/status').status)\"", "200")
        ready = time.time() - start
        code, out = run_long(sb, "python3 -m venv ~/v && ~/v/bin/pip install -q Appium-Python-Client")
        if code:
            return f"run {n}: pip install failed: {out[-300:]}"
        sb.run(f"echo {TEST} | base64 -d > test_settings.py").check()
        code, out = run_long(sb, "~/v/bin/python test_settings.py")
        if code == 0:
            png = base64.b64decode(sb.run("base64 -w0 screen.png").stdout)
            (HERE / f"screen-{n}.png").write_bytes(png)
            status = out.strip().splitlines()[-1]
        else:
            status = f"FAIL: {out.strip()[-300:]}"
        return f"run {n}: emulator ready in {ready:.0f}s, done in {time.time() - start:.0f}s — {status}"


with ThreadPoolExecutor(RUNS) as pool:
    for line in pool.map(run, range(1, RUNS + 1)):
        print(line)
