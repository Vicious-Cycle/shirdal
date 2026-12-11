import asyncio
from pathlib import Path

import pytest

from shirdal.storage import YasinQLStorage


@pytest.mark.asyncio
async def test_yasinql_storage_fsm_and_persistence(tmp_path: Path) -> None:
    storage = YasinQLStorage(tmp_path / "yasin_fsm", shards=2)
    key = (1001, 42)

    assert await storage.get_state(key) is None
    assert await storage.get_data(key) == {}

    await storage.set_state(key, "awaiting_name")
    assert await storage.get_state(key) == "awaiting_name"

    data = await storage.update_data(key, name="Ali", step=1)
    assert data == {"name": "Ali", "step": 1}

    # Clear L1 cache to verify persistence in YasinQL
    storage._fsm_cache.clear()
    assert await storage.get_state(key) == "awaiting_name"
    assert await storage.get_data(key) == {"name": "Ali", "step": 1}

    await storage.clear(key)
    assert await storage.get_state(key) is None
    assert await storage.get_data(key) == {}

    await storage.aclose()


@pytest.mark.asyncio
async def test_yasinql_storage_chat_cache_and_ttl(tmp_path: Path) -> None:
    storage = YasinQLStorage(tmp_path / "yasin_chat", shards=2)

    await storage.set_chat(
        5001,
        chat_type="supergroup",
        title="Shirdal Group",
        username="shirdal_grp",
        extra={"members": 120},
        ttl=10.0,
    )
    storage._chat_cache.clear()
    chat = await storage.get_chat(5001)
    assert chat is not None
    assert chat.title == "Shirdal Group"
    assert chat.extra == {"members": 120}

    await storage.invalidate_chat(5001)
    assert await storage.get_chat(5001) is None

    await storage.set_chat(5002, title="Temp", ttl=0.05)
    await asyncio.sleep(0.08)
    assert await storage.get_chat(5002) is None

    await storage.aclose()
