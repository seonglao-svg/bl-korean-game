#!/usr/bin/env python3
"""Deterministic master manuscript assembler for 《屋塔房的言語》(Rooftop Words).

Concatenates the four ordered manuscript modules:
  00_world_bible_and_systems.md
  01_acts_1_2_daily_comedy.md
  02_acts_3_4_fantasy_pivot_and_intrigue.md
  03_acts_5_6_climax_and_11_endings.md

into a single unified Traditional Chinese master deliverable:
  rooftop_words_plot/rooftop_words_main_story_plot_zhTW.md

Pure Python 3.12 standard library only.
"""

from __future__ import annotations

import argparse
import hashlib
import re
import subprocess
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
MANUSCRIPT_DIR = ROOT_DIR / "manuscript"
DEFAULT_OUTPUT = ROOT_DIR / "rooftop_words_main_story_plot_zhTW.md"
QA_RUNNER = ROOT_DIR / "tests" / "run_e2e_qa.py"

ORDERED_MODULES: tuple[str, ...] = (
    "00_world_bible_and_systems.md",
    "01_acts_1_2_daily_comedy.md",
    "02_acts_3_4_fantasy_pivot_and_intrigue.md",
    "03_acts_5_6_climax_and_11_endings.md",
)

MASTER_H1_TITLE = "# 《屋塔房的言語》（옥탑방의 말 / Rooftop Words）全六幕完整主線劇本與世界觀總綱"


def _normalize_newlines(text: str) -> str:
    return text.replace("\r\n", "\n").replace("\r", "\n")


def _prepare_module(index: int, raw_text: str, filename: str) -> str:
    text = _normalize_newlines(raw_text).strip()
    if index == 0:
        lines = text.splitlines()
        if not lines or not lines[0].startswith("# "):
            raise ValueError(f"{filename} must start with a top-level H1 heading.")
        lines[0] = MASTER_H1_TITLE
        return "\n".join(lines)

    # Strip per-module H1 title banner and metadata blockquote up to the first `## Act <N>`
    m = re.search(r"(?m)^## Act \d+", text)
    if not m:
        raise ValueError(f"{filename} does not contain an '## Act <N>' heading.")
    return text[m.start() :].strip()


def assemble(manuscript_dir: Path, output_path: Path) -> tuple[int, int, str]:
    chunks: list[str] = []
    for idx, fname in enumerate(ORDERED_MODULES):
        src = manuscript_dir / fname
        if not src.is_file():
            raise FileNotFoundError(f"Missing manuscript module: {src}")
        raw = src.read_text(encoding="utf-8")
        chunks.append(_prepare_module(idx, raw, fname))

    assembled = "\n\n---\n\n".join(chunks) + "\n"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(assembled, encoding="utf-8")

    data = assembled.encode("utf-8")
    sha256 = hashlib.sha256(data).hexdigest()
    line_count = assembled.count("\n")
    return line_count, len(data), sha256


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Assemble Rooftop Words manuscript modules 00–03 into the master zhTW document."
    )
    parser.add_argument(
        "--manuscript-dir",
        type=Path,
        default=MANUSCRIPT_DIR,
        help="Directory containing 00..03 manuscript modules.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help="Output path for the assembled master Markdown file.",
    )
    parser.add_argument(
        "--verify",
        action="store_true",
        help="Run the full 194-test E2E QA suite immediately after assembly.",
    )
    args = parser.parse_args(argv)

    lines, size_bytes, sha256 = assemble(args.manuscript_dir, args.output)
    print(f"Assembled : {args.output}")
    print(f"Modules   : {len(ORDERED_MODULES)} ({', '.join(ORDERED_MODULES)})")
    print(f"Lines     : {lines}")
    print(f"Bytes     : {size_bytes:,} ({size_bytes / 1024:.1f} KB)")
    print(f"SHA-256   : {sha256}")

    if args.verify:
        cmd = [sys.executable, str(QA_RUNNER), "--tier", "all", "--target", str(args.output)]
        res = subprocess.run(cmd)
        return res.returncode
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
