"""The Ugly Sweater dashboard: one self-contained HTML page (no external assets).

Served by ``python -m renewal_elf serve`` on the Sprite's ``http`` service.
Every value that came from a quote file is HTML-escaped.
"""

from __future__ import annotations

import html
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .models import VERDICTS, VERDICT_ICON
from .policy import load_profile
from .state import StateStore

_CSS = """
*{box-sizing:border-box}
body{margin:0;font-family:'Trebuchet MS',Verdana,sans-serif;color:#fef3c7;
 background:
  repeating-linear-gradient(45deg,#7f1d1d 0 18px,#991b1b 18px 36px),
  #7f1d1d;}
.knit{background:
 repeating-linear-gradient(90deg,#166534 0 14px,#14532d 14px 28px);
 border-bottom:6px solid #fbbf24;border-top:6px solid #fbbf24;padding:6px 0;text-align:center;font-size:24px;letter-spacing:8px}
header.main{padding:26px 18px 10px;text-align:center}
h1{margin:0;font-size:44px;letter-spacing:1px;color:#fde68a;text-shadow:3px 3px 0 #450a0a, 0 0 18px #ef4444}
h1 span{display:block;font-size:28px;color:#86efac;text-shadow:2px 2px 0 #052e16}
.tag{margin:8px auto 0;max-width:640px;font-size:16px;color:#fee2e2}
.lights{font-size:26px;animation:blink 1.1s steps(2,start) infinite}
@keyframes blink{50%{opacity:.35}}
.wrap{max-width:960px;margin:0 auto;padding:16px 14px 40px}
.card{background:#fff7ed;color:#1c1917;border-radius:16px;border:5px dashed #b45309;padding:16px 18px;margin:14px 0;box-shadow:0 6px 0 #7c2d12}
.card h2{margin:0 0 8px;font-size:20px;color:#7f1d1d}
.stats{display:flex;flex-wrap:wrap;gap:10px;margin:8px 0 2px}
.stat{flex:1 1 120px;text-align:center;border-radius:14px;padding:12px 6px;color:#fef3c7;border:4px solid #fbbf24}
.stat b{display:block;font-size:30px}
.stat.ACT{background:#166534}.stat.ASK{background:#1d4ed8}.stat.BLOCK{background:#7c2d12}.stat.SILENT{background:#44403c}.stat.RUNS{background:#a21caf}
table{width:100%;border-collapse:collapse;font-size:14px}
th,td{padding:6px 8px;border-bottom:2px dotted #d6d3d1;text-align:left;vertical-align:top}
.badge{display:inline-block;border-radius:999px;padding:2px 10px;font-weight:bold;font-size:12px;color:#fff}
.badge.ACT{background:#166534}.badge.ASK{background:#1d4ed8}.badge.BLOCK{background:#7c2d12}.badge.SILENT{background:#44403c}
.rule{font-family:monospace;background:#fde68a;padding:1px 6px;border-radius:6px}
code{font-family:monospace;font-size:12px}
footer{text-align:center;font-size:12px;color:#fecaca;padding:0 14px 28px}
.snow{font-size:20px;text-align:center;letter-spacing:12px;opacity:.9}
"""


def _esc(value: object) -> str:
    return html.escape("" if value is None else str(value), quote=True)


# Public-safe mode: set RENEWAL_ELF_PUBLIC=1 when the dashboard is exposed on a
# public URL. The HTML dashboard stays on, but raw state endpoints (/state.json)
# answer 404 and the page says it is a sample-data demo.
# Safe by default: with the variable unset, a server bound to anything other
# than loopback (e.g. 0.0.0.0 inside a Sprite) is treated as public. Set
# RENEWAL_ELF_PUBLIC=0 to opt out explicitly for a trusted LAN.
PUBLIC_ENV = "RENEWAL_ELF_PUBLIC"
_TRUTHY = {"1", "true", "yes", "on"}
_FALSY = {"0", "false", "no", "off"}
_LOOPBACK = {"127.0.0.1", "localhost", "::1"}


def is_public_mode(bind_host: str | None = None) -> bool:
    raw = os.environ.get(PUBLIC_ENV, "").strip().lower()
    if raw in _TRUTHY:
        return True
    if raw in _FALSY:
        return False
    if bind_host is not None:
        return bind_host.strip().lower() not in _LOOPBACK
    return False


