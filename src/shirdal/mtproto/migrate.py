"""Session migration utilities from Pyrogram/Kurigram and Telethon to Shirdal."""

from __future__ import annotations

import contextlib
import sqlite3
from pathlib import Path

from shirdal.mtproto.crypto import AuthKey
from shirdal.mtproto.session import MTProtoSessionState

_TELEGRAM_DCS: dict[int, tuple[str, int]] = {
    1: ("149.154.175.53", 443),
    2: ("149.154.167.50", 443),
    3: ("149.154.175.100", 443),
    4: ("149.154.167.91", 443),
    5: ("91.108.56.130", 443),
}


def _save_auth_metadata(dst_path: Path, user_id: int, is_bot: bool) -> None:
    with contextlib.closing(sqlite3.connect(dst_path)) as conn, conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS mtproto_auth (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                self_id INTEGER NOT NULL,
                is_bot INTEGER NOT NULL,
                pts INTEGER NOT NULL DEFAULT 0,
                qts INTEGER NOT NULL DEFAULT 0,
                date INTEGER NOT NULL DEFAULT 0,
                seq INTEGER NOT NULL DEFAULT 0
            )
            """
        )
        conn.execute(
            """
            INSERT INTO mtproto_auth (id, self_id, is_bot, pts, qts, date, seq)
            VALUES (1, ?, ?, 0, 0, 0, 0)
            ON CONFLICT(id) DO UPDATE SET
                self_id = excluded.self_id,
                is_bot = excluded.is_bot
            """,
            (int(user_id), 1 if is_bot else 0),
        )
        conn.commit()


def migrate_pyrogram_session(src_path: str | Path, dst_path: str | Path) -> MTProtoSessionState:
    """Convert a Pyrogram / Kurigram SQLite .session file into a Shirdal SQLite session."""
    src = Path(src_path)
    dst = Path(dst_path)
    if not src.exists():
        raise FileNotFoundError(f"Source session file not found: {src}")

    with contextlib.closing(sqlite3.connect(src)) as conn:
        cols = {row[1] for row in conn.execute("PRAGMA table_info(sessions)").fetchall()}
        if not {"dc_id", "auth_key"}.issubset(cols):
            raise ValueError(f"{src} is not a valid Pyrogram/Kurigram session database.")
        select_cols = ["dc_id", "auth_key"]
        if "user_id" in cols:
            select_cols.append("user_id")
        if "is_bot" in cols:
            select_cols.append("is_bot")
        row = conn.execute(f"SELECT {', '.join(select_cols)} FROM sessions LIMIT 1").fetchone()

    if row is None:
        raise ValueError(f"No session row found in {src}")

    dc_id = int(row[0])
    if row[1] is None:
        raise ValueError(f"Source session {src} has NULL auth_key.")
    auth_key_raw = bytes(row[1])
    host, port = _TELEGRAM_DCS.get(dc_id, _TELEGRAM_DCS[2])
    state = MTProtoSessionState(
        dc_id=dc_id,
        host=host,
        port=port,
        auth_key=AuthKey(auth_key_raw),
        layer=237,
    )
    state.save_sqlite(dst)

    idx = 2
    user_id = int(row[idx]) if "user_id" in cols and row[idx] is not None else 0
    if "user_id" in cols:
        idx += 1
    is_bot = bool(row[idx]) if "is_bot" in cols and row[idx] is not None else False
    if user_id:
        _save_auth_metadata(dst, user_id, is_bot)
    return state


def migrate_telethon_session(src_path: str | Path, dst_path: str | Path) -> MTProtoSessionState:
    """Convert a Telethon SQLite .session file into a Shirdal SQLite session."""
    src = Path(src_path)
    dst = Path(dst_path)
    if not src.exists():
        raise FileNotFoundError(f"Source session file not found: {src}")

    with contextlib.closing(sqlite3.connect(src)) as conn:
        cols = {row[1] for row in conn.execute("PRAGMA table_info(sessions)").fetchall()}
        if not {"dc_id", "server_address", "port", "auth_key"}.issubset(cols):
            raise ValueError(f"{src} is not a valid Telethon session database.")
        row = conn.execute(
            "SELECT dc_id, server_address, port, auth_key FROM sessions LIMIT 1"
        ).fetchone()

    if row is None:
        raise ValueError(f"No session row found in {src}")

    dc_id = int(row[0])
    host = str(row[1]) or _TELEGRAM_DCS.get(dc_id, _TELEGRAM_DCS[2])[0]
    port = int(row[2]) or 443
    if row[3] is None:
        raise ValueError(f"Source session {src} has NULL auth_key.")
    auth_key_raw = bytes(row[3])
    state = MTProtoSessionState(
        dc_id=dc_id,
        host=host,
        port=port,
        auth_key=AuthKey(auth_key_raw),
        layer=237,
    )
    state.save_sqlite(dst)
    return state


def detect_and_migrate_session(
    src_path: str | Path,
    dst_path: str | Path,
    *,
    source_type: str = "auto",
) -> MTProtoSessionState:
    """Auto-detect Pyrogram/Kurigram vs Telethon SQLite session format and migrate to Shirdal."""
    kind = source_type.strip().lower()
    if kind in ("pyrogram", "kurigram", "hydrogram"):
        return migrate_pyrogram_session(src_path, dst_path)
    if kind == "telethon":
        return migrate_telethon_session(src_path, dst_path)
    if kind != "auto":
        raise ValueError(f"Unsupported source session type: {source_type!r}")

    with contextlib.closing(sqlite3.connect(Path(src_path))) as conn:
        cols = {row[1] for row in conn.execute("PRAGMA table_info(sessions)").fetchall()}
    if "server_address" in cols:
        return migrate_telethon_session(src_path, dst_path)
    if {"dc_id", "auth_key"}.issubset(cols):
        return migrate_pyrogram_session(src_path, dst_path)
    raise ValueError(f"Unable to detect session format for {src_path}")
