"""browser-use with a cloud browser: the agent runs here, Chromium runs in a PillDrops sandbox.

browser-use connects to the sandbox's Chromium over CDP, so nothing is installed or opened on
your machine and every run starts from a clean browser.

    export PILLDROPS_API_KEY=sf_live_...
    export ANTHROPIC_API_KEY=sk-ant-...
    pip install "pilldrops>=1.5.3" browser-use==1.0.9
    python main.py "Go to https://news.ycombinator.com and return the titles of the top 3 stories."
"""
import asyncio
import sys

from browser_use import Agent, Browser, ChatAnthropic
from pilldrops import Sandbox

TASK = sys.argv[1] if len(sys.argv) > 1 else "Go to https://news.ycombinator.com and return the titles of the top 3 stories."


async def main() -> None:
    with Sandbox.create(template="browser", timeout=900) as sb:
        agent = Agent(task=TASK, llm=ChatAnthropic(model="claude-opus-5-5"), browser=Browser(cdp_url=sb.cdp_url))
        history = await agent.run(max_steps=25)
        print(history.final_result())


asyncio.run(main())
