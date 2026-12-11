"""Turning Zotero item JSON into short, readable output."""
from __future__ import annotations

import json
import sys

SKIP_TYPES = {"attachment", "note", "annotation"}


def year(d: dict) -> str:
    date = d.get("date") or ""
    for tok in date.replace("/", "-").replace(" ", "-").split("-"):
        if len(tok) == 4 and tok.isdigit():
            return tok
    return ""


def first_author(d: dict) -> str:
    cs = d.get("creators") or []
    if not cs:
        return ""
    name = cs[0].get("lastName") or cs[0].get("name") or ""
    if len(cs) > 2:
        return name + " et al."
    if len(cs) == 2:
        return name + " & " + (cs[1].get("lastName") or cs[1].get("name", ""))
    return name


def tag_names(d: dict) -> list[str]:
    return [t["tag"] for t in d.get("tags", [])]


def summary(item: dict) -> dict:
    d = item["data"]
    return {
        "key": d["key"],
        "type": d.get("itemType"),
        "year": year(d),
        "authors": first_author(d),
        "title": d.get("title", ""),
        "tags": tag_names(d),
        "collections": d.get("collections", []),
    }


def trunc(s: str, n: int) -> str:
    return s if len(s) <= n else s[: n - 1] + "…"


def print_items(items: list[dict], as_json: bool):
    rows = [summary(i) for i in items]
    if as_json:
        print(json.dumps(rows, ensure_ascii=False, indent=1))
        return
    for r in rows:
        tags = ", ".join(r["tags"])
        print(f"{r['key']}  {r['year']:4}  {trunc(r['authors'], 22):22}  {trunc(r['title'], 80)}"
              + (f"  [{tags}]" if tags else ""))
    print(f"({len(rows)} items)", file=sys.stderr)


def top_level(items: list[dict]) -> list[dict]:
    return [i for i in items if i["data"].get("itemType") not in SKIP_TYPES and not i["data"].get("parentItem")]
