#!/usr/bin/env python3
"""Husk fork: apply series_patches/husk/* after BrowserOS's own patches.

BrowserOS's series_patches step runs before its patches step, but Husk's
patches edit files those patches create, so Husk gets its own step that the
planner inserts right after "patches" for product "husk" only.
"""

import shutil
import subprocess
from pathlib import Path

from ...core.context import Context
from ...core.step import Step, ValidationError
from ...lib.utils import log_info, log_success


def read_husk_series(husk_dir: Path) -> list[Path]:
    """Patch paths listed in husk_dir/series, in order, comments skipped."""
    out = []
    for line in (husk_dir / "series").read_text().splitlines():
        line = line.split("#", 1)[0].strip()
        if line:
            out.append((husk_dir / line).resolve())
    return out


def apply_husk_series(husk_dir: Path, chromium_src: Path) -> list[Path]:
    """git-apply each listed patch; raise naming the first one that fails."""
    applied = []
    for patch in read_husk_series(husk_dir):
        for extra in ([], ["--3way"]):
            r = subprocess.run(
                ["git", "apply", *extra, "--whitespace=nowarn", "-p1", str(patch)],
                cwd=chromium_src, capture_output=True, text=True,
            )
            if r.returncode == 0:
                break
        else:
            raise RuntimeError(f"Husk patch failed: {patch.name}\n{r.stderr.strip()}")
        applied.append(patch)
    return applied


# Registered as "husk_patches" (phase prep) in bos_build/steps/__init__.py, so its
# pipeline position never depends on which module imports this file first.
class HuskPatchesModule(Step):
    produces = []
    requires = []
    description = "Apply Husk fork patches (after BrowserOS patches)"

    def _dir(self, ctx: Context) -> Path:
        return ctx.get_series_patches_dir() / "husk"

    def validate(self, ctx: Context) -> None:
        if not shutil.which("git"):
            raise ValidationError("Git is not available in PATH")
        if not (self._dir(ctx) / "series").exists():
            raise ValidationError(f"Husk series file not found: {self._dir(ctx) / 'series'}")

    def execute(self, ctx: Context) -> None:
        log_info("\n🌽 Applying Husk patches...")
        applied = apply_husk_series(self._dir(ctx), Path(ctx.chromium_src))
        log_success(f"Applied {len(applied)} Husk patches")
