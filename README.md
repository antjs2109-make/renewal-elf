# Renewal Elf · 갱신 요정

> **An elf on your shelf (Sprite).** It watches next year's supplier renewal quotes, stays silent
> when nothing material changed, and only rings the bell — through a **Sprites connector** — when
> the numbers are actually different.

**Demo:** live dashboard — **https://renewal-elf-caxbc.sprites.app** (public-safe mode: `RENEWAL_ELF_PUBLIC=1`,
`/state.json` → 404, `/` 200 · `/healthz` 200)

**Hack-mas 2026 (Fly.io) entry — window: 2026-12-26 17:00 KST – 2027-01-01 23:59 PST.**
**In-window build & verification (inside the Hack-mas window):** public-safe dashboard mode
(`RENEWAL_ELF_PUBLIC=1` → `/state.json` returns 404, "sample data only" footer notice) plus its unit
tests, then the full re-run — **75 pytest passed**, `demo` **6/6 PASS**. The Sprite went live on
**2027-01-01** at `https://renewal-elf-caxbc.sprites.app` (`/` 200 · `/healthz` 200 · `/state.json` 404).
**Build disclosure:** the core scaffold was written locally on 2026-12-25, before the window opened;
the first public commit is **2026-12-28**, the live Sprite deployment is **2027-01-01**, and the live
Sprites connector call has not been executed yet (the connector path is covered only by the local
simulated-gateway tests).

A personal agent that **runs on a Fly.io Sprite** and **uses one real Sprites connector** through the
Sprites gateway (`sprite.internal/v1/gateway/...`, no Authorization header on the Sprite):
**AgentMail** (default — sends the approved approval email) or **GitHub** (creates an approval issue).
Standard library only — Python 3.11+ (no dependencies).

| Evidence | Result |
| --- | --- |
| `python3 -m pytest` | **75 passed** (2.9 s, offline, no API keys) |
| `python3 -m renewal_elf demo` | **6/6 PASS** — ACT · SILENT(A2) · SILENT(D1) · ASK · BLOCK · SILENT(D2) |
| External effects during `run` | **0** — drafts only; sending happens only after `approve` |
| Connector calls during demo | **1** (simulated local gateway call, no credential anywhere) |
| Official rules check | [`docs/RULES_VERIFIED.md`](docs/RULES_VERIFIED.md) (verified 2026-12-25 KST) |
| Submission pack | [`docs/SUBMISSION_FINAL.md`](docs/SUBMISSION_FINAL.md) |

---

## Run in 3 commands (no install, no keys, no network)

```bash
cd renewal-elf                      # repository root
python3 -m renewal_elf demo         # deterministic 6-case show → 6/6 PASS
python3 -m pytest                   # 75 tests
```

What `demo` does: seeds a fresh home from `samples/` (3 baseline quotes + 5 inbox quotes),
runs `run` (5 decisions), `approve`s the one ACT draft through the **local simulated gateway**,
drops a reformatted resend, runs again (SILENT/D2), and writes the Ugly Sweater dashboard to
`reports/dashboard.html`.

Manual walkthrough of the same flow:

```bash
python3 -m renewal_elf --home /tmp/elf init --with-samples
python3 -m renewal_elf --home /tmp/elf run            # ACT 1 · ASK 1 · BLOCK 1 · SILENT 2
python3 -m renewal_elf --home /tmp/elf status
python3 -m renewal_elf --home /tmp/elf approve req-9829692d --gateway local
```

---

## What it does

| | |
| --- | --- |
| **User** | a general-affairs / procurement practitioner with ~8 renewals a month (printer rental, maintenance, furniture leasing) |
| **Pain** | the renewal quote arrives as one email with a new number; last year's number lives elsewhere; a 20% rise reads as "a bit higher", and an auto-renew clause or a 30% penalty passes unnoticed |
| **Output** | a **number-first comparison sheet + approval-email draft** (and a one-line question when a human must decide). Nothing is sent until the owner approves |
| **Principle** | **"If nothing material changed, say nothing."** Resends, closed deals and ±2% noise stay silent (audit line only) |
| **Determinism** | no wall-clock timestamps, no randomness, no network in the decision path — same input, byte-identical state/audit |

### Six rules, first match wins (`renewal_elf/engine.py`)

