# Verified Runnable Recipes

> Every Python block on this page is extracted and executed in CI using `MockAdapter`.

## Verified Runnable Recipes (Executed in CI with MockAdapter)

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
