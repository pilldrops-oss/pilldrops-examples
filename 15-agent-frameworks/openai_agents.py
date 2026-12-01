"""OpenAI Agents SDK: an agent whose run_python tool runs in a PillDrops sandbox.

The model here is Claude through the SDK's LiteLLM extension; any model the SDK supports works.
"""
import sys

from agents import Agent, Runner, function_tool, set_tracing_disabled
from agents.extensions.models.litellm_model import LitellmModel
from pilldrops import Sandbox

TASK = sys.argv[1] if len(sys.argv) > 1 else (
    "Compute the 40th Fibonacci number (F1 = F2 = 1) and how many of the first 40 are even. Use the tool."
)

set_tracing_disabled(True)  # tracing uploads to OpenAI and needs OPENAI_API_KEY

# One sandbox per conversation: files and installed packages carry over between tool calls.
sb = Sandbox.create(template="code-interpreter")


@function_tool
def run_python(code: str) -> str:
    """Run Python 3 code in a sandbox and return what it prints. Print every result you need."""
    r = sb.run_code(code, "python")
    return f"exit code {r.exit_code}\nstdout:\n{r.stdout}\nstderr:\n{r.stderr}"


agent = Agent(
    name="Analyst",
    instructions="Answer with numbers you computed with run_python.",
    tools=[run_python],
    model=LitellmModel(model="anthropic/claude-opus-5-5"),
)

try:
    print(Runner.run_sync(agent, TASK).final_output)
finally:
    sb.kill()
