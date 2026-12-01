# 01 — Code interpreter

The classic loop behind ChatGPT-style data analysis: your model writes pandas,
PillDrops runs it in an isolated sandbox, you pull the chart back out. Nothing
the model writes ever touches your servers.

```bash
export PILLDROPS_API_KEY=sf_live_...      # from pilldrops.com/dashboard
pip install pilldrops
python main.py
```

Expected output: a stats table, `chart saved`, then the path of `results/chart.png`.

Resources: 2 vCPU · 1 GB, well under a minute. Full guide: [pilldrops.com/guides/code-interpreter](https://pilldrops.com/guides/code-interpreter)
