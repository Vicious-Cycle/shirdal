# Core Rules & Differences

> Auto-generated from `shirdal v1.2.2`.

## 5-Line Quickstart & Update Flow

```python
from shirdal import BotAPIAdapter, Context, Shirdal
bot = Shirdal(BotAPIAdapter("BOT_TOKEN"))
@bot.on_command("start")
async def start(ctx: Context) -> None: await ctx.reply("Hello from Shirdal!")
bot.run()
```

```text
Telegram (Bot API / MTProto / Webhook / MockAdapter)
  -> Adapter -> UpdateEvent
  -> Dispatcher (middlewares -> bot.use(mw) -> active ctx.ask waiters -> routers/handlers)
  -> Handler(ctx: Context, **di_deps) -> await ctx.reply(...) / adapter method
```

## Adapter Decision Matrix

| Adapter | Best For | Extra Install | Key Notes |
| :--- | :--- | :--- | :--- |
| `BotAPIAdapter` | Standard bots, webhooks, Bot API 10.5 UI & drafts | None (`[fast]` for `aiohttp`) | 50 MiB upload limit |
| `NativeMTProtoAdapter` | Userbots (`SelfBot`), >50 MiB files, full MTProto 2.0 | None (`shircrypt` bundled) | Bot token or user login; `-100...` chat IDs |
| `HybridAdapter` | Bot API UX + >50 MiB MTProto file transfers | None | `HybridAdapter(primary=..., mtproto=...)` |
| `TelethonAdapter` | Existing Telethon sessions/apps | `pip install "shirdal[telethon]"` | Wraps Telethon client |
| `HydrogramAdapter` | Existing Hydrogram sessions/apps | `pip install "shirdal[hydrogram]"` | Wraps Hydrogram client |

## Common Mistakes / Anti-Patterns (`aiogram` / Telethon -> Shirdal)

| Habit (`aiogram` / Telethon) | Shirdal Way |
| :--- | :--- |
| `await message.answer("hi")` | `await ctx.reply("hi")` |
| `from aiogram import Router, F` | `from shirdal import Router, F` |
| `text("hello")` or `text == "hello"` | `F.text == "hello"` or `regex(r"^hello$")` |
| `F.text == "a" \| F.text == "b"` | `(F.text == "a") \| (F.text == "b")` |
| `@dp.message(Command("start"))` | `@bot.on_command("start")` (default `prefix="/"`) |
| `command("start")` expecting `/` | `command("start", prefix="/")` (standalone defaults to `"."`) |
| `await callback.answer("OK")` | `await ctx.answer("OK", show_alert=True)` |
| `e.seconds` only on flood wait | `FloodWaitError` exposes both `.seconds` and `.retry_after` |

## Critical Rules & Gotchas (Read Before Writing Any Code)

1. **Single Import:** Everything public is exported directly from `shirdal` (`from shirdal import Shirdal, Router, Context, command, regex, text, ...`).
2. **Context-First API:** Handlers receive `(ctx: Context)` (plus optional DI args). Reply with `await ctx.reply("...")` — **never** `message.answer(...)` (that is aiogram).
3. **Filter Syntax & Prefixes:**
   - `text` is a **Filter instance** checking if a message has non-empty text, NOT a callable function and NOT `==`-comparable. For exact text matching use `F.text == "hello"` or `regex(r"^hello$")` — **never** `text("hello")` or `text == "hello"`.
   - `bot.on_command("start")` / `router.on_command("start")` default to `prefix="/"`, whereas standalone `command("start")` defaults to `prefix="."` (selfbot style); pass `prefix="/"` when using standalone `command()` for Bot API.
   - Combine filters with `&`, `|`, `~`: e.g. `private & command("start", prefix="/")`.
4. **Routing Semantics:** By default (`stop_on_match=False`), the `Dispatcher` evaluates **all** registered routers/handlers and runs every matching route. Pass `stop_on_match=True` to `Dispatcher` (or `Shirdal(..., stop_on_match=True)`) for first-match-only execution.
5. **Interactive Conversations (`ctx.ask` & FSM):**
   - `reply = await ctx.ask("Your name?", timeout=60.0)` waits for the user's next message in the same chat, passes it through middlewares (antiflood/blacklist), and temporarily releases concurrency/chat locks while waiting. Raises `asyncio.TimeoutError` on timeout.
   - `FSMStrategy.USER_IN_TOPIC` isolates state by `(chat_id, user_id, topic_id)`.
6. **Operator Precedence with `F`:** Always wrap `F` comparisons in parentheses when combining with `&` or `|`: `(F.text == "a") | (F.text == "b")` — **never** `F.text == "a" | F.text == "b"` (in Python `|` binds tighter than `==`).
7. **Middleware, `ButtonStyle`, `Paginator`, `WebhookServer` & `HybridAdapter` Gotchas:**
   - `bot.use(mw)` accepts `async def mw(ctx: Context, next_handler: NextHandler) -> Any`.
   - `button(..., style=...)` validates `ButtonStyle` strictly: only `"primary"`, `"success"`, `"danger"` (or `ButtonStyle.PRIMARY/SUCCESS/DANGER`); other values raise `ValueError`.
   - `Paginator(...)` defaults to Persian labels (`prev_label="◀️ قبلی"`, `next_label="بعدی ▶️"`); pass custom labels for English UIs.
   - `HybridAdapter(primary=bot_api, mtproto=mtproto, large_file_threshold=52_428_800)` takes `primary` and `mtproto` arguments (not `bot_api=`).
   - `WebhookServer` exposes `bound_port` (useful with `port=0`), serves `GET /health`, and validates `secret_token` via the Telegram secret header.
   - `NativeMTProtoAdapter` supports both bot token (`bot_token=...`) and user login (`phone=...`, `code_callback=...`, `password=...`), encrypts sessions via `SHIRDAL_SESSION_SECRET`, and uses `-100...` chat IDs for channels/supergroups.
   - `FloodWaitError` provides `.retry_after` as an alias for `.seconds`.
8. **Callbacks, Streaming & Chat Cache:**
   - Answer callback queries with `await ctx.answer("OK", show_alert=True)` (alias `ctx.answer_callback(...)` also exists).
   - `ctx.stream(...)` automatically falls back to `send_message` + `edit_message` if the adapter lacks `send_message_draft`.
   - `await ctx.get_chat()` returns `ChatRef` and caches in `SQLiteStorage`/`RedisStorage`/`MySQLStorage`/`YasinQLStorage` (`MemoryStorage` is FSM-only); `CachedChat` exposes both `.id` and `.chat_id`.
9. **Decorators & RBAC (`@require_role`, `@policy`, `Depends`):**
   - Decorator order: `@router.on_command(...)` / `@bot.on(...)` outermost, then `@require_role(...)` / `@policy(...)`, with `Depends(...)` on handler parameters.
   - `RoleResolver` is `Callable[[Context], set[str] | list[str] | str | None]` (or awaitable); role names are compared case-insensitively (`.lower()`).
10. **Testing Without a Token (`MockAdapter`):**
    - Pass `is_outgoing=False` in `await adapter.push_incoming(text, chat_id=1, sender_id=10, is_outgoing=False)` and dispatch via `await bot.dispatcher.dispatch(ev, adapter)`.
    - For callbacks on `MockAdapter`, set both `ev.message.callback_data = "..."` and `ev.message.callback_id = "cb1"`.
    - `reply_markup` passed to `ctx.reply(..., reply_markup=kb)` is recorded at `adapter.sent_messages[-1].raw["reply_markup"]`.
