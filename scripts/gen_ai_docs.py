#!/usr/bin/env python3
"""Auto-generate AI-native documentation (docs/llms-full.txt, docs/llms.txt, docs/index.md)
directly from live shirdal source exports, signatures, dataclasses, enums, and filters.

Usage:
    PYTHONPATH=src python3 scripts/gen_ai_docs.py
    PYTHONPATH=src python3 scripts/gen_ai_docs.py --check
"""

from __future__ import annotations

import argparse
import dataclasses
import enum
import inspect
import sys
import zipfile
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
SRC_ROOT = REPO_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

import shirdal  # noqa: E402
from shirdal.engine.filters import Filter  # noqa: E402

DOCS_DIR = REPO_ROOT / "docs"

# Core classes whose public methods are expanded in full stub form
EXPANDED_CLASSES = {
    "Shirdal",
    "SelfBot",
    "MultiBot",
    "Router",
    "Dispatcher",
    "Context",
    "FSMContext",
    "MemoryStorage",
    "SQLiteStorage",
    "RedisStorage",
    "MySQLStorage",
    "BotAPIAdapter",
    "MockAdapter",
    "NativeMTProtoAdapter",
    "WebhookServer",
    "Scheduler",
    "AntiFloodAdapter",
    "AntiFloodConfig",
    "DraftStream",
    "RichDraftStream",
    "HybridAdapter",
    "AdapterError",
    "FloodWaitError",
    "AdaptiveRateLimiter",
    "YasinQLStorage",
    "EncryptedStorage",
    "SecretBox",
    "TransportAdapter",
    "TelethonAdapter",
    "HydrogramAdapter",
    "LiveView",
    "LiveViewManager",
    "WorkflowEngine",
    "WorkflowContext",
    "MemoryWorkflowStore",
    "SQLiteWorkflowStore",
    "RedisWorkflowStore",
    "ToolRegistry",
    "AgentRunner",
    "ConversationMemory",
    "AdaptiveStreamRenderer",
    "MagicFilter",
    "Translator",
    "PluginManager",
    "ShirdalStudio",
    "FSMStorage",
}


def _clean_doc(obj: Any) -> str:
    doc = inspect.getdoc(obj) or ""
    first_line = doc.splitlines()[0].strip() if doc else ""
    return first_line


def _format_default(value: Any) -> str:
    if isinstance(value, enum.Enum):
        return f"{type(value).__name__}.{value.name}"
    if isinstance(value, type):
        return value.__name__
    return repr(value)


def _format_annotation(ann: Any) -> str:
    if isinstance(ann, str):
        return ann
    text = inspect.formatannotation(ann)
    return text.replace("'", "")


def _format_sig(obj: Any) -> str:
    try:
        sig = inspect.signature(obj)
    except (ValueError, TypeError):
        return "(...)"
    parts: list[str] = []
    inserted_star = False
    for param in sig.parameters.values():
        if param.kind is inspect.Parameter.KEYWORD_ONLY and not inserted_star:
            parts.append("*")
            inserted_star = True
        elif param.kind is inspect.Parameter.VAR_POSITIONAL:
            inserted_star = True
        prefix = ""
        if param.kind is inspect.Parameter.VAR_POSITIONAL:
            prefix = "*"
        elif param.kind is inspect.Parameter.VAR_KEYWORD:
            prefix = "**"
        item = f"{prefix}{param.name}"
        if param.annotation is not inspect.Parameter.empty:
            item += f": {_format_annotation(param.annotation)}"
        if param.default is not inspect.Parameter.empty:
            item += f" = {_format_default(param.default)}"
        parts.append(item)
    ret = ""
    if sig.return_annotation is not inspect.Signature.empty:
        ret = f" -> {_format_annotation(sig.return_annotation)}"
    return f"({', '.join(parts)}){ret}"


def _render_enum(name: str, cls: type[enum.Enum]) -> list[str]:
    lines = [f"class {name}(Enum):"]
    for member in cls:
        lines.append(f"    {member.name} = {member.value!r}")
    return lines