| # | Rule | Condition | Verdict |
| --- | --- | --- | --- |
| 1 | `D1` | same sha256 already seen (resend) | **SILENT** |
| 2 | `D2` | same `(vendor, quote_date, total)` already closed (approved / rejected) | **SILENT** |
| 3 | `B1` | required field missing, or no baseline quote for the vendor — never guess | **BLOCK** |
| 4 | `P2` | annual amount > `approval_limit_krw` | **ASK** |
| 5 | `A1` | unit price move ≥ `price_tolerance_pct` (exact integer compare) **or** contract period changed **or** new clause appeared | **ACT** |
| 6 | `A2` | none of the above | **SILENT** |

Verdicts: `SILENT` (audit only) · `ACT` (draft email + comparison, waiting for approval) ·
`ASK` (one question, draft held) · `BLOCK` (missing facts — manual input requested).

The one hard invariant: **`run` never touches a connector**. An external effect happens only in
`approve`, and it sends the exact draft file a human reviewed.

---

## Why it fits Hack-mas (Sprite + connector)

| Requirement | How Renewal Elf does it |
| --- | --- |
| Runs on a **Sprite** | plain Python on the Sprite's Linux disk; the durable disk **is** its memory (`~/.renewal-elf/state.json`) — it survives sleep/restart; an **automation** wakes it at 09:00 KST daily and puts it back to sleep |
| Uses ≥1 **Sprites connector** | **AgentMail** (`POST {gateway_base_url}/v0/inboxes/{inbox_id}/messages/send`) to deliver the approved draft; GitHub issues also supported (`provider = "github"`) |
| Key never enters the Sprite | calls go to `http://sprite.internal/v1/gateway/agentmail/<connection_id>/...` with **no Authorization header** — the gateway injects the stored credential |
| Sprites-native extras | `http` **service URL** serves the Ugly Sweater dashboard in **public-safe mode** (`RENEWAL_ELF_PUBLIC=1`: `/state.json` → 404, footer says "sample data only"); **checkpoint** before the first live approve; optional egress policy |

### Public-safe dashboard mode (`RENEWAL_ELF_PUBLIC=1`)

When the dashboard is served on a **public** Sprite URL, start it with `RENEWAL_ELF_PUBLIC=1`
(`scripts/sprite_setup.sh finish` already does this). Then:

- `/` → 200, the Ugly Sweater dashboard renders, footer shows **"SAMPLE DATA ONLY — public demo"**
- `/healthz` → 200 `{"ok": true}`
- `/state.json` → **404** (raw state is never exposed on the public URL)

Safe by default: with the variable unset, a server bound to anything other than loopback
(for example `0.0.0.0`, which is what `serve` uses on a Sprite) is treated as public too.
`/state.json` is served only for a loopback bind (`127.0.0.1` — local dev / tests) or when you
explicitly set `RENEWAL_ELF_PUBLIC=0` on a trusted network.

### How a connector call looks (`renewal_elf/gateway.py`)

```
Sprites 2:  http://sprite.internal/v1/gateway/<provider>/<connection_id>/<path>
Sprites 1:  https://api.sprites.dev/v1/gateway/<provider>/<connection_id>/<path>
```

- Discovery inside the Sprite: `GET http://sprite.internal/v1/gateway/list` (or `sprite-env connectors find agentmail`)
  → the connection's `gateway_base_url`.
- **Gateway calls only work from inside a running Sprite** (a laptop/CI request gets `401`).
- Local mode (`--gateway local`, or `auto` with no gateway answering) records the call it *would* make to
  `outbox/gateway_calls.jsonl` with `"simulated": true` and returns deterministic ids — so tests and the
  demo run with zero network.

---

## Repository layout

```
renewal-elf/
├── renewal_elf/
│   ├── models.py       Quote / Comparison / Verdict
│   ├── parser.py       Korean quote text → Quote (missing fields raise, never guessed)
│   ├── policy.py       profile.toml → Profile (tolerance, approval limit, connector choice)
│   ├── engine.py       the six rules
│   ├── state.py        durable memory: state.json (atomic), archive, sha256
│   ├── drafts.py       approval email + comparison sheet (the reviewed artifact)
│   ├── gateway.py      Sprites connector gateway client (Live) + simulated (Local)
│   ├── connectors.py   AgentMail send/list, GitHub issue
│   ├── audit.py        append-only audit.jsonl (no timestamps)
│   ├── agent.py        run_once / approve / reject / status
│   ├── dashboard.py    Ugly Sweater dashboard (stdlib http.server, XSS-escaped)
│   ├── demo.py         deterministic 6-case demo
│   └── cli.py          python -m renewal_elf ...
├── samples/            synthetic profile, baseline/ (3), inbox/ (5), inbox_later/ (1)
├── tests/              75 pytest tests
├── docs/
│   ├── RULES_VERIFIED.md      official rules · FAQ · pricing · Sprites facts (with sources)
│   └── SUBMISSION_FINAL.md    X post, 90s demo script, local run + Sprite deploy, checklist
├── scripts/sprite_setup.sh    copy-paste deploy commands (reference; not auto-run)
├── pyproject.toml · requirements-dev.txt · LICENSE (MIT)
```

