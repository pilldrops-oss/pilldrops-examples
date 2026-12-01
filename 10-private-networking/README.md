# 10 — Private networking

Let a sandbox reach a service that is not on the internet: a database, an
internal API, anything on your laptop or office network. A **connector** runs
next to the service and only connects out to your PillDrops server, so no
port is opened and nothing becomes public. Sandboxes reach the service only
while they hold a grant, and every connection is logged.

```bash
npm install -g @pilldrops/cli
pilldrops login --key sf_live_...         # from pilldrops.com/dashboard; self-hosted: add --api-url
bash demo.sh
```

The demo takes about 20 seconds and cleans up after itself:

1. Starts `inventory.py`, a small JSON API on `127.0.0.1:8099`.
2. Creates the connector `inventory-demo` and runs it here, announcing that
   API as the target `inv`.
3. Creates a sandbox in the network tag `inventory-demo` and shows it cannot
   reach the API yet.
4. Grants the tag the target. The sandbox then calls
   `http://inv.private:8099/items` and gets the JSON back.
5. Prints the connection log, revokes the grant and shows access stops.

Needs a server that offers private access; on one that does not,
`pilldrops connector list` says "this server does not offer private access".
Set `CONNECTOR=<name>` to use another connector name.

## Your own service

```bash
pilldrops connector create office
pilldrops connector run office db=10.0.0.5:5432    # keep it running near the service
pilldrops sandbox create --grant office/db           # reaches db.private:5432
```

- `pilldrops private grant office/db --tag <tag>` grants every sandbox in a
  network tag, now and later; `pilldrops sandbox grant` grants one sandbox.
- `--subnet 10.0.0.0/24` on `connector run`, granted as `office/subnet:10.0.0.0/24`,
  lets sandboxes dial addresses in that range directly.
- `--dns corp.internal`, granted as `office/dns:corp.internal`, answers those
  names from the connector's network.
- On a server, run the connector with a connector key instead of your login:
  `pilldrops connector key create office`, then `PILLDROPS_CONNECTOR_KEY=<key>`.
