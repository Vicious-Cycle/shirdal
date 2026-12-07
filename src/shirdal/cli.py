from __future__ import annotations

import argparse
import importlib.util
import os
import runpy
import sqlite3
import sys
from collections.abc import Sequence
from pathlib import Path

_MAIN_TEMPLATE = """import os
from shirdal import Shirdal, SQLiteStorage{adapter_import}

{adapter_init}
bot = Shirdal(
    adapter,
    anti_flood=True,
    plugins_dir="plugins",
    hot_reload=True,
    storage=SQLiteStorage("shirdal.db"),
)

if __name__ == "__main__":
    bot.run()
"""

_PLUGIN_PING_TEMPLATE = """from shirdal import Context, Shirdal, command, outgoing


def setup(bot: Shirdal) -> None:
    @bot.on(command("ping", prefix=".") & outgoing)
    async def ping_cmd(ctx: Context) -> None:
        msg = await ctx.edit("⚡ Checking...")
        await msg.edit("🏓 Pong! Shirdal is alive.", auto_delete=10)
"""

_ENV_TEMPLATE = """API_ID=123456
API_HASH=your_api_hash_here
SESSION_NAME=my_account
"""


_PLUGIN_BOTAPI_TEMPLATE = """from shirdal import Context, Shirdal, button, callback, command, incoming, inline_keyboard


def setup(bot: Shirdal) -> None:
    @bot.on(incoming & command("start", prefix="/"))
    async def start_cmd(ctx: Context) -> None:
        kb = inline_keyboard([[button("Ping", "ping")]])
        await ctx.reply("Hello! Powered by Shirdal.", reply_markup=kb)

    @bot.on_callback(callback("ping"))
    async def on_ping_cb(ctx: Context) -> None:
        await ctx.answer("Pong!")
        await ctx.edit("🏓 Pong! Shirdal is alive.")
"""

_BOT_ENV_TEMPLATE = """BOT_TOKEN=123456:your_bot_token_here
"""


def _adapter_snippet(adapter: str) -> tuple[str, str]:
    if adapter == "botapi":
        return (
            ", BotAPIAdapter",
            'adapter = BotAPIAdapter(os.getenv("BOT_TOKEN", ""))',
        )
    if adapter == "telethon":
        return (
            ", TelethonAdapter",
            'adapter = TelethonAdapter(\n'
            '    os.getenv("SESSION_NAME", "my_account"),\n'
            '    int(os.getenv("API_ID", "0")),\n'
            '    os.getenv("API_HASH", ""),\n'
            ')',
        )
    if adapter == "hydrogram":
        return (
            ", HydrogramAdapter",
            'adapter = HydrogramAdapter(\n'
            '    os.getenv("SESSION_NAME", "my_account"),\n'
            '    int(os.getenv("API_ID", "0")),\n'
            '    os.getenv("API_HASH", ""),\n'
            ')',
        )
    return (", MockAdapter", "adapter = MockAdapter()")


def cmd_new(args: argparse.Namespace) -> int:
    target = Path(args.dir) / args.name
    if target.exists() and any(target.iterdir()):
        print(f"Error: directory '{target}' already exists and is not empty.", file=sys.stderr)
        return 1

    plugins_dir = target / "plugins"
    plugins_dir.mkdir(parents=True, exist_ok=True)

    adapter_import, adapter_init = _adapter_snippet(args.adapter)
    (target / "main.py").write_text(
        _MAIN_TEMPLATE.format(adapter_import=adapter_import, adapter_init=adapter_init),
        encoding="utf-8",
    )
    plugin_tpl = _PLUGIN_BOTAPI_TEMPLATE if args.adapter == "botapi" else _PLUGIN_PING_TEMPLATE
    env_tpl = _BOT_ENV_TEMPLATE if args.adapter == "botapi" else _ENV_TEMPLATE
    (plugins_dir / "ping.py").write_text(plugin_tpl, encoding="utf-8")
    (target / ".env.example").write_text(env_tpl, encoding="utf-8")
    print(f"Created shirdal project at {target}")
    return 0


