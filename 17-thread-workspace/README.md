# 17 — Files that survive between chat turns

A chat agent whose workspace outlives each message. Every thread gets its own sandbox. After a
turn the sandbox is paused; the next message in the thread resumes it with its files, installed
packages and running processes exactly as they were. Claude also gets the thread's earlier turns,
so it builds on what it made before.

```bash
export PILLDROPS_API_KEY=sf_live_...
export ANTHROPIC_API_KEY=sk-ant-...
pip install "pilldrops>=1.5.3" anthropic
python main.py --thread demo "Make cities.csv with five European cities and their populations"
python main.py --thread demo "Add a column with the population in millions, then show me the file"
python main.py --thread demo --forget      # delete the thread and its sandbox
```

Expected output of the second command, measured on pilldrops.com on 2026-12-01 (the numbers
come from the model and vary):

```
I added a `population_millions` column to `cities.csv`, rounded to two decimal places. ...

city,country,population,population_millions
London,United Kingdom,8866180,8.87
...

[thread demo: sandbox sb-... paused]
```

Each command is a separate process: the thread's sandbox id and messages live in `threads.json`.
In a web app, keep the same two things in your database, keyed by conversation.

## How it works

- `Sandbox.connect(id)` finds the thread's sandbox and `resume()` wakes it, in well under a second.
- `pause()` after each turn keeps memory and disk; a paused sandbox bills storage only.
- A sandbox is deleted at its expiry even while paused, so each turn calls `set_timeout()` to push
  that out. The server caps it at your plan's session length: 4 hours on the free plan, 24 on paid
  plans. Plans with persistent workstations can pass `-1` for no expiry.
- When a thread's sandbox has expired, the next message starts a fresh sandbox and a fresh
  conversation, and says so.
