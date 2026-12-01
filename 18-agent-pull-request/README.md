# 18 — Background agent opens a pull request

Hand a task to Claude Code and get a pull request back. The script starts a `claude` sandbox,
which clones your repository onto a new `claude/...` branch, does the work (running the tests if
there are any), then commits, pushes and opens a draft pull request. Your machine only runs this
script; nothing is cloned or executed locally.

```bash
export PILLDROPS_API_KEY=sf_live_...
npm install @pilldrops/sdk@1.5.2
node main.mjs https://github.com/you/app "Add a CONTRIBUTING.md that explains how to run the tests"
```

Before the first run, add two secrets in the dashboard's Vault: `ANTHROPIC_API_KEY`, and
`GIT_TOKEN`, a GitHub token that can push to the repository (fine-grained: Contents and Pull
requests, read and write). The script passes them by name; their values never leave PillDrops.

Expected output, measured on pilldrops.com on 2026-12-01 against this repository, with the task
"Add a short 'Contributing' section to the root README.md ..." ($0.12 of Claude
usage):

```
Sandbox sb-... is cloning https://github.com/pilldrops-oss/pilldrops-examples…

I added the Contributing section. ...
It's 11 lines (under the 12-line limit) and matches the repo's actual conventions ...

Draft pull request: https://github.com/pilldrops-oss/pilldrops-examples/pull/13  (claude/add-a-short-contributing-section-to-the-f30d7c → main)
```

A third argument picks the base branch: `node main.mjs <repo> "<task>" develop`.

## Notes

- The pull request is a draft, so it is reviewed before anything merges. Pass `draft: false` to
  `pullRequest` to change that.
- `agentMode: 'autonomous'` lets Claude Code edit files and run commands without asking. Use
  `'guided'` to approve each tool call (`sb.agent.approvals()` and `sb.agent.decide()`).
- To keep working on the same branch before opening the pull request, send another message with
  `thread: turn.chat`.
- In CI or a queue, run it as a job per task; the sandbox is deleted when the script ends.