def cmd_doctor(_: argparse.Namespace) -> int:
    py_ver = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    py_ok = sys.version_info >= (3, 11)
    print(f"Python: {py_ver} ({'OK' if py_ok else 'FAIL: requires >=3.11'})")
    print(f"SQLite: {sqlite3.sqlite_version} (OK)")

    optional = ("shircrypt", "uvloop", "msgspec", "telethon", "hydrogram", "redis", "cryptography")
    for pkg in optional:
        found = importlib.util.find_spec(pkg) is not None
        print(f"  - {pkg}: {'installed' if found else 'not installed'}")
    return 0 if py_ok else 1


def cmd_run(args: argparse.Namespace) -> int:
    script = Path(args.target)
    if not script.exists():
        print(f"Error: target '{script}' not found.", file=sys.stderr)
        return 1
    sys.path.insert(0, str(script.parent.resolve()))
    os.chdir(script.parent.resolve())
    runpy.run_path(str(script.name), run_name="__main__")
    return 0



def cmd_migrate_session(args: argparse.Namespace) -> int:
    from shirdal.mtproto.migrate import detect_and_migrate_session

    state = detect_and_migrate_session(args.source, args.target, source_type=args.from_type)
    print(f"Migrated session to {args.target} (DC {state.dc_id}, layer {state.layer})")
    return 0


def cmd_studio(args: argparse.Namespace) -> int:
    import asyncio
    from shirdal.engine import Dispatcher
    from shirdal.studio import ShirdalStudio

    disp = Dispatcher()
    if args.target and Path(args.target).exists():
        script = Path(args.target).resolve()
        sys.path.insert(0, str(script.parent))
        os.chdir(script.parent)
        ns = runpy.run_path(str(script.name))
        bot = ns.get("bot")
        if bot is not None and hasattr(bot, "dispatcher"):
            disp = bot.dispatcher
        elif isinstance(ns.get("dispatcher"), Dispatcher):
            disp = ns["dispatcher"]

    async def _serve() -> None:
        studio = ShirdalStudio(disp, host=args.host, port=args.port, token=args.token)
        port = await studio.start()
        print(f"Shirdal Studio running at http://{args.host}:{port}")
        try:
            await asyncio.Event().wait()
        finally:
            await studio.stop()

    try:
        asyncio.run(_serve())
    except KeyboardInterrupt:
        pass
    return 0

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="shirdal",
        description="Shirdal self-bot framework CLI",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_new = sub.add_parser("new", help="Create a new shirdal self-bot project")
    p_new.add_argument("name", help="Project directory name")
    p_new.add_argument(
        "--adapter",
        choices=("botapi", "telethon", "hydrogram", "mock"),
        default="telethon",
        help="Default MTProto adapter",
    )
    p_new.add_argument("--dir", default=".", help="Parent directory")
    p_new.set_defaults(func=cmd_new)

    p_doc = sub.add_parser("doctor", help="Check Python and optional dependencies")
    p_doc.set_defaults(func=cmd_doctor)

    p_run = sub.add_parser("run", help="Run a shirdal entry script")
    p_run.add_argument("target", nargs="?", default="main.py", help="Path to main.py")
    p_run.set_defaults(func=cmd_run)

    p_mig = sub.add_parser("migrate-session", help="Migrate Pyrogram/Kurigram or Telethon .session to Shirdal")
    p_mig.add_argument("source", help="Path to source .session SQLite file")
    p_mig.add_argument("target", help="Output Shirdal .sqlite session path")
    p_mig.add_argument(
        "--from",
        dest="from_type",
        choices=("auto", "pyrogram", "kurigram", "telethon"),
        default="auto",
        help="Source session format",
    )
    p_mig.set_defaults(func=cmd_migrate_session)

    p_studio = sub.add_parser("studio", help="Launch Shirdal Studio local dev dashboard & simulator")
    p_studio.add_argument("target", nargs="?", default=None, help="Optional path to main.py")
    p_studio.add_argument("--host", default="127.0.0.1", help="Bind host")
    p_studio.add_argument("--port", type=int, default=8765, help="Bind port")
    p_studio.add_argument("--token", default=None, help="Optional access token for Studio API")
    p_studio.set_defaults(func=cmd_studio)

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
