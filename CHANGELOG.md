# Changelog

## [1.2.2] - 2026-12-27

### Security & Stability
- **MTProto & Native Adapter:** Fixed FakeTLS `ServerHello` truncation bypass (`< 43` bytes), fixed CDN SHA-256 verification to hash per `h_limit` sub-slice under a lock without auth export/import to CDN DCs, made `_enqueue_event()` non-blocking so `_recv_loop` never deadlocks, cancelled aborted `invoke()` futures, enforced `_resend_all()` retry cap, validated `rpc_result` & `FUTURE_SALTS_ID` bounds, added `msg_container` anti-replay checks, added `FLOOD_PREMIUM_WAIT_` handling, switched `release_gateway_lease()` to atomic Lua compare-and-delete, fixed binary Redis keys in `UpdateStreamWorker`, bounded LRU caches in `RedisPeerCache`/`_chat_info`, persisted `channel_pts`, and made `download_file()` atomic via temp file + `os.replace()`.
- **Bot API & Webhook Hardening:** Guarded `WebhookServer._worker_loop` and `_normalize_update` against malformed updates, rejected duplicate `Content-Length` and any `Transfer-Encoding` header with `400`, rejected explicit empty `secret_token=""` with `ValueError`, drained `_work_queue` on shutdown, hardened `download_media` path validation and token scrubbing, validated method names, serialized multipart `bool` as lowercase, added `voice`/`video_note`/`animation`/`sticker` to `send_media`, locked `_aiohttp_session` creation, and improved connection pool reuse safety.
- **Core, Engine, Guard & Storage Symmetry:** Added all 29 missing exports to `if TYPE_CHECKING:` for 1:1 parity with `shirdal.__all__` (114 symbols); hardened `Shirdal.serve()`, `MultiBot.stop_account()`, `PluginManager.unload_plugin()`, and `ShirdalStudio`; added `WeakValueDictionary` `_chat_locks` and amortized sweeps in `AntiFloodAdapter`/`rate_limit`; fixed `AdaptiveStreamRenderer`, `ToolRegistry.execute`, `Dispatcher` filter error routing, `WorkflowEngine` cancellation status, `LiveViewManager` expiry cleanup, `MemoryStorage` true LRU, drift-free `Scheduler`, and cyclic `Router.attach_to()`; unified `aclose()` and `__aenter__`/`__aexit__` across all storage backends, added `MySQLStorage` double-checked pool init & wider encrypted columns, `SecretBox` `previous_secrets` rotation, `deepcopy` L1 caches, and SQLite WAL `0o600` ordering.

### Docs, Packaging & Tests
- Expanded 22 core classes in `scripts/gen_ai_docs.py` (`docs/llms-full.txt`, `docs/api-reference.md`), fixed `F: MagicFilter` and `NextHandler: TypeAlias`, doubled verified executable recipes (6 → 12), added `docs/native-mtproto.md`, added `aiohttp` and `yasinql` to `[project.optional-dependencies].all`, and added `tests/test_phase47_stability_and_parity.py`.

## [1.2.1] - 2026-12-27

### Fixed
- **MTProto Layer 237 & Hardening:** Upgraded MTProto `api.tl` and `tl_stubs.pyi` to **Layer 237**, enforced 16 MiB frame limits across all transports (including `TCPIntermediatePaddedTransport` and `Obfuscated2Transport`), capped `BAD_MSG_NOTIFICATION` codes 32–35 resend loops, drained `_send_queue` on `disconnect()`, kept `ping_delay_disconnect` off the RPC rate limiter, added SHA-256 verification for CDN file chunks (`upload.fileCdnRedirect`), closed SQLite connections via `contextlib.closing`, routed `seq` through `apply_seq()`, and guarded unknown DC IDs.
- **Bot API, Adapters, Studio & Plugins:** Fixed `PluginManager.unload_plugin()` `sys.modules` leak, escaped headers/CRLF in `_encode_multipart`, added non-ASCII-safe `hmac.compare_digest` in `ShirdalStudio`, guaranteed shutdown sentinel delivery on full queues across adapters, added `pyrogram` fallbacks in `HydrogramAdapter`, and scrubbed bot tokens from error messages.
- **Engine & Storage:** Switched per-key locks in `WorkflowEngine`, `MySQLStorage`, `YasinQLStorage`, `RedisStorage`, and `EncryptedStorage` to `WeakValueDictionary` (eliminating pop races and leaks), locked `EncryptedStorage.clear()`, extracted shared `_BoundedDict` and `normalize_fsm_key()` across storage backends, replaced `asyncio.iscoroutine()` with `inspect.isawaitable()`, and deduplicated `AdaptiveRateLimiter`.
- **Exports & AI Docs:** Exported `YasinQLStorage` from top-level `shirdal`, fixed `_format_sig` quoting and `_render_class` inheritance in `scripts/gen_ai_docs.py`, and regenerated `docs/llms-full.txt`, `docs/api-reference.md`, and `docs/shirdal-llms.zip`.

## [1.2.0] - 2026-12-07

### Fixed
- **Core, Context & Router:** Added `message_thread_id` to `MessageEvent` for `FSMStrategy.USER_IN_TOPIC`, unified `send_media`/`download_media` signatures across all adapters, preserved `dispatcher`/`fsm_strategy`/`bot` in derived `Context` instances, resolved `Depends(...)` before wrapping router middlewares, hardened `Dispatcher.suspend_execution_locks()` against `CancelledError`, and cancelled pending `ask()` tasks cleanly in `Shirdal.stop()`.
- **Native MTProto & FakeTLS:** Removed invalid `seq_no=0` in `MTProtoSender._ping_loop()`, prevented double `wrap_first` in `invoke_many()`/`_resend_all()`, supported full-flight HMAC verification in `FakeTLSTransport`, converted Bot API `reply_markup` to Layer 234 TL objects, routed callback/inline/payment/reaction/join-request/member updates in `_handle_update()`, added disk-streaming & CDN decryption in `download_media()`, and added `markdown` + `<pre><code class="language-...">` parsing.
- **Bot API 10.x Alignment:** Aligned `send_widget`, `send_shared_widget`, `edit_message_widget_data`, `edit_shared_widget_data`, `answer_widget_query`, `answer_guest_query`, `answer_chat_join_request_query`, `send_chat_join_request_web_app`, and `ephemeral_message` methods with official Bot API 10.0–10.5 specs, fixed `download_media(thumbnail=True)`, added `reply_markup` to `send_media()`, normalized new update types, and ensured fatal `401`/`409` polling errors terminate `listen()`.
- **Adapters, AI, Workflow, Storage, Plugins & Studio:** Added callback/inline support and `parse_mode` forwarding to `TelethonAdapter`/`HydrogramAdapter`, released `AntiFloodAdapter` semaphore during `FloodWait` sleeps, supported Python 3.11+ `UnionType` and OpenAI `assistant(tool_calls)` memory in `ai.py`, implemented `RedisWorkflowStore.list_due_timers()` and non-blocking `SQLiteWorkflowStore`, bounded L1 caches in SQLite/MySQL storage, added plugin syntax pre-checks & middleware cleanup, and completed `_StudioCaptureAdapter` + `--token` in `ShirdalStudio`.
- **Packaging & Docs:** Validated `api.tl.marshal` cache by SHA-256 + size, removed obsolete `tl_types.py`, kept `aiohttp` in `fast-http`/`all` extras, and fixed `docs/llms.txt`.

## [1.1.4] - 2026-11-30

### Added
- **Full Bot API 9.1–10.5 Coverage (`BotAPIAdapter`):** Added typed methods for `get_me()` (`BotFullInfo` caching), `get_my_star_balance()`, `send_checklist()`, `edit_message_checklist()`, `approve_suggested_post()`, `decline_suggested_post()`, `get_managed_bot_token()`, `replace_managed_bot_token()`, `save_prepared_keyboard_button()`, `send_poll()` (Mighty Polls), `answer_guest_query()`, `send_live_photo()`, `delete_message_reaction()`, `delete_all_message_reactions()`, `answer_chat_join_request_query()`, `send_chat_join_request_web_app()`, `send_widget()`, `send_shared_widget()`, `answer_widget_query()`, `edit_message_widget_data()`, `edit_shared_widget_data()`, `get_unique_gift()`, and `delete_business_account_gift()`, plus `guest_message` update normalization.

