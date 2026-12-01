// Background coding agent: Claude Code clones your repository in a sandbox, does the task,
// and opens a draft pull request. Nothing runs on your machine but this script.
//
//   node main.mjs https://github.com/you/app "Add a CONTRIBUTING.md that explains how to run the tests"
//   node main.mjs https://github.com/you/app "Fix the failing test" develop    # base branch
import { Sandbox } from '@pilldrops/sdk'

const [repo, task, ref] = process.argv.slice(2)
if (!repo || !task) {
  console.error('usage: node main.mjs <https://github.com/owner/repo> "<task>" [base-branch]')
  process.exit(2)
}

// The keys come from your PillDrops Vault: ANTHROPIC_API_KEY for Claude Code, GIT_TOKEN to
// clone, push the branch and open the pull request.
const sb = await Sandbox.create({
  template: 'claude',
  secretRefs: ['ANTHROPIC_API_KEY', 'GIT_TOKEN'],
  agentMode: 'autonomous',
})
try {
  console.log(`Sandbox ${sb.id} is cloning ${repo}…\n`)
  const turn = await sb.agent.run(
    `${task}\n\nWork in the repository you are in. If it has tests, run them and say whether they pass. ` +
      'Do not commit or push: your changes are committed and pushed for you.',
    { thread: 'new', repo, ref, onText: (text) => process.stdout.write(text) },
  )
  if (turn.state !== 'done') throw new Error(`the agent stopped: ${turn.state} ${turn.error ?? ''}`)

  const pr = await sb.agent.pullRequest(turn.chat, {
    title: task.length > 72 ? `${task.slice(0, 69)}...` : task,
    body: `Task: ${task}\n\n${turn.response ?? ''}`,
    draft: true,
  })
  console.log(`\n\nDraft pull request: ${pr.url}  (${pr.branch} → ${pr.base})`)
} finally {
  await sb.kill()
}