def _render_dataclass(name: str, cls: type[Any]) -> list[str]:
    lines = [f"@dataclass\nclass {name}:"]
    for f in dataclasses.fields(cls):
        type_str = str(f.type).replace("'", "")
        if f.default is not dataclasses.MISSING:
            lines.append(f"    {f.name}: {type_str} = {f.default!r}")
        elif f.default_factory is not dataclasses.MISSING:
            lines.append(f"    {f.name}: {type_str} = <factory>")
        else:
            lines.append(f"    {f.name}: {type_str}")
    return lines


def _render_class(name: str, cls: type[Any]) -> list[str]:
    doc = _clean_doc(cls)
    bases = [b.__name__ for b in cls.__bases__ if b is not object]
    header = f"class {name}({', '.join(bases)}):" if bases else f"class {name}:"
    lines = [header]
    if doc:
        lines.append(f'    """{doc}"""')
    try:
        init_sig = _format_sig(cls.__init__)
        lines.append(f"    def __init__{init_sig}: ...")
    except Exception:
        pass
    if name == "Context":
        lines.extend([
            "    message: MessageEvent",
            "    adapter: TransportAdapter",
            "    state: FSMContext",
            "    bot: Shirdal | None",
            "    command: str | None",
            "    args: list[str]",
            "    arg_str: str",
            "    match: re.Match[str] | None",
        ])

    if name not in EXPANDED_CLASSES:
        return lines

    for attr_name, member in cls.__dict__.items():
        if attr_name.startswith("_"):
            continue
        if isinstance(member, property):
            lines.append(f"    @property\n    def {attr_name}(self) -> Any: ...")
            continue
        if isinstance(member, (staticmethod, classmethod)):
            fn = member.__func__
            prefix = "async def" if inspect.iscoroutinefunction(fn) else "def"
            dec = "@staticmethod" if isinstance(member, staticmethod) else "@classmethod"
            lines.append(f"    {dec}\n    {prefix} {attr_name}{_format_sig(fn)}: ...")
            continue
        if callable(member):
            prefix = "async def" if inspect.iscoroutinefunction(member) else "def"
            lines.append(f"    {prefix} {attr_name}{_format_sig(member)}: ...")
    return lines


def _render_api_stubs() -> str:
    enums: list[str] = []
    dclasses: list[str] = []
    classes: list[str] = []
    functions: list[str] = []
    filters: list[str] = []
    constants: list[str] = []

    for name in shirdal.__all__:
        obj = getattr(shirdal, name)
        if name == "NextHandler":
            constants.append("NextHandler: TypeAlias = Callable[['Context'], Awaitable[Any]]")
        elif name == "F":
            doc = _clean_doc(obj)
            filters.append(f"{name}: MagicFilter  # {doc}" if doc else f"{name}: MagicFilter")
        elif isinstance(obj, type) and issubclass(obj, enum.Enum):
            enums.extend(_render_enum(name, obj))
            enums.append("")
        elif isinstance(obj, type) and dataclasses.is_dataclass(obj):
            dclasses.extend(_render_dataclass(name, obj))
            dclasses.append("")
        elif isinstance(obj, type):
            classes.extend(_render_class(name, obj))
            classes.append("")
        elif isinstance(obj, Filter):
            doc = _clean_doc(obj)
            filters.append(f"{name}: Filter  # {doc}" if doc else f"{name}: Filter")
        elif callable(obj):
            prefix = "async def" if inspect.iscoroutinefunction(obj) else "def"
            doc = _clean_doc(obj)
            suffix = f"  # {doc}" if doc else ""
            functions.append(f"{prefix} {name}{_format_sig(obj)}: ...{suffix}")
        else:
            constants.append(f"{name} = {obj!r}")

    sections = [
        "### Core Classes & Methods\n```python\n" + "\n".join(classes).strip() + "\n```",
        "### Dataclasses & Events\n```python\n" + "\n".join(dclasses).strip() + "\n```",
        "### Enums\n```python\n" + "\n".join(enums).strip() + "\n```",
        "### Pre-built Filters (combine with `&`, `|`, `~`)\n```python\n" + "\n".join(filters).strip() + "\n```",
        "### Public Functions & Helpers\n```python\n" + "\n".join(functions).strip() + "\n```",
    ]
    if constants:
        sections.append("### Constants\n```python\n" + "\n".join(constants).strip() + "\n```")
    return "\n\n".join(sections)


