"""Lightweight indexing to accelerate id lookups."""
from typing import Iterable


def build_id_index(users: Iterable[dict]) -> dict:
    return {int(u.get("id")): u for u in users if isinstance(u, dict) and u.get("id") is not None}
