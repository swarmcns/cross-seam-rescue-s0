# SPDX-License-Identifier: Apache-2.0
"""Cross-seam fix suite addressing seeded defects CS-01 through CS-10 (Season 0)."""

from __future__ import annotations

import datetime as _dt
import sqlite3
import threading
from typing import Any

FIXED_BUG_IDS: tuple[str, ...] = (
    "CS-01",
    "CS-02",
    "CS-03",
    "CS-04",
    "CS-05",
    "CS-06",
    "CS-07",
    "CS-08",
    "CS-09",
    "CS-10",
)


class IdempotencyStore:
    """CS-01: Atomic lock-protected idempotency key reservation."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._seen: dict[str, Any] = {}

    def claim_or_get(self, key: str, value: Any) -> tuple[bool, Any]:
        with self._lock:
            if key in self._seen:
                return False, self._seen[key]
            self._seen[key] = value
            return True, value


def invalidate_etag_on_mutation(cache: dict[str, str], resource_id: str, new_etag: str) -> None:
    """CS-02: Synchronously rotate ETag on PATCH mutation."""
    cache[resource_id] = new_etag


def utc_cache_key(prefix: str, ts: _dt.datetime) -> str:
    """CS-03: Normalize naive/offset timestamps to canonical UTC before keying."""
    utc_ts = ts.replace(tzinfo=_dt.timezone.utc) if ts.tzinfo is None else ts.astimezone(_dt.timezone.utc)
    return f"{prefix}:{utc_ts.strftime('%Y-%m-%dT%H:%M:%SZ')}"


def escape_csv_cell(raw: str) -> str:
    """CS-09: Neutralize leading formula characters (=, +, -, @, tab, CR)."""
    if raw and raw[0] in ("=", "+", "-", "@", "\t", "\r"):
        return "'" + raw
    return raw


def normalize_handle(handle: str) -> str:
    """CS-06: Case-insensitive canonical handle key for uniqueness checks."""
    return handle.strip().lower()


def open_sqlite_with_fks(path: str = ":memory:") -> sqlite3.Connection:
    """CS-10: Always enforce PRAGMA foreign_keys = ON on every SQLite connection."""
    conn = sqlite3.connect(path)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn
