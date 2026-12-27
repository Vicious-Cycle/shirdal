# Native MTProto 2.0 Guide

`NativeMTProtoAdapter` runs Telegram MTProto 2.0 directly in Python with Rust-accelerated cryptography (`shircrypt`), with no Telethon or Pyrogram dependency required.

## Install

`shircrypt` is installed automatically on supported platforms (`sys_platform != 'android'`). For maximum throughput:

```bash
pip install "shirdal[fast]"
```

## Login Modes

### Bot Token Login
```python
import os
from shirdal import NativeMTProtoAdapter, Shirdal

adapter = NativeMTProtoAdapter(
    api_id=int(os.environ["API_ID"]),
    api_hash=os.environ["API_HASH"],
    bot_token=os.environ["BOT_TOKEN"],
    session_path="bot.session",
)
bot = Shirdal(adapter=adapter)
bot.run()
```

### User Login (SelfBot / Userbot)
```python
import os
from shirdal import NativeMTProtoAdapter, SelfBot

adapter = NativeMTProtoAdapter(
    api_id=int(os.environ["API_ID"]),
    api_hash=os.environ["API_HASH"],
    phone=os.environ["PHONE"],
    code_callback=lambda: input("Code: "),
    password=lambda: input("2FA Password: "),
    session_path="user.session",
)
sb = SelfBot(adapter=adapter)
sb.run()
```

> **Chat ID format:** Channels and supergroups use standard Bot API-style `-100...` IDs when addressing peers.

## Session Encryption

Sessions are stored at `session_path` (when provided). To encrypt session files at rest, set the `SHIRDAL_SESSION_SECRET` environment variable to a non-empty secret:

```bash
export SHIRDAL_SESSION_SECRET="your-strong-secret-passphrase"
```

If an encrypted session is opened without `SHIRDAL_SESSION_SECRET` (or an explicit secret), loading raises `MTProtoCryptoError`.

You can also migrate existing Pyrogram/Kurigram or Telethon SQLite sessions using `shirdal.mtproto.migrate`:
`migrate_pyrogram_session`, `migrate_telethon_session`, or `detect_and_migrate_session`.

## Transport Modes & Fallback

Set `transport_mode` (and optional `fallback_modes`) on `NativeMTProtoAdapter`:

- `"abridged"` (default): minimal framing overhead.
- `"padded"`: padded intermediate framing.
- `"obfuscated2"`: AES-CTR obfuscated transport (supports MTProxy secrets via `mtproxy_secret`).
- `"faketls"`: `ee`-prefixed FakeTLS MTProxy framing (set `faketls_domain` or embed the domain in the `ee` secret).

```python
adapter = NativeMTProtoAdapter(
    api_id=API_ID,
    api_hash=API_HASH,
    bot_token=BOT_TOKEN,
    transport_mode="abridged",
    fallback_modes=("padded", "obfuscated2"),
)
```

## Proxies

Pass `proxy` as a URL string or dict (`socks5`, `http`, optional `username`/`password`):

```python
adapter = NativeMTProtoAdapter(
    api_id=API_ID,
    api_hash=API_HASH,
    bot_token=BOT_TOKEN,
    proxy="socks5://user:pass@127.0.0.1:1080",
)
```

## DC Migration & CDN Downloads

- **DC Migration:** `NativeMTProtoAdapter` automatically handles Telegram DC redirects during auth and RPC calls and persists the active DC in the session state.
- **CDN Downloads:** Media downloads support `upload.cdnFile` and `upload.cdnFileReuploadNeeded` transparently via `adapter.download_media(...)` / `ctx.download_media(...)`.

## Hybrid Mode (Bot API + Large Files via MTProto)

Use `HybridAdapter` to keep Bot API features (webhooks, Bot API 10.5 keyboards, draft streaming) as `primary` while routing files larger than `large_file_threshold` (default `50 MiB` = `52_428_800` bytes) through `mtproto`:

```python
from shirdal import BotAPIAdapter, HybridAdapter, NativeMTProtoAdapter, Shirdal

primary = BotAPIAdapter(BOT_TOKEN)
mtproto = NativeMTProtoAdapter(api_id=API_ID, api_hash=API_HASH, bot_token=BOT_TOKEN)
hybrid = HybridAdapter(primary=primary, mtproto=mtproto, large_file_threshold=50 * 1024 * 1024)

bot = Shirdal(adapter=hybrid)
bot.run()
```
