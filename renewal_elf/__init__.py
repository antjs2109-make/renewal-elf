"""Renewal Elf (갱신 요정) — a personal agent that lives on a Fly.io Sprite.

It watches a folder of renewal quotes on the Sprite's durable disk and only
rings the bell (through a Sprites connector) when the numbers actually change.

Built for Hack-mas 2026 (Fly.io, 2026-12-26 .. 2027-01-01).
Standard library only — Python 3.11+ (tomllib).
"""

__version__ = "0.1.0"
__all__ = ["__version__"]