### Agent home on the Sprite (`~/.renewal-elf/`)

```
profile.toml        # user knobs — change one line and the same quote gets a different verdict
inbox/              # new renewal quotes (*.txt / *.md) land here
baseline/           # last signed quote per vendor (the number to compare against)
archive/            # processed inbox files, original bytes kept
outbox/             # req-xxxxxxxx.email.txt · .comparison.md · .question.txt · gateway_calls.jsonl
reports/            # last_run.md · last_run.json · dashboard.html
state.json          # seen hashes · closed keys · requests · decision log (run_seq)
audit.jsonl         # one line per decision / approve / reject
```

---

## Policy knobs (`profile.toml`)

| Key | Default | Effect |
| --- | --- | --- |
| `policy.approval_limit_krw` | 20,000,000 | annual amount above this → **ASK** (P2) |
| `policy.price_tolerance_pct` | 2.0 | unit-price move ≥ this → **ACT** (A1). 0.5 turns the +0.75% quote into ACT |
| `connector.provider` | `agentmail` | `agentmail` or `github` |
| `connector.agent_inbox` | placeholder | AgentMail inbox id (address) the connector is bound to |
| `user.recipient_email` | placeholder | where the approval email goes |

Sample data uses only synthetic vendors and placeholder addresses.

---

## Deploy on a Sprite (summary — full steps and exact commands in `docs/SUBMISSION_FINAL.md` §6)

```bash
# after: Fly.io sign-up (user action) + fly auth login  (flyctl v0.5.34+)
fly sprites create -o <org> renewal-elf --skip-console
# copy the folder in, init the home, run once
# connect AgentMail in the Fly.io dashboard, grant this Sprite access
sprite-env connectors find agentmail                 # inside the Sprite → match: connected
PYTHONPATH=/home/sprite/renewal-elf python3 -m renewal_elf run
PYTHONPATH=/home/sprite/renewal-elf python3 -m renewal_elf approve <req-id> --gateway live
# daily 09:00 KST wake → run → sleep again
fly sprites automations create -o <org> renewal-elf morning-run \
  --cron '0 9 * * *' --timezone Asia/Seoul --exec --after sleep_if_woken --timeout 5m \
  -- /bin/sh -c 'PYTHONPATH=/home/sprite/renewal-elf python3 -m renewal_elf run'
# Ugly Sweater dashboard on the Sprite's own URL
fly sprites services register -o <org> -s renewal-elf http --port 8080 -- \
  /bin/sh -c 'export RENEWAL_ELF_PUBLIC=1; PYTHONPATH=/home/sprite/renewal-elf exec python3 -m renewal_elf serve'
```

---

## Limitations & roadmap

- Quote parsing covers the structured plain-text quotes we see from Korean rental/maintenance
  vendors (공급사 / 견적일 / 품목 / 월 단가 / 계약기간 / 특약사항); anything else is **BLOCK**, never guessed.
- No email *ingest* yet: quotes are dropped into `inbox/` (a later step could list AgentMail inbox
  messages via the same connector).
- The live connector path is coded and unit-tested against a fake opener, but **the live connector
  call has not been executed yet**: it needs the AgentMail connector bound to the Sprite, and gateway
  calls only work from inside the running Sprite (a laptop/CI request gets `401`).
- Rule update (2026-12-28): "you can submit multiple projects" — each project needs its own submission form. This repo is one Hack-mas submission.

## Lineage & license

MIT (`LICENSE`). The "silent unless it matters" renewal idea is a Sprites-native rewrite of the concept
from our earlier MIT `RenewalKeeper` (the 2026 LangChain hackathon entry) — new parser, six-rule engine,
connector gateway client, dashboard and demo.

**Build disclosure (Hack-mas rule: "your project must be built during Hack-mas"):** the core scaffold
was written locally on 2026-12-25, before the window opened (Dec 26 17:00 KST); the in-window work —
public-safe dashboard mode, the extra security tests, the full re-verification (75 passed, 6/6 demo),
the live Sprite deployment (2027-01-01) and this README — was done inside the window, starting with the
first public commit on 2026-12-28 (window closes Jan 2 16:59 KST).
