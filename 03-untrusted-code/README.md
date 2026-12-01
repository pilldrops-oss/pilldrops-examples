# 03 — Untrusted user code

Your product runs code your users (or your model) wrote. Each run gets its own
sandbox: a microVM with its own kernel on KVM nodes, an isolated container on
Docker nodes. Caps on vCPU, memory, and wall-clock are
enforced server-side, so a hostile payload can burn its own box and nothing
else.

```bash
export PILLDROPS_API_KEY=sf_live_...      # from pilldrops.com/dashboard
pip install pilldrops
python main.py
```

Expected output: `verdict: OK` and `sum of squares: 285`.

Full guide: [pilldrops.com/guides/untrusted-code](https://pilldrops.com/guides/untrusted-code)
