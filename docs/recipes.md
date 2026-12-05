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
