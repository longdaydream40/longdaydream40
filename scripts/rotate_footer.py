#!/usr/bin/env python3
"""Randomly rotate the panoramic transparent footer illustration in README.md.

Picks one of the 4 scenes in assets/footers/ while avoiding immediate repeats,
updating only the single <img> block inside README.md so git history never
bloats with duplicated binary files.
"""

from __future__ import annotations

import argparse
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
README_PATH = ROOT / "README.md"

FOOTER_SCENES = [
    ("./assets/footers/footer-a-pond.png", "秋池余韵 · XI AUTOMATION × WENXI"),
    ("./assets/footers/footer-b-rod.png", "池畔歇竿 · XI AUTOMATION × WENXI"),
    ("./assets/footers/footer-c-koi.png", "浅溪双鱼 · XI AUTOMATION × WENXI"),
    ("./assets/footers/footer-d-homeward.png", "温曦归途 · XI AUTOMATION × WENXI"),
]

MARKER_RE = re.compile(
    r"(<!-- FOOTER_SCENE:START -->\s*)(.*?)(\s*<!-- FOOTER_SCENE:END -->)",
    re.DOTALL,
)


def main() -> None:
    parser = argparse.ArgumentParser(description="Rotate README footer illustration.")
    parser.add_argument("--pick", help="Explicitly select a footer filename (e.g. footer-d-homeward.png)")
    args = parser.parse_args()

    text = README_PATH.read_text(encoding="utf-8")
    match = MARKER_RE.search(text)
    if not match:
        raise RuntimeError("Could not find FOOTER_SCENE marker block in README.md")

    current_block = match.group(2)
    cur_match = re.search(r'src="([^"]+)"', current_block)
    current_src = cur_match.group(1) if cur_match else ""

    if args.pick:
        chosen = next((item for item in FOOTER_SCENES if item[0].endswith(args.pick)), None)
        if not chosen:
            raise ValueError(f"Unknown footer filename: {args.pick}")
    else:
        candidates = [item for item in FOOTER_SCENES if item[0] != current_src]
        chosen = random.choice(candidates or FOOTER_SCENES)

    src, alt = chosen
    # Ensure selected asset exists on disk
    asset_file = ROOT / src.removeprefix("./")
    if not asset_file.exists():
        raise FileNotFoundError(f"Missing footer asset: {asset_file}")

    new_block = (
        '<p align="center">\n'
        f'  <img src="{src}" alt="{alt}" width="94%" />\n'
        "</p>"
    )
    updated = MARKER_RE.sub(rf"\g<1>{new_block}\g<3>", text, count=1)
    README_PATH.write_text(updated, encoding="utf-8")
    print(f"Footer rotated: {current_src or '(none)'} -> {src}")


if __name__ == "__main__":
    main()
