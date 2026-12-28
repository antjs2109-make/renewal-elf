"""Command-line entry point: ``python -m renewal_elf ...``."""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from . import __version__
from .agent import (
    AgentError,
    approve,
    format_status,
    reject,
    run_once,
    status,
)
from .demo import format_demo, run_demo, seed
from .gateway import make_gateway
from .models import VERDICT_ICON
from .dashboard import serve
from .state import StateError


def default_home() -> Path:
    return Path(os.environ.get("RENEWAL_ELF_HOME", "~/.renewal-elf")).expanduser()


def _print_run(result) -> None:
    print(f"갱신 요정 run {result.run} — 처리 {len(result.decisions)}건")
    for d in result.decisions:
        icon = VERDICT_ICON.get(d["verdict"], "")
        print(
            f"  {icon} {d['verdict']:<6} rule {d['rule_id']:<2}  "
            f"{d.get('vendor') or '—':<12} {d['source']}  — {d['reason']}"
        )
        if d["verdict"] in ("ACT", "ASK") and d.get("draft"):
            for k, v in sorted(d["draft"].items()):
                print(f"      초안({k}): {v}")
    print(
        "판단 합계: ACT {ACT} · ASK {ASK} · BLOCK {BLOCK} · SILENT {SILENT} · 외부 효과 0건".format(**result.counts)
    )
    if result.counts.get("ACT"):
        print("다음: 초안을 읽고 `python -m renewal_elf approve <request_id>` 로 발송")


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="renewal_elf",
        description="Renewal Elf (갱신 요정) — a personal renewal agent that lives on a Fly.io Sprite.",
    )
    p.add_argument("--version", action="version", version=f"renewal-elf {__version__}")
    p.add_argument("--home", default=str(default_home()), help="agent home (default: ~/.renewal-elf)")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("init", help="create the agent home; --with-samples copies the demo quotes")
    s.add_argument("--with-samples", action="store_true")

    s = sub.add_parser("run", help="scan inbox/ once and decide (never sends)")
    s.add_argument("--json", action="store_true")

    sub.add_parser("status", help="show pending drafts and counts")
    sub.add_parser("connectors", help="list Sprites connectors visible from this Sprite")
    sub.add_parser("serve", help="serve the Ugly Sweater dashboard")

    s = sub.add_parser("approve", help="send the reviewed draft through a Sprites connector")
    s.add_argument("request_id")
    s.add_argument("--gateway", choices=("auto", "local", "live"), default="auto")

    s = sub.add_parser("reject", help="close a request without sending")
    s.add_argument("request_id")
    s.add_argument("--reason", default="")

    s = sub.add_parser("demo", help="run the deterministic 6-case demo into a temp folder")
    s.add_argument("--dir", default=None, help="base directory for the demo home")

    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    home = Path(args.home).expanduser()

    try:
        if args.cmd == "init":
            seed(home, with_samples=args.with_samples)
            print(f"초기화 완료: {home}" + (" (샘플 견적 포함)" if args.with_samples else ""))
            return 0

        if args.cmd == "run":
            result = run_once(home)
            if args.json:
                print(json.dumps(result.as_dict(), ensure_ascii=False, indent=2, sort_keys=True))
            else:
                _print_run(result)
            return 0

        if args.cmd == "status":
            print(format_status(status(home)))
            return 0

        if args.cmd == "connectors":
            gw = make_gateway("auto", home)
            listing = gw.list_gateway()
            if listing is None:
                print("로컬 모드 — Sprites 게이트웨이가 보이지 않아 호출을 기록만 합니다 (simulated).")
                print("스프라이트 안에서 실행하면 http://sprite.internal/v1/gateway/list 를 자동으로 읽습니다.")
                return 0
            conns = listing.get("connections") or []
            print(f"연결된 커넥터 {len(conns)}개")
            for c in conns:
                print(f"  - {c.get('provider') or c.get('name')}: {c.get('gateway_base_url') or c.get('base_url') or '?'}")
            for c in listing.get("available") or []:
                print(f"  (설정 가능) {c.get('provider') or c.get('name')}")
            return 0

        if args.cmd == "serve":
            serve(home, host=os.environ.get("RENEWAL_ELF_HOST", "0.0.0.0"), port=int(os.environ.get("PORT", "8080")))
            return 0

        if args.cmd == "approve":
            req = approve(home, args.request_id, gateway_mode=args.gateway)
            d = req["delivery"]
            print(
                f"승인 완료: {req['request_id']} → {req['state']} · connector={d['connector']} · "
                f"simulated={d['simulated']} · result={json.dumps(d['result'], ensure_ascii=False, sort_keys=True)}"
            )
            if d["simulated"]:
                print("(로컬 시뮬레이션 — 실제 발송 없음. 스프라이트에서는 --gateway live 또는 auto)")
            return 0

        if args.cmd == "reject":
            req = reject(home, args.request_id, reason=args.reason)
            print(f"거절 기록: {req['request_id']} → {req['state']} (발송 없음)")
            return 0

        if args.cmd == "demo":
            result = run_demo(args.dir)
            print(format_demo(result))
            return 0 if result["ok"] else 1
    except (AgentError, StateError, ValueError) as exc:
        print(f"오류: {exc}", file=sys.stderr)
        return 2

    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
