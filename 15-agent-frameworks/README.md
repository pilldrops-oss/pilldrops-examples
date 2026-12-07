# 15 — PillDrops as the code tool in agent frameworks

Most agents built on a framework need somewhere safe to run the code the model writes. Each file
here gives the framework's agent a `run_python` tool whose code runs in a PillDrops sandbox. The
model calls the tool, the code runs on an isolated machine, and what it prints goes back to the
model. One sandbox serves the whole conversation, so files and installed packages carry over
between calls, and it is deleted at the end.

| File | Framework | Tool API |
|------|-----------|----------|
| `ai_sdk.mjs` | [Vercel AI SDK](https://ai-sdk.dev) | `tool()` with a zod schema, `generateText` |
| `openai_agents.py` | [OpenAI Agents SDK](https://github.com/openai/openai-agents-python) | `@function_tool` |
| `smolagents_tool.py` | [smolagents](https://github.com/huggingface/smolagents) | a `Tool` subclass, `ToolCallingAgent` |

All three use Claude. Swap the model line for any model the framework supports.

```bash
export PILLDROPS_API_KEY=sf_live_...
export ANTHROPIC_API_KEY=sk-ant-...

# Vercel AI SDK (the versions this was tested with)
npm install ai@6.0.340 @ai-sdk/anthropic@3.0.146 zod@4.6.7 @pilldrops/sdk@1.5.2
node ai_sdk.mjs

# OpenAI Agents SDK
pip install "pilldrops>=1.5.3" "openai-agents[litellm]==0.26.1"
python openai_agents.py

# smolagents
pip install "pilldrops>=1.5.3" "smolagents[litellm]==1.26.0"
python smolagents_tool.py
```

Expected output, measured on pilldrops.com on 2026-12-01 (5 to 10 s each; the wording changes):

```
- The 40th Fibonacci number is 102,334,155.
- 13 of the first 40 Fibonacci numbers are even.
```

Pass your own task as the first argument, for example
`python openai_agents.py "Plot y = sin(x) and tell me where it crosses zero between 0 and 10"`.

## Notes

- The tool returns the exit code and stderr as well as stdout, so the model can see and fix its
  own errors.
- `code-interpreter` comes with pandas, numpy and matplotlib. The model can `pip install`
  anything else; it stays installed for the rest of the conversation.
- smolagents asks for a forced tool call, which this Claude model refuses; `drop_params=True`
  lets LiteLLM fall back to `auto`.
- The OpenAI Agents SDK uploads traces to OpenAI by default; `set_tracing_disabled(True)` turns
  that off when you have no `OPENAI_API_KEY`.
- To run the whole agent in a sandbox instead of one tool, use a ready-made package from
  [pilldrops-integrations](https://github.com/pilldrops-oss/pilldrops-integrations):
  `smolagents-pilldrops` (a `CodeAgent` executor), `openai-agents-pilldrops` (a `SandboxAgent`
  client) or `langchain-pilldrops` (a Deep Agents backend).

Full guide: [pilldrops.com/guides/code-interpreter](https://pilldrops.com/guides/code-interpreter)
