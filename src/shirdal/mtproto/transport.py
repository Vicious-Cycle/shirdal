"""Zero-dependency asyncio TCP transports for MTProto 2.0.

Supports Abridged, Intermediate, Padded Intermediate, Obfuscated2 (with optional
MTProxy secret), and FakeTLS (ee-secret) framing over direct TCP, SOCKS5, or HTTP
CONNECT proxies.
"""

from __future__ import annotations

import asyncio
import base64
import hashlib
import hmac
import ipaddress
import os
import secrets
import socket
import struct
import time
from dataclasses import dataclass
from typing import Any, Protocol
from urllib.parse import unquote, urlparse

try:
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
except Exception:
    Cipher = algorithms = modes = None  # type: ignore[assignment]

try:
    import shircrypt as _shircrypt
except ImportError:
    _shircrypt = None


class MTProtoTransportError(OSError):
    """Raised on MTProto TCP framing or connection errors."""


class MTProtoTransport(Protocol):
    """Structural protocol implemented by all MTProto transports."""

    @property
    def is_connected(self) -> bool: ...

    async def connect(self) -> None: ...
    async def close(self) -> None: ...
    async def send(self, payload: bytes) -> None: ...
    async def recv(self) -> bytes: ...


@dataclass(slots=True, frozen=True)
class ProxyConfig:
    scheme: str  # "socks5" | "http"
    host: str
    port: int
    username: str | None = None
    password: str | None = None

    @classmethod
    def parse(cls, proxy: ProxyConfig | str | dict[str, Any] | None) -> ProxyConfig | None:
        if proxy is None:
            return None
        if isinstance(proxy, ProxyConfig):
            return proxy
        if isinstance(proxy, dict):
            scheme = str(proxy.get("scheme") or proxy.get("proxy_type") or "socks5").lower()
            host = str(proxy.get("hostname") or proxy.get("host") or proxy.get("addr") or "")
            port = int(proxy.get("port") or (1080 if scheme.startswith("socks") else 8080))
            if not host:
                raise ValueError("Proxy dict must include 'hostname' or 'host'.")
            return cls(
                scheme="socks5" if scheme.startswith("socks") else "http",
                host=host,
                port=port,
                username=proxy.get("username"),
                password=proxy.get("password"),
            )
        u = urlparse(proxy if "://" in proxy else f"socks5://{proxy}")
        scheme = u.scheme.lower()
        if scheme not in ("socks5", "socks5h", "http", "https"):
            raise ValueError(f"Unsupported proxy scheme: {scheme!r}")
        if not u.hostname or not u.port:
            raise ValueError(f"Invalid proxy URL: {proxy!r}")
        return cls(
            scheme="socks5" if scheme.startswith("socks5") else "http",
            host=u.hostname,
            port=u.port,
            username=unquote(u.username) if u.username else None,
            password=unquote(u.password) if u.password else None,
        )


def parse_mtproxy_secret(secret: bytes | str) -> tuple[str, bytes, str | None]:
    """Parse an MTProxy secret into (kind, raw_16_byte_secret, domain_or_none).

    Supports:
    - Raw 16-byte secret (bytes or 32-char hex): ("plain", key16, None)
    - dd-prefixed 17-byte secret (34-char hex): ("dd", key16, None)
    - ee-prefixed FakeTLS secret (bytes or hex >= 18 bytes): ("faketls", key16, domain)
    """
    if isinstance(secret, str):
        s = secret.strip()
        if s.startswith(("dd", "DD")) and len(s) == 34:
            return "dd", bytes.fromhex(s[2:]), None
        if s.startswith(("ee", "EE")) and len(s) >= 36:
            raw = bytes.fromhex(s)
            return "faketls", raw[1:17], raw[17:].decode("ascii", errors="replace")
        raw = bytes.fromhex(s)
    else:
        raw = bytes(secret)

    if len(raw) == 16:
        return "plain", raw, None
    if len(raw) == 17 and raw[0] == 0xDD:
        return "dd", raw[1:17], None
    if len(raw) >= 18 and raw[0] == 0xEE:
        return "faketls", raw[1:17], raw[17:].decode("ascii", errors="replace")
    raise ValueError(f"Unsupported MTProxy secret length/format ({len(raw)} bytes).")


