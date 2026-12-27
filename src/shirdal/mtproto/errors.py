"""Typed MTProto RPC exceptions parsed from Telegram rpc_error#2144ca19."""

from __future__ import annotations

import re


class MTProtoRPCError(Exception):
    """Base exception raised when Telegram returns rpc_error#2144ca19."""

    def __init__(self, code: int, message: str) -> None:
        self.code = int(code)
        self.message = message
        super().__init__(f"[{self.code}] {self.message}")


class FloodWaitRPCError(MTProtoRPCError):
    """Raised on FLOOD_WAIT_X / SLOWMODE_WAIT_X rate limits."""

    def __init__(self, code: int, message: str, seconds: int) -> None:
        self.seconds = int(seconds)
        self.retry_after = self.seconds
        super().__init__(code, message)


class MigrateRPCError(MTProtoRPCError):
    """Raised on PHONE_MIGRATE_X, USER_MIGRATE_X, NETWORK_MIGRATE_X, FILE_MIGRATE_X."""

    def __init__(self, code: int, message: str, dc_id: int, kind: str) -> None:
        self.dc_id = int(dc_id)
        self.kind = kind
        super().__init__(code, message)


class SessionPasswordNeededError(MTProtoRPCError):
    """Raised when 2FA SRP password verification is required."""


class AuthKeyInvalidError(MTProtoRPCError):
    """Raised when the auth_key is unregistered, revoked, or expired."""


class ChatAdminRequiredError(MTProtoRPCError):
    """Raised when admin privileges or channel access are required."""


class UserPrivacyRestrictedError(MTProtoRPCError):
    """Raised when user privacy settings forbid the requested action."""


class MessageNotModifiedError(MTProtoRPCError):
    """Raised when editMessage is called with identical text/markup."""


class PeerFloodError(MTProtoRPCError):
    """Raised when Telegram flags outbound messaging as peer flood."""


_FLOOD_RE = re.compile(r"^(?:FLOOD_WAIT|SLOWMODE_WAIT|FLOOD_PREMIUM_WAIT)_(\d+)$")
_MIGRATE_RE = re.compile(r"^(PHONE|USER|NETWORK|FILE)_MIGRATE_(\d+)$")


def parse_rpc_error(code: int, message: str) -> MTProtoRPCError:
    """Convert raw Telegram (code, message) into a specific typed MTProtoRPCError."""
    msg = str(message).strip()
    if m := _FLOOD_RE.match(msg):
        return FloodWaitRPCError(code, msg, int(m.group(1)))
    if m := _MIGRATE_RE.match(msg):
        return MigrateRPCError(code, msg, int(m.group(2)), m.group(1))
    if msg == "SESSION_PASSWORD_NEEDED":
        return SessionPasswordNeededError(code, msg)
    if msg in ("AUTH_KEY_UNREGISTERED", "AUTH_KEY_INVALID", "SESSION_REVOKED", "SESSION_EXPIRED"):
        return AuthKeyInvalidError(code, msg)
    if msg in ("CHAT_ADMIN_REQUIRED", "CHANNEL_PRIVATE", "CHAT_WRITE_FORBIDDEN"):
        return ChatAdminRequiredError(code, msg)
    if msg == "USER_PRIVACY_RESTRICTED":
        return UserPrivacyRestrictedError(code, msg)
    if msg == "MESSAGE_NOT_MODIFIED":
        return MessageNotModifiedError(code, msg)
    if msg == "PEER_FLOOD":
        return PeerFloodError(code, msg)
    return MTProtoRPCError(code, msg)
