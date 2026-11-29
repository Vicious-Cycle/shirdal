"""Zero-dependency asyncio TCP Abridged transport for MTProto 2.0 (with SOCKS5/HTTP proxy support)."""

from __future__ import annotations

import asyncio
import base64
import ipaddress
import socket
import struct
from dataclasses import dataclass
from typing import Any
from urllib.parse import unquote, urlparse


class MTProtoTransportError(OSError):
    """Raised on MTProto TCP framing or connection errors."""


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
        if ip.version == 4:
            addr_part = b"\x01" + ip.packed
        else:
            addr_part = b"\x04" + ip.packed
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
    if b" 200 " not in status_line:
        raise MTProtoTransportError(
            f"HTTP CONNECT proxy failed: {status_line.decode('latin-1', errors='replace').strip()}"
        )
    while True:
        hdr = await reader.readline()
        if hdr in (b"\r\n", b"\n", b""):
            break


class TCPAbridgedTransport:
    """Asyncio TCP Abridged transport (0xef header, 4-byte word framing)."""

    HEADER_BYTE = b"\xef"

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
        sock = self._writer.get_extra_info("socket")
        if sock is not None:
            try:
                sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            except OSError:
                pass
        self._header_sent = False

    async def close(self) -> None:
        if self._writer is None:
            return
        self._writer.close()
        try:
            await self._writer.wait_closed()
        except OSError:
            pass
        self._reader = None
        self._writer = None
        self._header_sent = False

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
            if not self._header_sent:
                self._writer.writelines((self.HEADER_BYTE, frame_header, payload))
                self._header_sent = True
            else:
                self._writer.writelines((frame_header, payload))
            await self._writer.drain()

    async def recv(self) -> bytes:
        if not self.is_connected or self._reader is None:
            raise MTProtoTransportError("Transport is not connected.")

        try:
            first_raw = await self._reader.readexactly(1)
        except asyncio.IncompleteReadError as exc:
            raise MTProtoTransportError("Connection closed while reading frame header.") from exc

        first = first_raw[0]
        if first < 127:
            words = first
        elif first == 127:
            try:
                ext = await self._reader.readexactly(3)
            except asyncio.IncompleteReadError as exc:
                raise MTProtoTransportError("Connection closed while reading extended frame length.") from exc
            words = int.from_bytes(ext, "little")
        else:
            raise MTProtoTransportError(f"Invalid abridged frame prefix: 0x{first:02x}")

        length = words * 4
        try:
            data = await self._reader.readexactly(length)
        except asyncio.IncompleteReadError as exc:
            raise MTProtoTransportError("Connection closed while reading frame payload.") from exc

        if length == 4:
            code = struct.unpack("<i", data)[0]
            if code < 0:
                raise MTProtoTransportError(f"MTProto transport error code: {code}")
        return data
