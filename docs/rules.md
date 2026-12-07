# Core Rules & Differences

> Auto-generated from `shirdal v1.2.1`.

## Critical Rules (Read Before Writing Any Code)

1. **Single Import:** Everything public is exported directly from `shirdal` (`from shirdal import Shirdal, Router, Context, command, regex, text, ...`).
2. **Context-First API:** Handlers receive `(ctx: Context)` (plus optional DI args). Reply with `await ctx.reply("...")` — **never** `message.answer(...)` (that is aiogram).
3. **Filter Syntax:**
   - `text` is a **Filter instance** checking if a message has non-empty text, NOT a callable function and NOT `==`-comparable. For exact text matching use `F.text == "hello"` or `regex(r"^hello$")` — **never** `text("hello")` or `text == "hello"`.
   - `command("start")` defaults to `prefix="."` (selfbot style); for Bot API `/` commands use `@bot.on_command("start")` or `command("start", prefix="/")`.
   - Combine filters with `&`, `|`, `~`: e.g. `private & command("start")`.
4. **Routing Semantics:** By default (`stop_on_match=False`), the `Dispatcher` evaluates **all** registered routers/handlers and runs every matching route. Pass `stop_on_match=True` to `Dispatcher` if you want first-match-only execution.
5. **Interactive Conversations (`ctx.ask` & FSM):**
   - `reply = await ctx.ask("Your name?", timeout=60.0)` waits for the user's next message in the same chat, passes it through middlewares (antiflood/blacklist), and temporarily releases concurrency/chat locks while waiting.
   - `FSMStrategy.USER_IN_TOPIC` isolates state by `(chat_id, user_id, topic_id)`.
6. **Operator Precedence with `F`:** Always wrap `F` comparisons in parentheses when combining with `&` or `|`: `(F.text == "a") | (F.text == "b")` — **never** `F.text == "a" | F.text == "b"` (in Python `|` binds tighter than `==`).
7. **Callbacks, `ctx.ask()`, Streaming & Chat Cache:**
   - Answer callback queries with `await ctx.answer("OK", show_alert=True)` (alias `ctx.answer_callback(...)` also exists).
   - `ctx.ask(...)` raises `asyncio.TimeoutError` on timeout.
   - `ctx.stream(...)` automatically falls back to `send_message` + `edit_message` if the adapter lacks `send_message_draft`.
   - `await ctx.get_chat()` caches in `SQLiteStorage`/`RedisStorage`/`MySQLStorage` (`MemoryStorage` is FSM-only); `CachedChat` exposes both `.id` and `.chat_id`.
   - `Shirdal(..., per_chat_lock=True, stop_on_match=True)` configures locking and routing directly.
8. **Decorators & RBAC (`@require_role`, `@policy`, `Depends`):**
   - Decorator order: `@router.on_command(...)` / `@bot.on(...)` outermost, then `@require_role(...)` / `@policy(...)`, with `Depends(...)` on handler parameters.
   - `RoleResolver` is `Callable[[Context], set[str] | list[str] | str | None]` (or awaitable); role names are compared case-insensitively (`.lower()`).
9. **Testing Without a Token (`MockAdapter`):**
   - Pass `is_outgoing=False` in `await adapter.push_incoming(text, chat_id=1, sender_id=10, is_outgoing=False)` and dispatch via `await bot.dispatcher.dispatch(ev, adapter)`.
   - For callbacks on `MockAdapter`, set both `ev.message.callback_data = "..."` and `ev.message.callback_id = "cb1"`.
   - `reply_markup` passed to `ctx.reply(..., reply_markup=kb)` is recorded at `adapter.sent_messages[-1].raw["reply_markup"]`.
