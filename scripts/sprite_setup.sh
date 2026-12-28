#!/bin/sh
# Renewal Elf — Sprite deploy commands (reference only; NOT auto-run).
#
# Run these from the repo root AFTER 2026-12-26 17:00 KST (Hack-mas start) and
# after the human has signed up for Fly.io and logged in with flyctl v0.5.34+.
#
#   ORG=my-org ./scripts/sprite_setup.sh create   # 1) create the Sprite + copy the code
#   # 2) connect AgentMail in the Fly.io dashboard (Sprites -> Connectors -> Add connector)
#   #    and grant this Sprite access (label or name prefix "renewal-elf")
#   ORG=my-org OWNER_EMAIL=you@example.com INBOX=renewal-elf@agentmail.to \
#     ./scripts/sprite_setup.sh finish           # 3) profile, run, approve, automation, dashboard
#
# Nothing here holds a credential: the connector keeps the AgentMail key on the
# Fly.io side and the gateway injects it per request.

set -eu

ORG="${ORG:?set ORG=<fly.io org slug>}"
SPRITE="${SPRITE:-renewal-elf}"
HERE="$(cd "$(dirname "$0")/.." && pwd)"
REMOTE_CODE="/home/sprite/renewal-elf"
REMOTE_HOME="/home/sprite/.renewal-elf"

cmd_create() {
  fly sprites create -o "$ORG" "$SPRITE" --skip-console
  tar -cf /tmp/renewal-elf.tar -C "$HERE" renewal_elf samples pyproject.toml README.md LICENSE
  fly sprites file push -o "$ORG" -s "$SPRITE" /tmp/renewal-elf.tar /tmp/renewal-elf.tar
  fly sprites exec -o "$ORG" -s "$SPRITE" --timeout 2m -- sh -lc "
    mkdir -p $REMOTE_CODE &&
    sudo chown sprite:sprite $REMOTE_CODE &&
    tar -xf /tmp/renewal-elf.tar -C $REMOTE_CODE &&
    PYTHONPATH=$REMOTE_CODE python3 -m renewal_elf --home $REMOTE_HOME init --with-samples &&
    PYTHONPATH=$REMOTE_CODE python3 -m renewal_elf --home $REMOTE_HOME demo"
  echo
  echo "Next: Fly.io dashboard -> Sprites -> Connectors -> Add connector -> AgentMail"
  echo "      -> paste your AgentMail API key -> access policy: name prefix/label '$SPRITE' -> Save"
  fly sprites exec -o "$ORG" -s "$SPRITE" -- sprite-env connectors find agentmail || true
}

cmd_finish() {
  OWNER_EMAIL="${OWNER_EMAIL:?set OWNER_EMAIL=<your email>}"
  INBOX="${INBOX:?set INBOX=<agentmail inbox id/address>}"

  # 1) profile: your email + AgentMail inbox address
  fly sprites exec -o "$ORG" -s "$SPRITE" -- sh -lc "
    sed -i 's/owner@example.com/$OWNER_EMAIL/; s/renewal-elf@agentmail.to/$INBOX/' $REMOTE_HOME/profile.toml &&
    cat $REMOTE_HOME/profile.toml"

  # 2) first run: decisions + drafts only (external_effect = 0)
  fly sprites exec -o "$ORG" -s "$SPRITE" --timeout 2m -- sh -lc \
    "PYTHONPATH=$REMOTE_CODE python3 -m renewal_elf --home $REMOTE_HOME run"

  echo
  echo "Read the drafted email, then check-point and approve:"
  echo "  fly sprites exec -o $ORG -s $SPRITE -- cat $REMOTE_HOME/outbox/req-9829692d.email.txt"
  echo "  fly sprites checkpoint create -o $ORG -s $SPRITE --comment 'before first live approve'"
  echo "  fly sprites exec -o $ORG -s $SPRITE --timeout 2m -- sh -lc 'PYTHONPATH=$REMOTE_CODE python3 -m renewal_elf --home $REMOTE_HOME approve req-9829692d --gateway live'"

  # 3) daily 09:00 KST wake -> run -> sleep again
  fly sprites automations create -o "$ORG" "$SPRITE" morning-run \
    --cron '0 9 * * *' --timezone Asia/Seoul --exec --after sleep_if_woken --timeout 5m \
    -- /bin/sh -c "PYTHONPATH=$REMOTE_CODE python3 -m renewal_elf --home $REMOTE_HOME run >> $REMOTE_HOME/cron.log 2>&1"

  # 4) Ugly Sweater dashboard on the Sprite's own http service URL.
  #    RENEWAL_ELF_PUBLIC=1 = public-safe mode: the page renders, /healthz answers,
  #    but /state.json returns 404 and the footer says "SAMPLE DATA ONLY".
  fly sprites services register -o "$ORG" -s "$SPRITE" http --port 8080 -- \
    /bin/sh -c "export RENEWAL_ELF_PUBLIC=1; PYTHONPATH=$REMOTE_CODE exec python3 -m renewal_elf --home $REMOTE_HOME serve"

  fly sprites info -o "$ORG" "$SPRITE"
  echo
  echo "Test the automation now:  fly sprites automations run -o $ORG $SPRITE morning-run"
  echo "Make the dashboard public ONLY on a sample-data Sprite:"
  echo "  fly sprites config update -o $ORG $SPRITE --url-auth public"
  echo "Then confirm:  /  -> 200 · /healthz -> 200 · /state.json -> 404 (public-safe mode)"
}

case "${1:-}" in
  create) cmd_create ;;
  finish) cmd_finish ;;
  *) echo "usage: ORG=<org> $0 create|finish" >&2; exit 2 ;;
esac