async def _open_tcp(host: str, port: int) -> tuple[asyncio.StreamReader, asyncio.StreamWriter]:
    """Open TCP connection compatible with both stdlib asyncio and older uvloop builds."""
    try:
        return await asyncio.open_connection(host, port, happy_eyeballs_delay=0.25)
    except TypeError:
        return await asyncio.open_connection(host, port)


async def _socks5_handshake(
    reader: asyncio.StreamReader,
    writer: asyncio.StreamWriter,
    target_host: str,
    target_port: int,
    proxy: ProxyConfig,
) -> None:
    has_auth = proxy.username is not None or proxy.password is not None
    methods = b"\x00\x02" if has_auth else b"\x00"
    writer.write(bytes([0x05, len(methods)]) + methods)
    await writer.drain()

    ver, method = await reader.readexactly(2)
    if ver != 0x05:
        raise MTProtoTransportError(f"Invalid SOCKS5 greeting version: {ver}")
    if method == 0xFF:
        raise MTProtoTransportError("SOCKS5 proxy rejected all authentication methods.")
    if method == 0x02:
        u_bytes = (proxy.username or "").encode("utf-8")
        p_bytes = (proxy.password or "").encode("utf-8")
        writer.write(bytes([0x01, len(u_bytes)]) + u_bytes + bytes([len(p_bytes)]) + p_bytes)
        await writer.drain()
        auth_ver, status = await reader.readexactly(2)
        if auth_ver != 0x01 or status != 0x00:
            raise MTProtoTransportError("SOCKS5 authentication failed.")
    elif method != 0x00:
        raise MTProtoTransportError(f"Unsupported SOCKS5 auth method: {method}")

    try:
        ip = ipaddress.ip_address(target_host)
        addr_part = (b"\x01" if ip.version == 4 else b"\x04") + ip.packed
    except ValueError:
        hb = target_host.encode("utf-8")
        addr_part = b"\x03" + bytes([len(hb)]) + hb

    writer.write(b"\x05\x01\x00" + addr_part + struct.pack(">H", target_port))
    await writer.drain()

    resp = await reader.readexactly(4)
    if resp[0] != 0x05 or resp[1] != 0x00:
        raise MTProtoTransportError(f"SOCKS5 CONNECT failed with reply code {resp[1]}")
    atyp = resp[3]
    if atyp == 0x01:
        await reader.readexactly(4 + 2)
    elif atyp == 0x04:
        await reader.readexactly(16 + 2)
    elif atyp == 0x03:
        n = (await reader.readexactly(1))[0]
        await reader.readexactly(n + 2)
    else:
        raise MTProtoTransportError(f"Unknown SOCKS5 address type: {atyp}")


async def _http_connect_handshake(
    reader: asyncio.StreamReader,
    writer: asyncio.StreamWriter,
    target_host: str,
    target_port: int,
    proxy: ProxyConfig,
) -> None:
    lines = [
        f"CONNECT {target_host}:{target_port} HTTP/1.1",
        f"Host: {target_host}:{target_port}",
    ]
    if proxy.username is not None or proxy.password is not None:
        creds = f"{proxy.username or ''}:{proxy.password or ''}".encode("utf-8")
        token = base64.b64encode(creds).decode("ascii")
        lines.append(f"Proxy-Authorization: Basic {token}")
    lines.append("")
    lines.append("")
    writer.write("\r\n".join(lines).encode("ascii"))
    await writer.drain()

    status_line = await reader.readline()
    parts = status_line.split(None, 2)
    if len(parts) < 2 or parts[1] != b"200":
        raise MTProtoTransportError(
            f"HTTP CONNECT proxy failed: {status_line.decode('latin-1', errors='replace').strip()}"
        )
    while True:
        hdr = await reader.readline()
        if hdr in (b"\r\n", b"\n", b""):
            break


