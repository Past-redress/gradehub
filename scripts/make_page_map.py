#!/usr/bin/env python3
"""Derive printed page numbers for the report TOC from a rendered PDF."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from pypdf import PdfReader

from build_report import TOC_ENTRIES

FRONT_PAGES = 4  # two cover pages + two table-of-contents pages


def normalize(text: str) -> str:
    return re.sub(r"\s+", "", text)


def make_page_map(pdf_path: Path) -> dict[str, int]:
    reader = PdfReader(str(pdf_path))
    pages = [normalize(page.extract_text() or "") for page in reader.pages]
    page_map: dict[str, int] = {}
    search_from = FRONT_PAGES  # zero-based index of the first body page
    missing: list[str] = []

    for title, _level in TOC_ENTRIES:
        needle = normalize(title)
        found = None
        for index in range(search_from, len(pages)):
            if needle in pages[index]:
                found = index
                break
        if found is None:
            missing.append(title)
            continue
        page_map[title] = found + 1 - FRONT_PAGES
        search_from = found

    if missing:
        raise SystemExit("未找到以下目录条目: " + "；".join(missing))
    return page_map


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    page_map = make_page_map(Path(args.pdf))
    Path(args.out).write_text(
        json.dumps(page_map, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Wrote {args.out} ({len(page_map)} headings)")


if __name__ == "__main__":
    main()
