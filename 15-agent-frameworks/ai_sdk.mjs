// Vercel AI SDK: Claude gets a run_python tool whose code runs in a PillDrops sandbox.
import { generateText, stepCountIs, tool } from 'ai'
import { anthropic } from '@ai-sdk/anthropic'
import { z } from 'zod'
import { Sandbox } from '@pilldrops/sdk'

const task = process.argv[2] ||
  'Compute the 40th Fibonacci number (F1 = F2 = 1) and how many of the first 40 are even. Use the tool.'

// One sandbox per conversation: files and installed packages carry over between tool calls.
const sb = await Sandbox.create({ template: 'code-interpreter' })
try {
  const { text } = await generateText({
    model: anthropic('claude-opus-5-5'),
    prompt: task,
    stopWhen: stepCountIs(8),
    tools: {
      run_python: tool({
        description: 'Run Python 3 code in a sandbox and return what it prints. Print every result you need.',
        inputSchema: z.object({ code: z.string() }),
        execute: async ({ code }) => {
          const r = await sb.runCode(code, 'python')
          return { stdout: r.stdout, stderr: r.stderr, exitCode: r.exitCode }
        },
      }),
    },
  })
  console.log(text)
} finally {
  await sb.kill()
}