class _BaseTCPTransport:
    """Shared asyncio TCP socket, proxy dialing, and stream read/write base."""

    def __init__(
        self,
        host: str,
        port: int = 443,
        *,
        timeout: float = 15.0,
        proxy: ProxyConfig | str | dict[str, Any] | None = None,
    ) -> None:
        self.host = host
        self.port = int(port)
        self.timeout = float(timeout)
        self.proxy = ProxyConfig.parse(proxy)
        self._reader: asyncio.StreamReader | None = None
        self._writer: asyncio.StreamWriter | None = None
        self._send_lock = asyncio.Lock()
        self._header_sent = False

    @property
    def is_connected(self) -> bool:
        return self._writer is not None and not self._writer.is_closing()

    async def connect(self) -> None:
        if self.is_connected:
            return
        if self.proxy is not None:
            async def _dial_via_proxy() -> tuple[asyncio.StreamReader, asyncio.StreamWriter]:
                assert self.proxy is not None
                r, w = await _open_tcp(self.proxy.host, self.proxy.port)
                try:
                    if self.proxy.scheme == "socks5":
                        await _socks5_handshake(r, w, self.host, self.port, self.proxy)
                    else:
                        await _http_connect_handshake(r, w, self.host, self.port, self.proxy)
                except BaseException:
                    w.close()
                    raise
                return r, w

            self._reader, self._writer = await asyncio.wait_for(_dial_via_proxy(), timeout=self.timeout)
        else:
            self._reader, self._writer = await asyncio.wait_for(
                _open_tcp(self.host, self.port),
                timeout=self.timeout,
            )
        if self._writer is not None:
            sock = self._writer.get_extra_info("socket")
            if sock is not None:
                try:
                    sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
                except OSError:
                    pass
        self._header_sent = False

    async def close(self) -> None:
        writer = self._writer
        if writer is None:
            self._reader = None
            self._header_sent = False
            return
        try:
            writer.close()
            await asyncio.wait_for(writer.wait_closed(), timeout=2.0)
        except (OSError, TimeoutError):
            pass
        finally:
            self._reader = None
            self._writer = None
            self._header_sent = False

    async def _write_raw(self, data: bytes) -> None:
        if not self.is_connected or self._writer is None:
            raise MTProtoTransportError("Transport is not connected.")
        self._writer.write(data)
        await self._writer.drain()

    async def _read_exact(self, n: int, context: str = "stream") -> bytes:
        if not self.is_connected or self._reader is None:
            raise MTProtoTransportError("Transport is not connected.")
        try:
            return await self._reader.readexactly(n)
        except asyncio.IncompleteReadError as exc:
            raise MTProtoTransportError(f"Connection closed while reading {context}.") from exc

    @staticmethod
    def _check_transport_error(data: bytes) -> None:
        if len(data) == 4:
            code = struct.unpack("<i", data)[0]
            if code < 0:
                raise MTProtoTransportError(f"MTProto transport error code: {code}")


class TCPAbridgedTransport(_BaseTCPTransport):
    """Asyncio TCP Abridged transport (0xef header, 4-byte word framing)."""

    HEADER_BYTE = b"\xef"
    OBFUSCATED_TAG = b"\xef\xef\xef\xef"

    async def send(self, payload: bytes) -> None:
        if not self.is_connected or self._writer is None:
            raise MTProtoTransportError("Transport is not connected.")
        if len(payload) % 4 != 0:
            raise MTProtoTransportError(f"Abridged payload must be 4-byte aligned, got {len(payload)} bytes.")

        words = len(payload) // 4
        if words < 127:
            frame_header = bytes([words])
        else:
            if words >= (1 << 24):
                raise MTProtoTransportError(f"Payload too large: {len(payload)} bytes")
            frame_header = b"\x7f" + words.to_bytes(3, "little")

        async with self._send_lock:
            chunk = (self.HEADER_BYTE if not self._header_sent else b"") + frame_header + payload
            self._header_sent = True
            await self._write_raw(chunk)

    async def recv(self) -> bytes:
        first_raw = await self._read_exact(1, "frame header")
        first = first_raw[0]
        if first < 127:
            words = first
        elif first == 127:
            ext = await self._read_exact(3, "extended frame length")
            words = int.from_bytes(ext, "little")
        else:
            raise MTProtoTransportError(f"Invalid abridged frame prefix: 0x{first:02x}")

        frame_len = words * 4
        if frame_len > 16 * 1024 * 1024:
            raise MTProtoTransportError(f"Abridged frame too large: {frame_len} bytes")
        data = await self._read_exact(frame_len, "frame payload")
        self._check_transport_error(data)
        return data


