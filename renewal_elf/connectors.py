"""Sprites connector calls used by the elf.

Providers
---------
agentmail (default)  POST {base}/v0/inboxes/{inbox_id}/messages/send
                     GET  {base}/v0/inboxes/{inbox_id}/messages?limit=N
github               POST {base}/repos/{owner}/{repo}/issues

The base URL comes from the gateway list response
(``connector.gateway_base_url``) — the credential itself never enters the
Sprite, so this code has nothing to leak.
"""

from __future__ import annotations

from urllib.parse import quote as urlquote

from .gateway import (
    ConnectorNotFound,
    GatewayError,
    LocalGateway,
    LiveGateway,
    find_connection,
    gateway_base_url,
    local_gateway_base_url,
)


def resolve_connector_base(gateway: LocalGateway | LiveGateway, provider: str) -> str:
    """Return the gateway base URL for ``provider``.

    In local (simulated) mode this returns the Sprites 2 URL shape with a
    placeholder connection id — nothing is fetched.
    """
    if isinstance(gateway, LocalGateway):
        return local_gateway_base_url(provider)
    listing = gateway.list_gateway()
    base = gateway_base_url(listing, provider)
    if base:
        return base
    entry = find_connection(listing, provider)
    if entry and entry.get("access_reason"):
        raise ConnectorNotFound(
            f"{provider} connector is connected but this Sprite is not allowed: "
            f"{entry.get('access_reason')}"
        )
    raise ConnectorNotFound(
        f"no '{provider}' connector for this Sprite. In the Sprite run "
        f"`sprite-env connectors find {provider}` and connect it in the Fly.io "
        "dashboard (Sprites -> Connectors -> Add connector), then grant this Sprite access."
    )


def agentmail_send(
    gateway: LocalGateway | LiveGateway,
    base_url: str,
    inbox_id: str,
    to: str,
    subject: str,
    text: str,
) -> dict:
    url = f"{base_url.rstrip('/')}/v0/inboxes/{urlquote(inbox_id, safe='@')}/messages/send"
    return gateway.call(
        "POST",
        url,
        {"to": to, "subject": subject, "text": text},
    )


def agentmail_list_messages(
    gateway: LocalGateway | LiveGateway,
    base_url: str,
    inbox_id: str,
    limit: int = 10,
) -> dict:
    url = f"{base_url.rstrip('/')}/v0/inboxes/{urlquote(inbox_id, safe='@')}/messages?limit={int(limit)}"
    return gateway.call("GET", url)


def github_create_issue(
    gateway: LocalGateway | LiveGateway,
    base_url: str,
    repo: str,
    title: str,
    body: str,
    labels: list[str] | None = None,
) -> dict:
    if not repo or "/" not in repo:
        raise GatewayError("github connector needs [connector] github_repo = 'owner/repo' in profile.toml")
    url = f"{base_url.rstrip('/')}/repos/{repo}/issues"
    payload: dict = {"title": title, "body": body}
    if labels:
        payload["labels"] = list(labels)
    return gateway.call("POST", url, payload)