### Removed
- Removed legacy unused `src/shirdal/mtproto/tl_types.py` (Layer 195 hand-written packers).

### Changed
- **Packaging:** Updated minimum versions of PyPI dependencies in `pyproject.toml` (including security-patched `aiomysql>=0.3.2`, `redis>=8.2.0`, `telethon>=1.46.0`, `cryptography>=50.0.2`, `uvloop>=0.23.0`, `msgspec>=0.22.0`, and dev tools) while keeping `requires-python >= 3.11` and `shircrypt>=1.1.0` unchanged.

## [1.1.3] - 2026-11-30

### Changed
- **Packaging:** Made `shircrypt` dependency conditional (`sys_platform != 'android'`) so `pip install shirdal` installs cleanly on Termux/Android without Rust build failures.

## [1.1.2] - 2026-11-30

### Added
- **Shirdal Studio:** Modular responsive `studio_ui` (`index.html`, `styles.css`, `app.js`) with Telegram-style bubbles, in-place `edit_message` / `delete_messages`, colored & disabled inline buttons, `<tg-emoji>` / `<tg-spoiler>` rendering, media attachment simulation, tap-to-reply, user message `EDIT_MESSAGE`, route search, JSON export, and `--token` auth.
- **SelfBot Simulation:** Added `SelfBot (Outgoing)` mode (`is_outgoing=True`), non-blocking async `/api/poll` for `auto_delete` timers, and Telegram validation (`MESSAGE_TOO_LONG`, `MESSAGE_NOT_MODIFIED`).

## [1.1.1] - 2026-11-29

### Fixed
- Added `cryptography>=42.0.0` to `[project.optional-dependencies].dev` so CI installs test fixtures cleanly.
- Guarded optional `cryptography` imports in `tests/test_mtproto_phase1_transports.py` and `tests/test_phase27_mtproto_crypto_auth.py` for minimal/Termux environments.

## [1.1.0] - 2026-11-29

### Changed
- **Dependencies:** Switched core MTProto cryptography dependency from `cryptography` to `shircrypt>=1.1.0` (`cryptography` remains available via `shirdal[crypto]` or `shirdal[all]`), and guarded `cryptography` imports across MTProto `transport` and `crypto`.
- **Tests:** Converted `tests/test_phase37_hardening.py` to `unittest` and fixed `PeerCache` write-skip verification against its persistent SQLite connection.

### Fixed
- **Native MTProto downloads:** added `FloodWaitError` retry handling in `download_media` and `auth.exportAuthorization` without resetting `offset`, checked `sender.is_connected` in `_file_sender`, guarded against `photo=None`/`document=None` in `_file_location` & `_media_ref`, and selected best photo size by resolution (`w * h`).
- **Native MTProto uploads & streaming:** added `FloodWaitError` retry in `_make_save_part`, automatic fallback to `inputMediaUploadedDocument` on `PHOTO_INVALID_DIMENSIONS`, and support for `total_size=None` in `send_stream`/`upload_stream`.
- **Adapter signature compatibility:** unified `send_message` and `edit_message` on `NativeMTProtoAdapter` and `TransportAdapter` to accept `disable_preview`, `silent`, `reply_markup`, and `**kwargs`.
- **Update & peer handling:** populated `deleted_ids` and `raw` in `_emit_delete`, extracted `reply_to_sender_id` when present, prevented repeated full-dialog scans in `_input_peer`, and added `skip_missed_updates` + `UpdateEvent.is_historical`.
- **Transport:** added `uvloop` fallback for `happy_eyeballs_delay` and zero-dependency SOCKS5 / HTTP CONNECT `proxy=` support in `TCPAbridgedTransport` and `NativeMTProtoAdapter`.
- **Docs:** corrected `README.md` dependency note to reflect `cryptography` requirement.

## [1.0.16] - 2026-11-27

### Fixed
- **Native MTProto peers:** users/chats outside the first 200 dialogs never received an `access_hash` and failed with `PEER_ID_INVALID`. `_input_peer` now pages through all dialogs (`_find_peer_in_dialogs`) with a 5-minute per-peer cooldown.

### Added
- `FloodWaitError.retry_after` property (alias of `.seconds`).

