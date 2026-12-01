"""smolagents: a ToolCallingAgent whose run_python tool runs in a PillDrops sandbox."""
import sys

from smolagents import LiteLLMModel, Tool, ToolCallingAgent
from pilldrops import Sandbox

TASK = sys.argv[1] if len(sys.argv) > 1 else (
    "Compute the 40th Fibonacci number (F1 = F2 = 1) and how many of the first 40 are even. Use the tool."
)


class RunPython(Tool):
    name = "run_python"
    description = "Run Python 3 code in a sandbox and return what it prints. Print every result you need."
    inputs = {"code": {"type": "string", "description": "Python 3 source code"}}
    output_type = "string"

    def __init__(self, sandbox):
        super().__init__()
        self.sandbox = sandbox

    def forward(self, code: str) -> str:
        r = self.sandbox.run_code(code, "python")
        return f"exit code {r.exit_code}\nstdout:\n{r.stdout}\nstderr:\n{r.stderr}"


# One sandbox per conversation: files and installed packages carry over between tool calls.
sb = Sandbox.create(template="code-interpreter")
try:
    # smolagents asks for a forced tool call; drop_params lets LiteLLM use "auto" where a model refuses that.
    model = LiteLLMModel(model_id="anthropic/claude-opus-5-5", drop_params=True)
    agent = ToolCallingAgent(tools=[RunPython(sb)], model=model)
    print(agent.run(TASK))
finally:
    sb.kill()