class TCPIntermediateTransport(_BaseTCPTransport):
    """Asyncio TCP Intermediate transport (0xeeeeeeee header, 4-byte LE length prefix)."""

    HEADER_BYTES = b"\xee\xee\xee\xee"
    OBFUSCATED_TAG = b"\xee\xee\xee\xee"

    async def send(self, payload: bytes) -> None:
        if not self.is_connected:
            raise MTProtoTransportError("Transport is not connected.")
        if len(payload) % 4 != 0:
            raise MTProtoTransportError(
                f"Intermediate payload must be 4-byte aligned, got {len(payload)} bytes."
            )
        frame_header = struct.pack("<I", len(payload))
        async with self._send_lock:
            chunk = (self.HEADER_BYTES if not self._header_sent else b"") + frame_header + payload
            self._header_sent = True
            await self._write_raw(chunk)

    async def recv(self) -> bytes:
        hdr = await self._read_exact(4, "intermediate frame length")
        length = struct.unpack("<I", hdr)[0]
        if length > 16 * 1024 * 1024:
            raise MTProtoTransportError(f"Intermediate frame too large: {length} bytes")
        data = await self._read_exact(length, "intermediate frame payload")
        self._check_transport_error(data)
        return data


class TCPIntermediatePaddedTransport(_BaseTCPTransport):
    """Asyncio TCP Padded Intermediate transport (0xdddddddd header, 0..15 random padding)."""

    HEADER_BYTES = b"\xdd\xdd\xdd\xdd"
    OBFUSCATED_TAG = b"\xdd\xdd\xdd\xdd"

    async def send(self, payload: bytes) -> None:
        if not self.is_connected:
            raise MTProtoTransportError("Transport is not connected.")
        if len(payload) % 4 != 0:
            raise MTProtoTransportError(
                f"Padded intermediate payload must be 4-byte aligned, got {len(payload)} bytes."
            )
        pad_len = secrets.randbelow(4)
        padded = payload + os.urandom(pad_len)
        frame_header = struct.pack("<I", len(padded))
        async with self._send_lock:
            chunk = (self.HEADER_BYTES if not self._header_sent else b"") + frame_header + padded
            self._header_sent = True
            await self._write_raw(chunk)

    async def recv(self) -> bytes:
        hdr = await self._read_exact(4, "padded intermediate frame length")
        length = struct.unpack("<I", hdr)[0]
        if length > 16 * 1024 * 1024:
            raise MTProtoTransportError(f"Padded intermediate frame too large: {length} bytes")
        raw = await self._read_exact(length, "padded intermediate frame payload")
        trim = len(raw) % 4
        data = raw[:-trim] if trim else raw
        self._check_transport_error(data)
        return data


_FORBIDDEN_OBFUSCATED_PREFIXES = (
    b"HEAD",
    b"POST",
    b"GET ",
    b"OPTI",
    b"\xee\xee\xee\xee",
    b"\xdd\xdd\xdd\xdd",
    b"\x16\x03\x01\x02",
)


def _build_obfuscated2_init(
    protocol_tag: bytes,
    *,
    dc_id: int | None = None,
    secret: bytes | None = None,
) -> tuple[bytes, Any, Any]:
    """Build 64-byte MTProto Obfuscated2 init packet and AES-256-CTR encryptor/decryptor."""
    while True:
        init = bytearray(os.urandom(64))
        if init[0] == 0xEF:
            continue
        if bytes(init[:4]) in _FORBIDDEN_OBFUSCATED_PREFIXES:
            continue
        if bytes(init[4:8]) == b"\x00\x00\x00\x00":
            continue
        break

    init[56:60] = protocol_tag
    if dc_id is not None:
        init[60:62] = struct.pack("<h", int(dc_id))

    init_rev = bytes(init)[::-1]
    enc_key = bytes(init[8:40])
    enc_iv = bytes(init[40:56])
    dec_key = init_rev[8:40]
    dec_iv = init_rev[40:56]

    if secret is not None:
        enc_key = hashlib.sha256(enc_key + secret).digest()
        dec_key = hashlib.sha256(dec_key + secret).digest()

    if _shircrypt is not None and _shircrypt.BACKEND == "rust" and hasattr(_shircrypt, "Ctr256Stream"):
        encryptor = _shircrypt.Ctr256Stream(enc_key, enc_iv)
        decryptor = _shircrypt.Ctr256Stream(dec_key, dec_iv)
    else:
        if Cipher is None or algorithms is None or modes is None:
            raise MTProtoTransportError(
                "MTProto Obfuscated2 requires 'shircrypt' or 'cryptography'. "
                "Install with: pip install shirdal[crypto]"
            )
        encryptor = Cipher(algorithms.AES(enc_key), modes.CTR(enc_iv)).encryptor()
        decryptor = Cipher(algorithms.AES(dec_key), modes.CTR(dec_iv)).decryptor()

    encrypted_init = encryptor.update(bytes(init))
    final_init = bytes(init[:56]) + encrypted_init[56:64]
    return final_init, encryptor, decryptor


