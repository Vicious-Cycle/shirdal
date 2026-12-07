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
}


def _clean_doc(obj: Any) -> str:
    doc = inspect.getdoc(obj) or ""
    first_line = doc.splitlines()[0].strip() if doc else ""
    return first_line


def _format_sig(obj: Any) -> str:
    try:
        sig = inspect.signature(obj)
        text = str(sig)
    except (ValueError, TypeError):
        return "(...)"
    # Normalize forward-ref quotes and ugly object reprs for determinism
    text = text.replace("'", "")
    return text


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
    lines = [f"class {name}:"]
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
        if isinstance(obj, type) and issubclass(obj, enum.Enum):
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


ANTI_HALLUCINATION = """## Critical Rules (Read Before Writing Any Code)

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
        '- **<a href="llms-full.txt" download="shirdal-llms-full.txt">Download llms-full.txt</a>** ([view](llms-full.txt)) — Single-file complete AI context (rules, CI-verified recipes, and all 113 public exports).',
        "- **[llms.txt](llms.txt)** — Compact LLM index.",
        "",
        "## Sections",
        "",
        "- **[Core Rules & Differences](rules.md)** — Key differences from aiogram / Telethon and common pitfalls.",
        "- **[Verified Recipes](recipes.md)** — End-to-end runnable examples tested in CI with `MockAdapter`.",
        "- **[API Reference](api-reference.md)** — Full auto-generated signatures for all 113 exports in `shirdal.__all__`.",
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
