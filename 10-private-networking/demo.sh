#!/usr/bin/env bash
# A sandbox reaches a service that only listens on this machine, through a
# connector, and loses it again when the grant is revoked.
#
#   npm install -g @pilldrops/cli                      # once
#   pilldrops login --key sf_live_...                    # once; self-hosted: add --api-url <your server>
#   bash demo.sh
set -euo pipefail
cd "$(dirname "$0")"

NAME=${CONNECTOR:-inventory-demo}
LOGS=$(mktemp -d)

say() { printf '\n\033[1m── %s\033[0m\n' "$1"; }

# Run curl inside the sandbox until it answers, for up to 15 seconds.
fetch() {
  pilldrops exec "$ID" -- sh -c "for i in \$(seq 15); do curl -sf -m 3 $1 && exit 0; sleep 1; done; exit 1"
}

cleanup() {
  echo; echo "── cleanup"
  [ -n "${ID:-}" ] && pilldrops sandbox rm "$ID" --confirm >/dev/null 2>&1 && echo "destroyed $ID"
  kill "${CONNECTOR_PID:-}" "${APP_PID:-}" 2>/dev/null || true
  wait 2>/dev/null || true
  pilldrops connector rm "$NAME" >/dev/null 2>&1 && echo "removed connector $NAME"
  rm -rf "$LOGS"
}
trap cleanup EXIT

say "start a private service on 127.0.0.1:8099 (nothing outside this machine can reach it)"
python3 inventory.py > "$LOGS/app.log" 2>&1 &
APP_PID=$!
for _ in $(seq 20); do curl -sf http://127.0.0.1:8099/items && break; sleep 0.5; done; echo

say "create a connector and run it here; it only connects out, no port is opened"
pilldrops connector create "$NAME"
pilldrops connector run "$NAME" "inv=127.0.0.1:8099" > "$LOGS/connector.log" 2>&1 &
CONNECTOR_PID=$!
for _ in $(seq 30); do grep -q "is up" "$LOGS/connector.log" && break; sleep 1; done
grep "is up" "$LOGS/connector.log" || { cat "$LOGS/connector.log"; exit 1; }

say "create a sandbox in network tag $NAME"
ID=$(pilldrops --json sandbox create --networks "$NAME" \
     | python3 -c 'import json,sys; print(json.load(sys.stdin)["id"])')
echo "$ID"

say "before any grant, the sandbox cannot reach it"
if pilldrops exec "$ID" -- curl -sf -m 3 http://inv.private:8099/items; then
  echo "unexpected: reached without a grant"; exit 1
fi
echo "blocked"

say "grant the tag the inv target; every sandbox in the tag gets it"
GRANT=$(pilldrops private grant "$NAME/inv" --tag "$NAME" | awk '{print $1}')
echo "$GRANT"

say "the sandbox now reaches it as inv.private, on the same port"
fetch http://inv.private:8099/items; echo
fetch http://inv.private:8099/items/sku-1; echo

say "every connection is logged"
pilldrops connector logs "$NAME" | head -4

say "revoke the grant; access stops"
pilldrops private revoke "$GRANT"
sleep 3
if pilldrops exec "$ID" -- curl -sf -m 3 http://inv.private:8099/items; then
  echo "unexpected: still reachable after revoke"; exit 1
fi
echo "blocked again"
