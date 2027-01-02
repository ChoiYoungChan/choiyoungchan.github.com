#!/usr/bin/env python3
"""Generate language-specific page stubs in step with the Korean 5-post homepage.

Run from the repository root after adding/removing localization entries:
  python3 _scripts/update-localized-pagination.py
Commit generated stubs together with the new trilingual articles and registry.
The index itself uses the Korean order (site.posts), so no content is duplicated.
"""
import json
from pathlib import Path
from math import ceil

root = Path(__file__).resolve().parent.parent
registry = json.loads((root / "_data/localization.json").read_text(encoding="utf-8"))
articles = [row for row in registry if row.get("section") != "home"]
assert all(row.get("ko") and row.get("en") and row.get("ja") for row in articles)
total = ceil(len(articles) / 5)
template = """---
layout: home
lang: {lang}
locale: {locale}
localized_page: {page}
permalink: /{lang}/page{page}/
author_profile: true
sidebar_main: true
---
"""
for lang, locale in (("en", "en-US"), ("ja", "ja-JP")):
    folder = root / "_pages" / "localized" / lang / "pagination"
    folder.mkdir(parents=True, exist_ok=True)
    names = set()
    for page in range(2, total + 1):
        filename = f"page{page}.md"
        names.add(filename)
        path = folder / filename
        text = template.format(lang=lang, locale=locale, page=page)
        if not path.exists() or path.read_text(encoding="utf-8") != text:
            path.write_text(text, encoding="utf-8")
    for path in folder.glob("page*.md"):
        if path.name not in names and path.stem.removeprefix("page").isdigit():
            path.unlink()
print(f"{len(articles)} matched articles; {total} pages per language")