ANTI_HALLUCINATION = r"""## 5-Line Quickstart & Update Flow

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
"""

RECIPES = r"""## Verified Runnable Recipes (Executed in CI with MockAdapter)

### 1. Command & Regex Bot
```python
import asyncio
from shirdal import Shirdal, MockAdapter, Context, F, command, regex

async def main() -> None:
    adapter = MockAdapter()
    bot = Shirdal(adapter=adapter)

    @bot.on_command("start")
    async def on_start(ctx: Context) -> None:
        await ctx.reply(f"Welcome! Args: {ctx.args}")

    @bot.on(F.text == "ping")
    async def on_ping(ctx: Context) -> None:
        await ctx.reply("pong")

    @bot.on(regex(r"^hi\s+(\w+)$"))
    async def on_hi(ctx: Context) -> None:
        assert ctx.match is not None
        await ctx.reply(f"Hello {ctx.match.group(1)}")

    for msg in ("/start alpha", "ping", "hi world"):
        ev = await adapter.push_incoming(msg, chat_id=1, sender_id=10, is_outgoing=False)
        await bot.dispatcher.dispatch(ev, adapter)
    await asyncio.sleep(0.05)
    assert [m.text for m in adapter.sent_messages] == ["Welcome! Args: ['alpha']", "pong", "Hello world"]

asyncio.run(main())
```

### 2. Multi-Step FSM + `ctx.ask()` + Inline Keyboard
```python
import asyncio
from shirdal import (
    Shirdal, MockAdapter, Context, StatesGroup, State, EventType,
    F, button, inline_keyboard,
)

class OrderForm(StatesGroup):
    waiting_qty = State()

async def main() -> None:
    adapter = MockAdapter()
    bot = Shirdal(adapter=adapter)

    @bot.on_command("order")
    async def start_order(ctx: Context) -> None:
        await ctx.state.set(OrderForm.waiting_qty)
        ans = await ctx.ask("How many?", timeout=5.0)
        await ctx.state.update(qty=ans.text)
        kb = inline_keyboard([[button("Confirm", callback_data="confirm")]])
        await ctx.reply(f"Confirm qty={ans.text}?", reply_markup=kb)

    @bot.on_callback(F.callback_data == "confirm")
    async def confirm_order(ctx: Context) -> None:
        data = await ctx.state.data()
        await ctx.state.clear()
        await ctx.reply(f"Ordered {data.get('qty')}!")

    ev1 = await adapter.push_incoming("/order", chat_id=2, sender_id=20, is_outgoing=False)
    await bot.dispatcher.dispatch(ev1, adapter)
    await asyncio.sleep(0.02)

    ev2 = await adapter.push_incoming("3", chat_id=2, sender_id=20, is_outgoing=False)
    await bot.dispatcher.dispatch(ev2, adapter)
    await asyncio.sleep(0.02)

    ev3 = await adapter.push_incoming("confirm", chat_id=2, sender_id=20, is_outgoing=False, event_type=EventType.CALLBACK_QUERY)
    assert ev3.message is not None
    ev3.message.callback_data = "confirm"
    await bot.dispatcher.dispatch(ev3, adapter)
    await asyncio.sleep(0.05)
    assert adapter.sent_messages[-1].text == "Ordered 3!"

asyncio.run(main())
```

### 3. Router + Middleware + AntiFloodAdapter
```python
import asyncio
from typing import Any
from shirdal import Shirdal, Router, MockAdapter, Context, AntiFloodAdapter, AntiFloodConfig

async def main() -> None:
    raw_adapter = MockAdapter()
    adapter = AntiFloodAdapter(raw_adapter, AntiFloodConfig(per_chat_interval=0.05))
    bot = Shirdal(adapter=adapter)

    async def guard_mw(ctx: Context, next_handler: Any) -> Any:
        if ctx.sender_id == 999:
            return None  # blocked user
        return await next_handler(ctx)

    bot.use(guard_mw)
    admin = Router("admin")

    @admin.on_command("ping")
    async def ping_cmd(ctx: Context) -> None:
        await ctx.reply("admin-pong")

    bot.include_router(admin)
    ev = await raw_adapter.push_incoming("/ping", chat_id=3, sender_id=30, is_outgoing=False)
    await bot.dispatcher.dispatch(ev, adapter)
    await asyncio.sleep(0.05)
    assert raw_adapter.sent_messages[-1].text == "admin-pong"

asyncio.run(main())
```

### 4. Scheduler (`bot.every`) & Media Sending (`ctx.reply_media`)
```python
import asyncio
from shirdal import Shirdal, MockAdapter, Context

async def main() -> None:
    adapter = MockAdapter()
    bot = Shirdal(adapter=adapter)
    ticks = 0

    @bot.every(seconds=0.02, run_immediately=True)
    async def heartbeat(b: Shirdal) -> None:
        nonlocal ticks
        ticks += 1

    @bot.on_command("doc")
    async def send_doc(ctx: Context) -> None:
        await ctx.reply_media(b"PDF_BYTES", caption="report.pdf")

    bot.scheduler.start()
    ev = await adapter.push_incoming("/doc", chat_id=4, sender_id=40, is_outgoing=False)
    await bot.dispatcher.dispatch(ev, adapter)
    await asyncio.sleep(0.05)
    await bot.scheduler.stop()
    assert ticks >= 1
    assert adapter.sent_media[-1][2] == "report.pdf"

asyncio.run(main())
```

### 5. Typed Events (`PRE_CHECKOUT_QUERY`, `MESSAGE_REACTION`, `CHAT_JOIN_REQUEST`)
```python
import asyncio
from shirdal import Shirdal, MockAdapter, Context, EventType

async def main() -> None:
    adapter = MockAdapter()
    bot = Shirdal(adapter=adapter)
    seen: list[str] = []

    @bot.on(event_type=EventType.PRE_CHECKOUT_QUERY)
    async def on_checkout(ctx: Context) -> None:
        seen.append(f"checkout:{ctx.text}")

    @bot.on(event_type=EventType.MESSAGE_REACTION)
    async def on_react(ctx: Context) -> None:
        seen.append("reaction")

    @bot.on(event_type=EventType.CHAT_JOIN_REQUEST)
    async def on_join(ctx: Context) -> None:
        seen.append("join")

    for ev_type, txt in (
        (EventType.PRE_CHECKOUT_QUERY, "sku_99"),
        (EventType.MESSAGE_REACTION, ""),
        (EventType.CHAT_JOIN_REQUEST, ""),
    ):
        ev = await adapter.push_incoming(txt, chat_id=5, sender_id=50, is_outgoing=False, event_type=ev_type)
        await bot.dispatcher.dispatch(ev, adapter)
    await asyncio.sleep(0.05)
    assert seen == ["checkout:sku_99", "reaction", "join"]

asyncio.run(main())
```

### 6. `SelfBot` (MTProto Userbot Style with `.` Prefix)
```python
import asyncio
from shirdal import SelfBot, MockAdapter, Context

async def main() -> None:
    adapter = MockAdapter()
    sb = SelfBot(adapter=adapter)

    @sb.on_command("alive", prefix=".")
    async def alive(ctx: Context) -> None:
        await ctx.reply("selfbot-ok")

    ev = await adapter.push_incoming(".alive", chat_id=6, sender_id=60, is_outgoing=False)
    await sb.dispatcher.dispatch(ev, adapter)
    await asyncio.sleep(0.05)
    assert adapter.sent_messages[-1].text == "selfbot-ok"

asyncio.run(main())
```

### 7. Middleware + DI (`Depends`) + RBAC (`@require_role`)
```python
import asyncio
from shirdal import Shirdal, MockAdapter, Context, Depends, NextHandler, require_role

async def main() -> None:
    adapter = MockAdapter()
    bot = Shirdal(adapter=adapter)
    roles = {100: {"admin"}}

    async def trace_mw(ctx: Context, next_handler: NextHandler) -> object:
        return await next_handler(ctx)

    def get_tenant(ctx: Context) -> str:
        return f"chat-{ctx.chat_id}"

    def resolve_roles(ctx: Context) -> set[str]:
        return roles.get(ctx.sender_id or 0, set())

    bot.use(trace_mw)

    @bot.on_command("ban")
    @require_role("admin", resolver=resolve_roles, denied_text="Denied")
    async def ban_cmd(ctx: Context, tenant: str = Depends(get_tenant)) -> None:
        await ctx.reply(f"banned in {tenant}")

    for uid in (100, 200):
        ev = await adapter.push_incoming("/ban", chat_id=7, sender_id=uid, is_outgoing=False)
        await bot.dispatcher.dispatch(ev, adapter)
    await asyncio.sleep(0.05)
    assert [m.text for m in adapter.sent_messages] == ["banned in chat-7", "Denied"]

asyncio.run(main())
```

### 8. Storage + FSM + Topic Isolation (`SQLiteStorage` + `FSMStrategy.USER_IN_TOPIC`)
```python
import asyncio
import tempfile
from pathlib import Path
from shirdal import Shirdal, MockAdapter, Context, SQLiteStorage, FSMStrategy, StatesGroup, State

class SupportFlow(StatesGroup):
    waiting_note = State()

async def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        async with SQLiteStorage(Path(tmp) / "fsm.db") as storage:
            adapter = MockAdapter()
            bot = Shirdal(adapter=adapter, storage=storage, fsm_strategy=FSMStrategy.USER_IN_TOPIC)

            @bot.on_command("note")
            async def start_note(ctx: Context) -> None:
                await ctx.state.set(SupportFlow.waiting_note)
                await ctx.state.update(topic=ctx.message.message_thread_id)
                await ctx.reply(f"state={await ctx.state.get()}")

            ev = await adapter.push_incoming("/note", chat_id=8, sender_id=80, is_outgoing=False)
            assert ev.message is not None
            ev.message.message_thread_id = 42
            await bot.dispatcher.dispatch(ev, adapter)
            await asyncio.sleep(0.05)
            assert adapter.sent_messages[-1].text == f"state={SupportFlow.waiting_note}"

asyncio.run(main())
```

### 9. LiveView & Declarative UI (`Screen`, `Row`, `Btn`, `LinkBtn`, `Paginator`)
```python
import asyncio
from shirdal import (
    Shirdal, MockAdapter, Context, LiveView, LiveViewManager,
    Screen, Row, Btn, LinkBtn, Paginator,
)

class CatalogView(LiveView):
    def __init__(self) -> None:
        super().__init__()
        self.page = 1

    def render(self) -> Screen:
        async def go_page(ctx: Context, target: int) -> None:
            self.page = target
            await self.rerender(ctx)

        return Screen(
            text=f"Page {self.page}",
            rows=[
                Row(Btn("Refresh", on_click=lambda ctx: self.rerender(ctx), style="primary"),
                    LinkBtn("Docs", url="https://vicious-cycle.github.io/shirdal/")),
                Paginator(total_items=15, page=self.page, per_page=5, on_page=lambda p: (lambda c: go_page(c, p)),
                          prev_label="Prev", next_label="Next"),
            ],
        )

async def main() -> None:
    adapter = MockAdapter()
    bot = Shirdal(adapter=adapter)
    views = LiveViewManager()
    views.mount(bot.dispatcher)

    @bot.on_command("catalog")
    async def catalog(ctx: Context) -> None:
        await views.send(ctx, CatalogView())

    ev = await adapter.push_incoming("/catalog", chat_id=9, sender_id=90, is_outgoing=False)
    await bot.dispatcher.dispatch(ev, adapter)
    await asyncio.sleep(0.05)
    assert adapter.sent_messages[-1].text == "Page 1"

asyncio.run(main())
```

### 10. Durable Workflows (`WorkflowEngine`, `MemoryWorkflowStore`, `wf.ask`)
```python
import asyncio
from shirdal import Shirdal, MockAdapter, Context, WorkflowEngine, WorkflowContext, MemoryWorkflowStore

async def main() -> None:
    adapter = MockAdapter()
    bot = Shirdal(adapter=adapter)
    engine = WorkflowEngine(MemoryWorkflowStore())
    engine.mount(bot.dispatcher)

    @engine.workflow("onboard")
    async def onboard(wf: WorkflowContext) -> None:
        name = await wf.ask("Your name?")
        await wf.send(f"Welcome {name}!")

    @bot.on_command("join")
    async def join(ctx: Context) -> None:
        await engine.start("onboard", ctx.chat_id, ctx.sender_id or 0, adapter)

    ev1 = await adapter.push_incoming("/join", chat_id=10, sender_id=100, is_outgoing=False)
    await bot.dispatcher.dispatch(ev1, adapter)
    await asyncio.sleep(0.02)

    ev2 = await adapter.push_incoming("Aria", chat_id=10, sender_id=100, is_outgoing=False)
    await bot.dispatcher.dispatch(ev2, adapter)
    await asyncio.sleep(0.05)
    assert adapter.sent_messages[-1].text == "Welcome Aria!"

asyncio.run(main())
```

### 11. MultiBot Orchestration (`MultiBot`)
```python
import asyncio
from shirdal import MultiBot, MockAdapter, Context

async def main() -> None:
    mb = MultiBot(use_uvloop=False)
    a1, a2 = MockAdapter(), MockAdapter()
    b1 = mb.add_adapter("alpha", a1)
    b2 = mb.add_adapter("beta", a2)

    @mb.on()
    async def echo(ctx: Context) -> None:
        await ctx.reply(f"ack:{ctx.text}")

    ev1 = await a1.push_incoming("hi", chat_id=11, sender_id=110, is_outgoing=False)
    ev2 = await a2.push_incoming("yo", chat_id=12, sender_id=120, is_outgoing=False)
    await b1.dispatcher.dispatch(ev1, a1)
    await b2.dispatcher.dispatch(ev2, a2)
    await asyncio.sleep(0.05)
    assert a1.sent_messages[-1].text == "ack:hi"
    assert a2.sent_messages[-1].text == "ack:yo"

asyncio.run(main())
```

### 12. Testing Pattern with `MockAdapter` (Command + Callback + `queue_flood_wait`)
```python
import asyncio
from shirdal import Shirdal, MockAdapter, Context, EventType, F, FloodWaitError

async def main() -> None:
    adapter = MockAdapter()
    bot = Shirdal(adapter=adapter)

    @bot.on_command("ping")
    async def ping(ctx: Context) -> None:
        await ctx.reply("pong")

    @bot.on_callback(F.callback_data == "ok")
    async def on_ok(ctx: Context) -> None:
        await ctx.answer("Done", show_alert=True)

    ev_cmd = await adapter.push_incoming("/ping", chat_id=13, sender_id=130, is_outgoing=False)
    await bot.dispatcher.dispatch(ev_cmd, adapter)

    ev_cb = await adapter.push_incoming("ok", chat_id=13, sender_id=130, is_outgoing=False, event_type=EventType.CALLBACK_QUERY)
    assert ev_cb.message is not None
    ev_cb.message.callback_data = "ok"
    ev_cb.message.callback_id = "cb1"
    await bot.dispatcher.dispatch(ev_cb, adapter)
    await asyncio.sleep(0.05)
    assert adapter.sent_messages[-1].text == "pong"

    adapter.queue_flood_wait(2.5)
    try:
        await adapter.send_message(13, "rate-limited")
    except FloodWaitError as exc:
        assert exc.seconds == 2.5 and exc.retry_after == 2.5

asyncio.run(main())
```
"""


