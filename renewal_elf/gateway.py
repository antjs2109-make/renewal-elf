"""Sprites connector gateway client.

Inside a Sprites 2 Sprite, a connector is called at::

    http://sprite.internal/v1/gateway/<provider>/<connection_id>/<path>

with **no Authorization header** — the gateway authenticates the calling
Sprite and attaches the stored credential. On Sprites 1 the gateway lives at
``https://api.sprites.dev/v1/gateway/...``.

For local development and tests there is ``LocalGateway``: it records every
call it would make to ``outbox/gateway_calls.jsonl`` and returns a
deterministic simulated response, so nothing leaves the machine.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from pathlib import Path

SPRITES2_GATEWAY_LIST = "http://sprite.internal/v1/gateway/list"
SPRITES1_GATEWAY_LIST = "https://api.sprites.dev/v1/gateway/list"
SPRITES2_GATEWAY_ROOT = "http://sprite.internal/v1/gateway"


class GatewayError(RuntimeError):
    """The gateway answered with an error or could not be reached."""


class ConnectorNotFound(RuntimeError):
    """The provider is not connected for this Sprite (or the policy denies it)."""


class LocalGateway:
    """Records connector calls instead of making them. Deterministic."""

    simulated = True

    def __init__(self, home: str | Path):
        self.log_path = Path(home) / "outbox" / "gateway_calls.jsonl"
        self.log_path.parent.mkdir(parents=True, exist_ok=True)

    def _next_seq(self) -> int:
        if not self.log_path.exists():
            return 1
        lines = [ln for ln in self.log_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
        return len(lines) + 1

    def call(self, method: str, url: str, payload: dict | None = None) -> dict:
        seq = self._next_seq()
        path = url.split("?", 1)[0].rstrip("/")
        if path.endswith("/messages/send"):
            result = {"message_id": f"local-msg-{seq:04d}", "thread_id": f"local-thr-{seq:04d}"}
        elif path.endswith("/issues"):
            result = {
                "id": f"local-issue-{seq:04d}",
                "number": 100 + seq,
                "html_url": f"https://github.com/local/renewal-elf/issues/{100 + seq}",
            }
        else:
            result = {"ok": True, "seq": seq}
        record = {
            "simulated": True,
            "method": method,
            "url": url,
            "json": payload,
            "response": result,
        }
        with self.log_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")
        return result

    def list_gateway(self) -> dict | None:
        return None

    def recorded_calls(self) -> list[dict]:
        if not self.log_path.exists():
            return []
        return [
            json.loads(ln)
            for ln in self.log_path.read_text(encoding="utf-8").splitlines()
            if ln.strip()
        ]


class LiveGateway:
    """Calls the real Sprites connector gateway. Never adds an Authorization header."""

    simulated = False

    def call(self, method: str, url: str, payload: dict | None = None) -> dict:
        data = None if payload is None else json.dumps(payload, ensure_ascii=False).encode("utf-8")
        req = urllib.request.Request(url, data=data, method=method)
        if data is not None:
            req.add_header("Content-Type", "application/json")
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:  # noqa: S310 - fixed gateway host
                raw = resp.read().decode("utf-8")
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", "replace")[:500]
            raise GatewayError(f"gateway {exc.code}: {detail}") from exc
        except urllib.error.URLError as exc:
            raise GatewayError(f"gateway unreachable: {exc.reason}") from exc
        if not raw.strip():
            return {}
        try:
            return json.loads(raw)
        except json.JSONDecodeError as exc:
            raise GatewayError(f"gateway returned non-JSON: {raw[:200]!r}") from exc

    def list_gateway(self) -> dict | None:
        """``GET .../v1/gateway/list`` from inside a Sprite; None when not on a Sprite."""
        for url in (SPRITES2_GATEWAY_LIST, SPRITES1_GATEWAY_LIST):
            try:
                with urllib.request.urlopen(url, timeout=5) as resp:  # noqa: S310
                    raw = resp.read().decode("utf-8")
                data = json.loads(raw)
                if isinstance(data, dict):
                    return data
            except (urllib.error.URLError, OSError, ValueError):
                continue
        return None


def make_gateway(mode: str, home: str | Path) -> LocalGateway | LiveGateway:
    """mode: local | live | auto (live when a Sprites gateway answers, else local)."""
    if mode == "local":
        return LocalGateway(home)
    if mode == "live":
        return LiveGateway()
    if mode == "auto":
        live = LiveGateway()
        return live if live.list_gateway() is not None else LocalGateway(home)
    raise ValueError(f"unknown gateway mode: {mode!r}")


def find_connection(listing: dict | None, provider: str) -> dict | None:
    """Pick the connector entry for ``provider`` from a gateway list response."""
    if not listing:
        return None
    want = provider.strip().lower()
    for key in ("connections", "restricted"):
        for entry in listing.get(key) or []:
            if not isinstance(entry, dict):
                continue
            names = {
                str(entry.get("provider", "")).lower(),
                str(entry.get("name", "")).lower(),
                str(entry.get("slug", "")).lower(),
            }
            if want in names:
                return entry
    return None


def gateway_base_url(listing: dict | None, provider: str) -> str | None:
    entry = find_connection(listing, provider)
    if not entry:
        return None
    for key in ("gateway_base_url", "gateway_url", "base_url"):
        value = entry.get(key)
        if value:
            return str(value).rstrip("/")
    return None


def local_gateway_base_url(provider: str, connection_id: str = "conn_local") -> str:
    """Same URL shape as a live Sprites 2 gateway, for local/simulated calls."""
    return f"{SPRITES2_GATEWAY_ROOT}/{provider}/{connection_id}"