class Obfuscated2Transport(_BaseTCPTransport):
    """MTProto Obfuscated2 (AES-256-CTR stream) over Abridged/Intermediate/Padded framing."""

    _PROTOCOL_TAGS = {
        "abridged": b"\xef\xef\xef\xef",
        "intermediate": b"\xee\xee\xee\xee",
        "padded": b"\xdd\xdd\xdd\xdd",
    }

    def __init__(
        self,
        host: str,
        port: int = 443,
        *,
        inner: str = "padded",
        dc_id: int | None = None,
        secret: bytes | str | None = None,
        timeout: float = 15.0,
        proxy: ProxyConfig | str | dict[str, Any] | None = None,
    ) -> None:
        super().__init__(host, port, timeout=timeout, proxy=proxy)
        if inner not in self._PROTOCOL_TAGS:
            raise ValueError(f"Unsupported inner protocol for Obfuscated2: {inner!r}")
        self.inner = inner
        self.dc_id = dc_id
        self._secret: bytes | None = None
        if secret is not None:
            _, self._secret, _ = parse_mtproxy_secret(secret)
        self._encryptor: Any = None
        self._decryptor: Any = None

    async def connect(self) -> None:
        was_connected = self.is_connected
        await super().connect()
        if not was_connected:
            try:
                await self._init_obfuscation()
            except BaseException:
                await self.close()
                raise

    async def _init_obfuscation(self) -> None:
        init_pkt, self._encryptor, self._decryptor = _build_obfuscated2_init(
            self._PROTOCOL_TAGS[self.inner],
            dc_id=self.dc_id,
            secret=self._secret,
        )
        await self._write_raw(init_pkt)
        self._header_sent = True

    async def close(self) -> None:
        self._encryptor = None
        self._decryptor = None
        await super().close()

    async def _write_obfuscated(self, data: bytes) -> None:
        if self._encryptor is None:
            raise MTProtoTransportError("Obfuscated2 stream is not initialized.")
        await self._write_raw(self._encryptor.update(data))

    async def _read_obfuscated(self, n: int, context: str = "obfuscated stream") -> bytes:
        if self._decryptor is None:
            raise MTProtoTransportError("Obfuscated2 stream is not initialized.")
        raw = await self._read_exact(n, context)
        return bytes(self._decryptor.update(raw))

    async def send(self, payload: bytes) -> None:
        if not self.is_connected:
            raise MTProtoTransportError("Transport is not connected.")
        if len(payload) % 4 != 0:
            raise MTProtoTransportError(f"Payload must be 4-byte aligned, got {len(payload)} bytes.")

        if self.inner == "abridged":
            words = len(payload) // 4
            hdr = bytes([words]) if words < 127 else b"\x7f" + words.to_bytes(3, "little")
            frame = hdr + payload
        elif self.inner == "padded":
            padded = payload + os.urandom(secrets.randbelow(4))
            frame = struct.pack("<I", len(padded)) + padded
        else:
            frame = struct.pack("<I", len(payload)) + payload

        async with self._send_lock:
            await self._write_obfuscated(frame)

    async def recv(self) -> bytes:
        if self.inner == "abridged":
            first = (await self._read_obfuscated(1, "obfuscated abridged header"))[0]
            if first < 127:
                words = first
            elif first == 127:
                ext = await self._read_obfuscated(3, "obfuscated extended length")
                words = int.from_bytes(ext, "little")
            else:
                raise MTProtoTransportError(f"Invalid obfuscated abridged prefix: 0x{first:02x}")
            frame_len = words * 4
            if frame_len > 16 * 1024 * 1024:
                raise MTProtoTransportError(f"Obfuscated abridged frame too large: {frame_len} bytes")
            data = await self._read_obfuscated(frame_len, "obfuscated payload")
        else:
            hdr = await self._read_obfuscated(4, "obfuscated frame length")
            length = struct.unpack("<I", hdr)[0]
            if length > 16 * 1024 * 1024:
                raise MTProtoTransportError(f"Obfuscated frame too large: {length} bytes")
            raw = await self._read_obfuscated(length, "obfuscated payload")
            if self.inner == "padded":
                trim = len(raw) % 4
                data = raw[:-trim] if trim else raw
            else:
                data = raw
        self._check_transport_error(data)
        return data


