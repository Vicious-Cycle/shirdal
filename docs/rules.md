# Core Rules & Differences

> Auto-generated from `shirdal v1.1.6`.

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
6. **Testing Without a Token:** Use `MockAdapter`: push events with `ev = await adapter.push_incoming(text, chat_id=1, sender_id=10, is_outgoing=False)` (note `is_outgoing=False` for incoming messages!) and dispatch via `await bot.dispatcher.dispatch(ev, adapter)` + `await asyncio.sleep(0.05)`.