## [1.0.14] - 2026-11-27

### Added
- `on_command` shortcut on `Shirdal` and `Router` (defaulting to incoming `/` commands, configurable for selfbots).
- Flexible `on_message` decorator supporting both `@bot.on_message` and `@bot.on_message(filter)`.
- `shirdal.rich` submodule re-exporting Rich Messages and keyboard builders.

### Changed
- Converted `shirdal.__init__` to PEP 562 lazy exports with `TYPE_CHECKING` for faster startup.
- Made startup banner/ping probe non-blocking in `Shirdal.start()`.
- Added `happy_eyeballs_delay=0.25` and `TCP_NODELAY` in `TCPAbridgedTransport.connect()`.
- Switched `BotAPIAdapter` connection pool to thread-safe `queue.LifoQueue` and `_json_dumps` in multipart encoding.
- Indexed `Dispatcher` routes by `EventType` for faster update routing.

## [1.0.13] - 2026-11-27

### Added
- **Minimal Progressive Startup Banner:** prints `Bot is running...` immediately, followed by a clean single-item-per-line diagnostic card and an in-place live `ping:` line that refreshes every 60 seconds.

### Fixed
- **Native MTProto Bot Auth:** pass required `flags=0` to `auth.importBotAuthorization`.
- **HybridAdapter:** forward `**kwargs` (such as `reply_markup`) in `send_message` and `edit_message`.
- **Crypto Fallback:** guard `cryptography` import so `shircrypt` fallback works even when `_cffi_backend` is unavailable.

## [1.0.7] - 2026-11-26

### Fixed
- **Constructor IDs / layer mismatch:** Native MTProto now serializes every request from the official schema (`mtproto/data/api.tl`, Layer 222) via the new `shirdal.mtproto.tl_runtime`; hand-written IDs (e.g. stale `messages.sendMessage#983f9745`) are no longer used by the adapter.
- **Login:** interactive / programmatic login (`auth.sendCode`, `auth.signIn`, 2FA SRP `auth.checkPassword`, `auth.importBotAuthorization`), sign-up-required detection, persisted authorization; bundled Telegram RSA keys so new sessions can handshake.
- **DC migration:** `PHONE/USER/NETWORK_MIGRATE_X` switch DC; `FILE_MIGRATE_X` uses exported authorization on a file-DC connection.
- **Connection stability:** keepalive (`ping_delay_disconnect`) is actually started, auto-reconnect with pending-request resend, resend after `bad_server_salt` / `bad_msg_notification`, acks for every content-related message (including `rpc_result`).
- **Updates:** full parsing of `updates`, `updatesCombined`, `updateShort*`, new/edit/delete (incl. channel) messages; `getDifference` / `getChannelDifference` results are applied and `pts` state is persisted. Fixed emitting the non-existent `EventType.MESSAGE`.
- **Peer cache:** filled from every update / result; `contacts.resolveUsername` and dialogs fallback; Bot-API style ids (`-chat_id`, `-100channel_id`) so replies in groups no longer go to a user with the same id.
- **Messages & media:** real message ids returned from `send_message` / `send_media` / `send_album`; `send_media` honors `reply_to` and `parse_mode`; big-file uploads, photos vs documents, albums via `sendMultiMedia`; real `download_media`; real `get_chat`; complete `setTyping`, reactions, pin, ban/mute/kick (incl. basic groups); `invoke(method, **params)` builds real TL.


## [1.0.5] - 2026-11-26

### Added
- **Native 5-Layer MTProto 2.0 Core (`shirdal.mtproto`):**
  - `TLReader` / `TLWriter` zero-copy binary codec, `gzip_packed`, and `.tl` schema parser + `@dataclass(slots=True)` code generator (`generate_python_module`).
  - `AES-256-IGE`, MTProto 2.0 KDF, `AuthKey` packet encryption/authentication, Pollard's rho factorization, and 3-step DH `HandshakeSession`.
  - `TCPAbridgedTransport` (`asyncio`), `MTProtoSessionState` (SQLite persistence), and `MTProtoWire` (`msg_container`, `msgs_ack`, `bad_server_salt`, `rpc_result` / `rpc_error`).
  - `PeerCache` (`access_hash` persistence), `UpdateStateTracker` (`pts`/`qts`/`seq` gap detection), and parallel chunked `FileTransferManager`.
  - `NativeMTProtoAdapter` implementing `TransportAdapter` with automatic `FLOOD_WAIT` mapping.
