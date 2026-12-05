from __future__ import annotations

import os
import re
import subprocess
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


class TestPhase43AIDocsExecution(unittest.TestCase):
    def test_ai_docs_are_up_to_date(self) -> None:
        env = dict(os.environ)
        env["PYTHONPATH"] = str(REPO_ROOT / "src")
        proc = subprocess.run(
            [sys.executable, str(REPO_ROOT / "scripts" / "gen_ai_docs.py"), "--check"],
            cwd=str(REPO_ROOT),
            env=env,
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr or proc.stdout)

    def test_all_recipes_in_llms_full_execute_cleanly(self) -> None:
        llms_full = (REPO_ROOT / "docs" / "llms-full.txt").read_text(encoding="utf-8")
        # Extract only the Verified Runnable Recipes section
        recipes_section = llms_full.split("## Verified Runnable Recipes", 1)[1].split(
            "## Complete Auto-Generated API Reference", 1
        )[0]
        blocks = re.findall(r"```python\n(.*?)```", recipes_section, flags=re.DOTALL)
        self.assertGreaterEqual(len(blocks), 6)

        env = dict(os.environ)
        env["PYTHONPATH"] = str(REPO_ROOT / "src")
        for idx, code in enumerate(blocks, start=1):
            proc = subprocess.run(
                [sys.executable, "-c", code],
                cwd=str(REPO_ROOT),
                env=env,
                capture_output=True,
                text=True,
                timeout=15,
            )
            self.assertEqual(
                proc.returncode,
                0,
                f"Recipe #{idx} in docs/llms-full.txt failed:\n{proc.stderr}\n{proc.stdout}",
            )