def build_llms_full() -> str:
    return "\n".join([
        f"# shirdal v{shirdal.__version__} — Auto-Generated AI Context",
        "",
        f"> Auto-generated from live source (`shirdal.__all__`, {len(shirdal.__all__)} exports). Do not edit manually.",
        "",
        ANTI_HALLUCINATION.strip(),
        "",
        RECIPES.strip(),
        "",
        "## Complete Auto-Generated API Reference",
        "",
        _render_api_stubs().strip(),
        "",
    ])


def build_llms_txt() -> str:
    n_exports = len(shirdal.__all__)
    base = "https://vicious-cycle.github.io/shirdal"
    return "\n".join([
        f"# shirdal v{shirdal.__version__}",
        "",
        "> Fast, transport-agnostic, context-first Python framework for Telegram Bot API 10.5 and native MTProto 2.0.",
        "",
        "Shirdal lets you write Telegram handlers once and run them on `BotAPIAdapter`, `NativeMTProtoAdapter`, or both simultaneously via `HybridAdapter` (auto-routing >50 MiB uploads through MTProto), accelerated by `shircrypt` (Rust crypto).",
        "",
        "## AI Context & Documentation",
        f"- [Full AI Context & API Stubs]({base}/llms-full.txt): Single-file complete reference with rules, CI-verified recipes, and all {n_exports} public exports.",
        f"- [Core Rules & Differences]({base}/rules.md): Key differences from aiogram and Telethon, filter precedence, and anti-hallucination rules.",
        f"- [Verified Runnable Recipes]({base}/recipes.md): End-to-end async examples tested in CI with `MockAdapter`.",
        f"- [API Reference]({base}/api-reference.md): Full auto-generated signatures for all {n_exports} exports in `shirdal.__all__`.",
        "",
        "## Key Facts",
        "- Install: `pip install shirdal` (Python >=3.11)",
        "- Single top-level import: `from shirdal import Shirdal, Router, Context, F, ...`",
        "- Handler signature: `async def handler(ctx: Context) -> None`",
        "- Reply helper: `await ctx.reply(...)` (never `message.answer(...)`)",
        "- Offline testing: `MockAdapter` + `await bot.dispatcher.dispatch(ev, adapter)`",
        "",
        "## Optional",
        "- [GitHub Repository](https://github.com/Vicious-Cycle/shirdal): Source code, examples, and issue tracker.",
        "- [PyPI Package](https://pypi.org/project/shirdal/): Official releases and wheel distributions.",
        "- [shircrypt Benchmarks](https://github.com/Vicious-Cycle/shircrypt): Rust MTProto 2.0 cryptography extension.",
        "",
    ])