def build_faketls_client_hello(secret: bytes, domain: str, *, timestamp: int | None = None) -> tuple[bytes, bytes]:
    """Build a TLS 1.3 ClientHello with MTProxy FakeTLS HMAC-SHA256 digest in ClientRandom."""
    domain_bytes = domain.encode("ascii")
    ts = int(time.time()) if timestamp is None else int(timestamp)
    session_id = os.urandom(32)
    # Minimal realistic TLS 1.3 ClientHello body (client_random zeroed first for HMAC)
    sni_entry = b"\x00" + struct.pack(">H", len(domain_bytes)) + domain_bytes
    sni_ext = struct.pack(">HH", 0x0000, len(sni_entry) + 2) + struct.pack(">H", len(sni_entry)) + sni_entry
    supported_versions = struct.pack(">HHB", 0x002B, 3, 2) + b"\x03\x04"
    key_share_pub = os.urandom(32)
    key_share_entry = struct.pack(">HH", 0x001D, len(key_share_pub)) + key_share_pub
    key_share_ext = struct.pack(">HH", 0x0033, len(key_share_entry) + 2) + struct.pack(">H", len(key_share_entry)) + key_share_entry
    extensions = sni_ext + supported_versions + key_share_ext

    cipher_suites = b"\x13\x01\x13\x02\x13\x03"
    body_prefix = b"\x03\x03" + (b"\x00" * 32) + bytes([len(session_id)]) + session_id
    body_suffix = (
        struct.pack(">H", len(cipher_suites))
        + cipher_suites
        + b"\x01\x00"
        + struct.pack(">H", len(extensions))
        + extensions
    )
    handshake_len = len(body_prefix) + len(body_suffix)
    handshake_hdr = b"\x01" + handshake_len.to_bytes(3, "big")
    record_hdr = b"\x16\x03\x01" + struct.pack(">H", 4 + handshake_len)

    zeroed_record = bytearray(record_hdr + handshake_hdr + body_prefix + body_suffix)
    digest = hmac.new(secret, bytes(zeroed_record), hashlib.sha256).digest()
    ts_bytes = struct.pack("<I", ts)
    client_random = bytes(a ^ b for a, b in zip(digest, (b"\x00" * 28) + ts_bytes))

    # Patch client_random at offset 5 (record_hdr) + 4 (hs_hdr) + 2 (legacy_version) = 11
    zeroed_record[11:43] = client_random
    return bytes(zeroed_record), client_random