def render_dashboard(home: str | Path, *, public: bool = False) -> str:
    store = StateStore(home)
    state = store.load()
    try:
        profile = load_profile(store.profile_path)
    except Exception:  # noqa: BLE001 - dashboard must never crash on a bad profile
        profile = None

    decisions = state.get("decisions", [])
    run_no = int(state.get("run_seq", 0))
    counts = {v: 0 for v in VERDICTS}
    for d in decisions:
        counts[d["verdict"]] = counts.get(d["verdict"], 0) + 1

    requests = state.get("requests", {})
    pending = [r for r in requests.values() if r.get("state") in ("drafted", "waiting", "blocked")]
    pending.sort(key=lambda r: r["request_id"])

    recent = list(reversed(decisions[-30:]))

    owner = _esc(profile.user_name if profile else "?")
    connector = _esc(profile.connector_provider if profile else "?")

    stat_html = [
        f'<div class="stat RUNS">RUNS<b>{run_no}</b></div>',
    ]
    for v in ("ACT", "ASK", "BLOCK", "SILENT"):
        stat_html.append(f'<div class="stat {v}">{v}<b>{counts[v]}</b></div>')

    pend_html = []
    if not pending:
        pend_html.append("<p>🔕 대기 중인 초안이 없습니다. 숫자가 바뀌면 종이 울립니다.</p>")
    for r in pending:
        badge = f'<span class="badge {_esc(r["verdict"])}">{VERDICT_ICON.get(r["verdict"], "")} {_esc(r["verdict"])}</span>'
        pend_html.append(
            f'<div class="card"><h2>{badge} {_esc(r.get("vendor") or "—")} '
            f'<code>{_esc(r["request_id"])}</code></h2>'
            f'<p><b>rule <span class="rule">{_esc(r["rule_id"])}</span></b> — {_esc(r["reason"])}</p>'
            f'<p>상태: <code>{_esc(r["state"])}</code>'
            + (f' · 초안: <code>{_esc((r.get("draft") or {}).get("email", ""))}</code>' if r.get("draft") else "")
            + "</p></div>"
        )

    rows = []
    for d in recent:
        comp = d.get("comparison") or {}
        delta = f"{comp.get('unit_delta_pct', 0):+.2f}%" if comp else "—"
        rows.append(
            "<tr>"
            f'<td>{_esc(d.get("run"))}</td>'
            f'<td><span class="badge {_esc(d["verdict"])}">{_esc(d["verdict"])}</span></td>'
            f'<td><span class="rule">{_esc(d["rule_id"])}</span></td>'
            f'<td>{_esc(d.get("vendor") or "—")}</td>'
            f'<td>{_esc(delta)}</td>'
            f'<td>{_esc(d["reason"])}</td>'
            "</tr>"
        )
    if not rows:
        rows.append('<tr><td colspan="6">아직 판단 기록이 없습니다 — <code>python -m renewal_elf run</code></td></tr>')

    public_note = (
        "<br><b>SAMPLE DATA ONLY — public demo. Raw state (/state.json) is disabled in public mode.</b>"
        if public
        else ""
    )

    return f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>🎄 Renewal Elf — 갱신 요정</title>
<style>{_CSS}</style>
</head>
<body>
<div class="knit">🎄 ⛄ 🔔 🦌 ⭐ 🎁 ⛄ 🎄</div>
<header class="main">
  <div class="lights">✨ 🔴 🟢 ✨ 🔴 🟢 ✨</div>
  <h1>Renewal Elf<span>갱신 요정 · Ugly Sweater Edition</span></h1>
  <p class="tag">An elf on your shelf (Sprite). It only rings the bell when the numbers actually change.
  {owner}님의 갱신 견적을 지켜봅니다 — 조용해야 할 때는 조용히.</p>
</header>
<div class="wrap">
  <div class="stats">{''.join(stat_html)}</div>
  <div class="card">
    <h2>🔔 종을 울린 초안 (승인 대기)</h2>
    {''.join(pend_html)}
  </div>
  <div class="card">
    <h2>📜 최근 판단 (최신 run {run_no})</h2>
    <table>
      <thead><tr><th>run</th><th>판단</th><th>rule</th><th>공급사</th><th>단가 Δ</th><th>이유</th></tr></thead>
      <tbody>{''.join(rows)}</tbody>
    </table>
  </div>
</div>
<footer>
  Sprite durable disk · Sprites connector: <code>{connector}</code> (key never enters the Sprite) ·
  발송은 <code>approve</code> 뒤에만 · rule-based · deterministic{public_note}
</footer>
</body>
</html>
"""


def make_handler(home: str | Path, public: bool | None = None, bind_host: str | None = None):
    home_path = Path(home)
    public_mode = is_public_mode(bind_host) if public is None else bool(public)

    class Handler(BaseHTTPRequestHandler):
        def _not_found(self) -> None:
            self.send_response(404)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", "10")
            self.end_headers()
            self.wfile.write(b"not found\n")

        def do_GET(self):  # noqa: N802 - http.server API
            path = self.path.split("?", 1)[0]
            if path in ("/", "/index.html"):
                body = render_dashboard(home_path, public=public_mode).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(body)
            elif path == "/healthz":
                body = json.dumps({"ok": True}).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            elif path == "/state.json":
                if public_mode:
                    self._not_found()
                    return
                store = StateStore(home_path)
                body = json.dumps(store.load(), ensure_ascii=False, sort_keys=True).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            else:
                self._not_found()

        def log_message(self, fmt, *args):  # keep stdout quiet on the Sprite
            return

    return Handler


def make_server(home: str | Path, host: str = "127.0.0.1", port: int = 8080) -> ThreadingHTTPServer:
    return ThreadingHTTPServer((host, port), make_handler(home, bind_host=host))


def serve(home: str | Path, host: str = "127.0.0.1", port: int = 8080) -> None:
    server = make_server(home, host, port)
    print(f"Renewal Elf dashboard: http://{host}:{server.server_address[1]}/ (home={home})", flush=True)
    try:
        server.serve_forever()
    finally:
        server.server_close()