def build_index_md() -> str:
    return "\n".join([
        f"# shirdal v{shirdal.__version__}",
        "",
        "Fast, transport-agnostic, context-first Python framework for **Telegram Bot API 10.5** and **native MTProto 2.0**.",
        "",
        "## Quick Install",
        "",
        "```bash",
        "pip install shirdal",
        "```",
        "",
        "## AI-Ready Documentation (Auto-Generated)",
        "",
        f'- **<a href="llms-full.txt" download="shirdal-llms-full.txt">Download llms-full.txt</a>** ([view](llms-full.txt)) — Single-file complete AI context (rules, CI-verified recipes, and all {len(shirdal.__all__)} public exports).',
        "- **[llms.txt](llms.txt)** — Compact LLM index.",
        "",
        "## Sections",
        "",
        "- **[Core Rules & Differences](rules.md)** — Key differences from aiogram / Telethon and common pitfalls.",
        "- **[Verified Recipes](recipes.md)** — End-to-end runnable examples tested in CI with `MockAdapter`.",
        f"- **[API Reference](api-reference.md)** — Full auto-generated signatures for all {len(shirdal.__all__)} exports in `shirdal.__all__`.",
        "",
    ])


def build_rules_md() -> str:
    return "\n".join([
        "# Core Rules & Differences",
        "",
        f"> Auto-generated from `shirdal v{shirdal.__version__}`.",
        "",
        ANTI_HALLUCINATION.strip(),
        "",
    ])