class FakeTLSTransport(Obfuscated2Transport):
    """MTProxy FakeTLS (ee-secret) transport wrapping Obfuscated2 inside TLS ApplicationData."""

    _TLS_APP_DATA_PREFIX = b"\x17\x03\x03"
    _MAX_TLS_RECORD = 16384

    def __init__(
        self,
        host: str,
        port: int = 443,
        *,
        secret: bytes | str,
        domain: str | None = None,
        inner: str = "padded",
        dc_id: int | None = None,
        timeout: float = 15.0,
        proxy: ProxyConfig | str | dict[str, Any] | None = None,
    ) -> None:
        kind, key16, parsed_domain = parse_mtproxy_secret(secret)
        if kind != "faketls" and domain is None:
            raise ValueError("FakeTLSTransport requires an 'ee' secret or explicit domain.")
        self.domain = domain or parsed_domain or "www.google.com"
        super().__init__(
            host,
            port,
            inner=inner,
            dc_id=dc_id,
            secret=key16,
            timeout=timeout,
            proxy=proxy,
        )
        self._tls_rx_buf = bytearray()

    async def connect(self) -> None:
        was_connected = self.is_connected
        await _BaseTCPTransport.connect(self)
        if not was_connected:
            try:
                await self._faketls_handshake()
                await self._init_obfuscation()
            except BaseException:
                await self.close()
                raise

    async def close(self) -> None:
        self._tls_rx_buf.clear()
        await super().close()

    async def _faketls_handshake(self) -> None:
        assert self._secret is not None
        hello_pkt, client_random = build_faketls_client_hello(self._secret, self.domain)
        await _BaseTCPTransport._write_raw(self, hello_pkt)

        # Read ServerHello (0x16 0x03 0x03) + optional ChangeCipherSpec (0x14) + fake handshake AppData (0x17)
        server_hello_rec = await self._read_tls_record()
        if server_hello_rec[0] != 0x16:
            raise MTProtoTransportError(f"Expected TLS ServerHello record (0x16), got 0x{server_hello_rec[0]:02x}")
        if len(server_hello_rec) < 43:
            raise MTProtoTransportError(
                f"FakeTLS ServerHello record too short ({len(server_hello_rec)} bytes, expected >= 43)."
            )
        srv_random = server_hello_rec[11:43]
        zeroed_srv = server_hello_rec[:11] + (b"\x00" * 32) + server_hello_rec[43:]
        expected_single = hmac.new(self._secret, client_random + zeroed_srv, hashlib.sha256).digest()
        if not hmac.compare_digest(srv_random, expected_single):
            # Real MTProxy / mtg servers compute HMAC over the entire server flight
            # (ServerHello + ChangeCipherSpec + fake encrypted handshake AppData 0x17).
            flight = bytearray(zeroed_srv)
            matched = False
            for _ in range(4):
                rec = await asyncio.wait_for(self._read_tls_record(), timeout=self.timeout)
                flight.extend(rec)
                expected_flight = hmac.new(self._secret, client_random + bytes(flight), hashlib.sha256).digest()
                if hmac.compare_digest(srv_random, expected_flight):
                    matched = True
                    break
                if rec[0] == 0x17:
                    continue
            if not matched:
                raise MTProtoTransportError("FakeTLS ServerHello HMAC verification failed.")

    async def _read_tls_record(self) -> bytes:
        hdr = await _BaseTCPTransport._read_exact(self, 5, "TLS record header")
        rec_len = struct.unpack(">H", hdr[3:5])[0]
        payload = await _BaseTCPTransport._read_exact(self, rec_len, "TLS record payload")
        return hdr + payload

    async def _write_raw(self, data: bytes) -> None:
        # Wrap outgoing obfuscated bytes in TLS 1.3 ApplicationData records
        view = memoryview(data)
        out = bytearray()
        for off in range(0, len(view), self._MAX_TLS_RECORD):
            chunk = view[off : off + self._MAX_TLS_RECORD]
            out.extend(self._TLS_APP_DATA_PREFIX)
            out.extend(struct.pack(">H", len(chunk)))
            out.extend(chunk)
        await _BaseTCPTransport._write_raw(self, bytes(out))

    async def _read_exact(self, n: int, context: str = "FakeTLS stream") -> bytes:
        while len(self._tls_rx_buf) < n:
            rec = await self._read_tls_record()
            rec_type = rec[0]
            if rec_type == 0x14:
                # TLS ChangeCipherSpec: skip
                continue
            if rec_type != 0x17:
                raise MTProtoTransportError(f"Unexpected TLS record type 0x{rec_type:02x} while reading {context}.")
            self._tls_rx_buf.extend(rec[5:])
        out = bytes(self._tls_rx_buf[:n])
        del self._tls_rx_buf[:n]
        return out


def create_transport(
    host: str,
    port: int = 443,
    *,
    mode: str = "abridged",
    timeout: float = 15.0,
    proxy: ProxyConfig | str | dict[str, Any] | None = None,
    dc_id: int | None = None,
    secret: bytes | str | None = None,
    domain: str | None = None,
) -> _BaseTCPTransport:
    """Factory for MTProto 2.0 TCP transports."""
    norm = mode.strip().lower()
    if norm == "abridged":
        return TCPAbridgedTransport(host, port, timeout=timeout, proxy=proxy)
    if norm == "intermediate":
        return TCPIntermediateTransport(host, port, timeout=timeout, proxy=proxy)
    if norm in ("padded", "intermediate_padded"):
        return TCPIntermediatePaddedTransport(host, port, timeout=timeout, proxy=proxy)
    if norm in ("obfuscated", "obfuscated2"):
        return Obfuscated2Transport(host, port, dc_id=dc_id, secret=secret, timeout=timeout, proxy=proxy)
    if norm == "faketls":
        if secret is None:
            raise ValueError("FakeTLS transport requires an MTProxy secret.")
        return FakeTLSTransport(host, port, secret=secret, domain=domain, dc_id=dc_id, timeout=timeout, proxy=proxy)
    raise ValueError(f"Unsupported MTProto transport mode: {mode!r}")
