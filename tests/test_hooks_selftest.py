"""Run tests/hooks_selftest.sh: the hook self-test (139 cases, including the canonical router ones) against the Python hooks.

Needs bash and git (Claude Code on Windows needs Git Bash anyway). Without bash it is skipped explicitly instead of pretending to pass.
"""
from __future__ import annotations

import re
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class HooksSelftest(unittest.TestCase):
    def test_every_main_selftest_case_passes_against_the_python_hooks(self) -> None:
        bash = shutil.which("bash")
        if not bash:
            self.skipTest("bash not found: the hook self-test did not run")
        result = subprocess.run([bash, str(ROOT / "tests" / "hooks_selftest.sh")], cwd=ROOT, capture_output=True,
                                text=True, encoding="utf-8", errors="replace", timeout=600)
        out = result.stdout + result.stderr
        failed = [line for line in out.splitlines() if line.lstrip().startswith("FAIL")]
        self.assertEqual([], failed, out[-4000:])
        match = re.search(r"Passed (\d+) / Failed (\d+)", out)
        self.assertIsNotNone(match, out[-2000:])
        self.assertEqual("0", match.group(2))
        self.assertGreaterEqual(int(match.group(1)), 139)
        self.assertEqual(0, result.returncode, out[-2000:])


if __name__ == "__main__":
    unittest.main()