def build_recipes_md() -> str:
    return "\n".join([
        "# Verified Runnable Recipes",
        "",
        "> Every Python block on this page is extracted and executed in CI using `MockAdapter`.",
        "",
        RECIPES.strip(),
        "",
    ])


def build_api_reference_md() -> str:
    return "\n".join([
        "# API Reference",
        "",
        f"> Auto-generated from `shirdal.__all__` ({len(shirdal.__all__)} public exports).",
        "",
        _render_api_stubs().strip(),
        "",
    ])


def build_llms_zip_bytes(llms_full_text: str) -> bytes:
    import io

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        info = zipfile.ZipInfo("llms-full.txt", date_time=(2026, 1, 1, 0, 0, 0))
        zf.writestr(info, llms_full_text.encode("utf-8"))
    return buf.getvalue()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="Verify all exports and version are present.")
    parser.add_argument("--strict", action="store_true", help="Require byte-for-byte match (Python 3.11).")
    args = parser.parse_args()

    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    llms_full_text = build_llms_full()
    llms_txt = build_llms_txt()
    targets: dict[Path, str | bytes] = {
        REPO_ROOT / "llms.txt": llms_txt,
        DOCS_DIR / "llms-full.txt": llms_full_text,
        DOCS_DIR / "llms.txt": llms_txt,
        DOCS_DIR / "index.md": build_index_md(),
        DOCS_DIR / "rules.md": build_rules_md(),
        DOCS_DIR / "recipes.md": build_recipes_md(),
        DOCS_DIR / "api-reference.md": build_api_reference_md(),
        DOCS_DIR / "shirdal-llms.zip": build_llms_zip_bytes(llms_full_text),
    }

    if args.strict:
        stale = []
        for p, expected in targets.items():
            if not p.exists():
                stale.append(str(p.relative_to(REPO_ROOT)))
            elif isinstance(expected, bytes):
                if p.read_bytes() != expected:
                    stale.append(str(p.relative_to(REPO_ROOT)))
            elif p.read_text(encoding="utf-8") != expected:
                stale.append(str(p.relative_to(REPO_ROOT)))
        if stale:
            print("Strict doc check failed (out of date):", ", ".join(stale), file=sys.stderr)
            return 1
        print("Strict doc check passed.")
        return 0

    if args.check:
        missing_files = [
            str(p.relative_to(REPO_ROOT))
            for p in targets
            if not p.exists() or p.stat().st_size == 0
        ]
        if missing_files:
            print("Missing auto-generated docs:", ", ".join(missing_files), file=sys.stderr)
            return 1
        llms_text = (DOCS_DIR / "llms-full.txt").read_text(encoding="utf-8")
        missing_exports = [name for name in shirdal.__all__ if name not in llms_text]
        if missing_exports:
            print("Exports missing from llms-full.txt:", ", ".join(missing_exports), file=sys.stderr)
            return 1
        if f"v{shirdal.__version__}" not in llms_text:
            print("Version mismatch in llms-full.txt", file=sys.stderr)
            return 1
        print("Auto-generated docs are up to date.")
        return 0

    for path, content in targets.items():
        if isinstance(content, bytes):
            path.write_bytes(content)
            print(f"Generated {path.relative_to(REPO_ROOT)} ({len(content)} bytes)")
        else:
            path.write_text(content, encoding="utf-8")
            print(f"Generated {path.relative_to(REPO_ROOT)} ({len(content.encode('utf-8'))} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