- **Repository & Documentation Polish:** Added `docs/native-mtproto.md`, `SECURITY.md`, GitHub issue/PR templates, and upgraded `README.md` / `README.fa.md`.

## [1.0.1] - 2026-11-26

### Added
- **Zero-Dependency `BotAPIAdapter` & `WebhookServer`:** Native Keep-Alive Telegram Bot API client with optional `msgspec` acceleration, `set_webhook()` / `delete_webhook()`, and an `asyncio` HTTP/1.1 `WebhookServer` with `X-Telegram-Bot-Api-Secret-Token` verification and `/health` endpoint.
- **Colored Buttons & Custom Emoji (Bot API 9.4 / 10.3):** `ButtonStyle` (`primary`, `success`, `danger`), `icon` / `icon_custom_emoji_id`, `disabled`, `copy_text`, `web_app_url`, `reply_button()`, `reply_keyboard()` (with `force_reply`), `custom_emoji()`, `custom_emoji_entity()`, `date_time()`, and `date_time_entity()`.
- **Ephemeral Messages & Live Draft Streaming (Bot API 9.5 / 10.2–10.4):** `ctx.reply_ephemeral()`, `send_ephemeral_message()`, `edit_ephemeral_message()`, `delete_ephemeral_message()`, `send_message_draft()`, and `async with ctx.stream()` (`DraftStream`).
- **Rich Messages (Bot API 10.1–10.5):** `send_rich_message()`, `send_rich_message_draft()`, `ctx.reply_rich()`, `async with ctx.stream_rich()` (`RichDraftStream`), `edit_message(..., rich_message=...)`, and block builders (`rich_message`, `rich_heading`, `rich_paragraph`, `rich_table`, `rich_details`, `rich_blockquote`, `rich_code`, `rich_math`, `rich_buttons`, `rich_divider`, `rich_footer`, `rich_thinking`).
- **Group Tags, Private Topics & Bot Settings (Bot API 9.4–10.5):** `ctx.set_member_tag()`, `set_chat_member_tag()`, `create_forum_topic()`, and `set_my_settings()`.
- **Inline Keyboards & Callbacks:** `callback()` filter, `@bot.on_callback()`, `ctx.answer()`, and `reply_markup` support.
- **`Shirdal` Primary Client & MTProto Updates:** Renamed `SelfBot` to `Shirdal` (keeping `SelfBot = Shirdal` alias), added `--adapter botapi` to `shirdal new`, and added `bot_token` with Pyrogram fallback to `TelethonAdapter` and `HydrogramAdapter`.

## [1.0.0] - 2026-11-26

### Added
- **Core Adapter Layer:** `TransportAdapter` protocol with `MockAdapter`, `TelethonAdapter`, and `HydrogramAdapter`.
- **Context-First Engine:** `Context` (`reply`, `edit`, `send`, `reply_media`, `download`, `react`, `pin`, `ban`, `unban`, `mute`, `kick`, `get_chat`, `typing`, `auto_delete`).
- **Composable Filters:** `command`, `regex`, `state`, `outgoing`, `incoming`, `private`, `group`, `reply`, `text` with `&`, `|`, `~`.
- **Anti-Flood Guard:** `AntiFloodAdapter` with per-chat pacing, global cooldown, and automatic `FloodWaitError` recovery.
- **Hot-Reload Plugins:** `PluginManager` with `setup(bot)`/`teardown(bot)` and live file-mtime watching without disconnecting.
- **Middleware & FSM:** Onion-style `Middleware` pipeline and `StatesGroup` / `FSMStorage`.
- **Storage & Encryption:** `SQLiteStorage` (WAL + L1 cache), `RedisStorage`, `MySQLStorage`, and `EncryptedStorage` (`SecretBox`).
- **MultiBot & Scheduler:** Concurrent `MultiBot` fleet runner, `@bot.every(...)` periodic scheduler, and `@bot.on_error`.
- **Developer CLI:** `shirdal new`, `shirdal doctor`, and `shirdal run`.
