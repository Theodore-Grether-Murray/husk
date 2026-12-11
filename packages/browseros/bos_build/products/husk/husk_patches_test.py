#!/usr/bin/env python3
"""Husk patches run after BrowserOS's patches, for Husk builds only."""

import subprocess
import tempfile
import unittest
from pathlib import Path

from bos_build.core.planner import Switches, plan
from bos_build.products.husk.husk_patches import apply_husk_series, read_husk_series


class HuskPlanTest(unittest.TestCase):
    def test_husk_patches_follow_browseros_patches(self):
        for preset in ("release", "debug"):
            with self.subTest(preset=preset):
                steps = plan(
                    Switches(preset=preset, product="husk", sign=False, upload=False),
                    "arm64",
                    "macos",
                )
                self.assertEqual(steps[steps.index("patches") + 1], "husk_patches")

    def test_other_products_have_no_husk_step(self):
        for product in ("browseros", "browserclaw"):
            steps = plan(Switches(preset="release", product=product), "arm64", "macos")
            self.assertNotIn("husk_patches", steps)


class HuskSeriesTest(unittest.TestCase):
    def _repo(self, tmp: Path) -> Path:
        src = tmp / "src"
        src.mkdir()
        (src / "a.txt").write_text("one\ntwo\nthree\n")
        for cmd in (["init", "-q"], ["add", "."], ["-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "base"]):
            subprocess.run(["git", *cmd], cwd=src, check=True)
        return src

    def _series(self, tmp: Path, patches: dict[str, str]) -> Path:
        d = tmp / "husk"
        d.mkdir()
        (d / "series").write_text("# comment\n" + "\n".join(patches) + "\n")
        for name, body in patches.items():
            (d / name).write_text(body)
        return d

    def test_reads_series_in_order_skipping_comments(self):
        with tempfile.TemporaryDirectory() as t:
            d = self._series(Path(t), {"0002-b.patch": "", "0001-a.patch": ""})
            self.assertEqual([p.name for p in read_husk_series(d)], ["0002-b.patch", "0001-a.patch"])

    def test_applies_patch_and_fails_loudly_on_mismatch(self):
        good = "--- a/a.txt\n+++ b/a.txt\n@@ -1,3 +1,3 @@\n one\n-two\n+TWO\n three\n"
        bad = "--- a/a.txt\n+++ b/a.txt\n@@ -1,3 +1,3 @@\n one\n-nope\n+X\n three\n"
        with tempfile.TemporaryDirectory() as t:
            tmp = Path(t)
            src = self._repo(tmp)
            apply_husk_series(self._series(tmp, {"0001-good.patch": good}), src)
            self.assertEqual((src / "a.txt").read_text(), "one\nTWO\nthree\n")
        with tempfile.TemporaryDirectory() as t:
            tmp = Path(t)
            src = self._repo(tmp)
            with self.assertRaisesRegex(RuntimeError, "0001-bad.patch"):
                apply_husk_series(self._series(tmp, {"0001-bad.patch": bad}), src)

    def test_relative_series_dir_still_applies(self):
        import os

        good = "--- a/a.txt\n+++ b/a.txt\n@@ -1,3 +1,3 @@\n one\n-two\n+TWO\n three\n"
        with tempfile.TemporaryDirectory() as t:
            tmp = Path(t)
            src = self._repo(tmp)
            self._series(tmp, {"0001-good.patch": good})
            old = os.getcwd()
            os.chdir(tmp)
            try:
                apply_husk_series(Path("husk"), src)
            finally:
                os.chdir(old)
            self.assertEqual((src / "a.txt").read_text(), "one\nTWO\nthree\n")


if __name__ == "__main__":
    unittest.main()
