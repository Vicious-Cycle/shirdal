from __future__ import annotations

import base64
import hashlib
import hmac
import json
import secrets
from typing import Any

try:
    import shircrypt as _shircrypt
except ImportError:
    _shircrypt: Any = None

from shirdal.engine.fsm import FSMKey, FSMStorage

_CTR_MAGIC = b"SC1"


def _derive_keys(secret: bytes | str) -> tuple[bytes, bytes]:
    raw = secret.encode("utf-8") if isinstance(secret, str) else secret
    digest = hashlib.sha256(raw).digest()
    enc_key = hashlib.sha256(digest + b":enc").digest()
    mac_key = hashlib.sha256(digest + b":mac").digest()
    return enc_key, mac_key


class SecretBox:
    """Authenticated symmetric encryption (Encrypt-then-MAC) accelerated via shircrypt CTR-256."""

    def __init__(
        self,
        secret: bytes | str,
        *,
        previous_secrets: list[str] | tuple[str, ...] = (),
    ) -> None:
        self._enc_key, self._mac_key = _derive_keys(secret)
        self._fallback_keys: list[tuple[bytes, bytes]] = [
            _derive_keys(prev) for prev in previous_secrets
        ]

    def _keystream(self, nonce: bytes, length: int, enc_key: bytes | None = None) -> bytes:
        key = self._enc_key if enc_key is None else enc_key
        out = bytearray()
        counter = 0
        while len(out) < length:
            block = hashlib.sha256(
                key + nonce + counter.to_bytes(4, "big")
            ).digest()
            out.extend(block)
            counter += 1
        return bytes(out[:length])

    def encrypt(self, plaintext: bytes) -> str:
        nonce = secrets.token_bytes(16)
        if _shircrypt is not None:
            ct = _shircrypt.ctr256_crypt(plaintext, self._enc_key, nonce)
            mac = hmac.new(self._mac_key, _CTR_MAGIC + nonce + ct, hashlib.sha256).digest()
            return base64.urlsafe_b64encode(_CTR_MAGIC + nonce + mac + ct).decode("ascii")
        stream = self._keystream(nonce, len(plaintext))
        ct = bytes(a ^ b for a, b in zip(plaintext, stream))
        mac = hmac.new(self._mac_key, nonce + ct, hashlib.sha256).digest()
        return base64.urlsafe_b64encode(nonce + mac + ct).decode("ascii")

    def decrypt(self, token: str) -> bytes:
        try:
            raw = base64.urlsafe_b64decode(token.encode("ascii"))
        except Exception as exc:
            raise ValueError("Invalid encrypted token") from exc
        keys = [(self._enc_key, self._mac_key), *self._fallback_keys]
        if raw.startswith(_CTR_MAGIC) and len(raw) >= 51:
            nonce, mac, ct = raw[3:19], raw[19:51], raw[51:]
            for enc_key, mac_key in keys:
                expected = hmac.new(mac_key, _CTR_MAGIC + nonce + ct, hashlib.sha256).digest()
                if not hmac.compare_digest(mac, expected):
                    continue
                if _shircrypt is not None:
                    return _shircrypt.ctr256_crypt(ct, enc_key, nonce)
                try:
                    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
                    d = Cipher(algorithms.AES(enc_key), modes.CTR(nonce)).decryptor()
                    return d.update(ct) + d.finalize()
                except ImportError as exc:
                    raise RuntimeError(
                        "Decrypting SC1 tokens requires shircrypt or cryptography."
                    ) from exc
            raise ValueError("Authentication failed: tampered or wrong key")
        if len(raw) < 48:
            raise ValueError("Truncated encrypted token")
        nonce, mac, ct = raw[:16], raw[16:48], raw[48:]
        for enc_key, mac_key in keys:
            expected = hmac.new(mac_key, nonce + ct, hashlib.sha256).digest()
            if not hmac.compare_digest(mac, expected):
                continue
            stream = self._keystream(nonce, len(ct), enc_key)
            return bytes(a ^ b for a, b in zip(ct, stream))
        raise ValueError("Authentication failed: tampered or wrong key")


class EncryptedStorage:
    """Transparent FSMStorage wrapper encrypting state names and data payloads."""

    def __init__(
        self,
        inner: FSMStorage,
        secret: bytes | str,
        *,
        previous_secrets: list[str] | tuple[str, ...] = (),
    ) -> None:
        import asyncio
        import weakref

        self.inner = inner
        self.box = SecretBox(secret, previous_secrets=previous_secrets)
        self._key_locks: weakref.WeakValueDictionary[tuple[int, int, int], asyncio.Lock] = weakref.WeakValueDictionary()

    def _get_lock(self, key: FSMKey) -> Any:
        import asyncio
        from shirdal.storage.base import normalize_fsm_key

        nkey = normalize_fsm_key(key)
        lock = self._key_locks.get(nkey)
        if lock is None:
            lock = asyncio.Lock()
            self._key_locks[nkey] = lock
        return lock

    async def get_state(self, key: FSMKey) -> str | None:
        raw = await self.inner.get_state(key)
        if raw is None:
            return None
        return self.box.decrypt(raw).decode("utf-8")

    async def set_state(self, key: FSMKey, state: str | None) -> None:
        lock = self._get_lock(key)
        async with lock:
            if state is None:
                await self.inner.set_state(key, None)
                return
            token = self.box.encrypt(state.encode("utf-8"))
            await self.inner.set_state(key, token)

    async def get_data(self, key: FSMKey) -> dict[str, Any]:
        payload = await self.inner.get_data(key)
        blob = payload.get("__enc__")
        if blob is None:
            return {}
        return dict(json.loads(self.box.decrypt(blob).decode("utf-8")))

    async def update_data(self, key: FSMKey, **kwargs: Any) -> dict[str, Any]:
        lock = self._get_lock(key)
        async with lock:
            current = await self.get_data(key)
            current.update(kwargs)
            encoded = json.dumps(current, ensure_ascii=False).encode("utf-8")
            token = self.box.encrypt(encoded)
            await self.inner.update_data(key, __enc__=token)
            return current

    async def clear(self, key: FSMKey) -> None:
        lock = self._get_lock(key)
        async with lock:
            await self.inner.clear(key)

    async def get_chat(self, chat_id: int) -> Any:
        fn = getattr(self.inner, "get_chat", None)
        return await fn(chat_id) if callable(fn) else None

    async def set_chat(self, chat_id: int, **kwargs: Any) -> Any:
        fn = getattr(self.inner, "set_chat", None)
        return await fn(chat_id, **kwargs) if callable(fn) else None

    async def invalidate_chat(self, chat_id: int) -> None:
        fn = getattr(self.inner, "invalidate_chat", None)
        if callable(fn):
            await fn(chat_id)

    async def aclose(self) -> None:
        aclose_fn = getattr(self.inner, "aclose", None)
        if callable(aclose_fn):
            await aclose_fn()
            return
        self.close()

    def close(self) -> None:
        close_fn = getattr(self.inner, "close", None)
        if callable(close_fn):
            close_fn()

    async def __aenter__(self) -> EncryptedStorage:
        return self

    async def __aexit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        await self.aclose()
