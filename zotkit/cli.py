"""zot - read and edit a Zotero library through the zotero.org Web API.

Settings come from environment variables or the .env file in the zotkit repo:
  ZOTERO_API_KEY   required (https://www.zotero.org/settings/keys/new)
  ZOTERO_USER_ID   optional; looked up from the key when missing
  ZOTERO_GROUP_ID  optional; default group library (same as --group)
"""
from __future__ import annotations

import argparse
import sys

from pyzotero import errors as ze

from zotkit.commands import read, write
from zotkit.config import die


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="zot", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--group", help="group library ID (default: your personal library)")
    sub = p.add_subparsers(dest="cmd", required=True)

    def add(name, fn, help_, json_=True, dry=False):
        sp = sub.add_parser(name, help=help_)
        sp.set_defaults(fn=fn)
        if json_:
            sp.add_argument("--json", action="store_true", help="machine-readable output")
        if dry:
            sp.add_argument("--dry-run", "-n", action="store_true", help="show changes without saving")
        return sp

    # ---- read
    add("status", read.cmd_status, "check the API key, its access rights and the library", json_=False)

    sp = add("search", read.cmd_search, "search titles/creators/years (or full text)")
    sp.add_argument("query")
    sp.add_argument("--tag")
    sp.add_argument("--collection", help="collection key")
    sp.add_argument("--fulltext", action="store_true", help="also search PDF full text and notes")
    sp.add_argument("--limit", type=int, default=50)

    sp = add("list", read.cmd_list, "list top-level items")
    sp.add_argument("--tag")
    sp.add_argument("--collection", help="collection key")
    sp.add_argument("--untagged", action="store_true")
    sp.add_argument("--limit", type=int, default=50)
    sp.add_argument("--all", action="store_true", help="no limit")

    sp = add("show", read.cmd_show, "full metadata for one or more items")
    sp.add_argument("keys", nargs="+")

    sp = add("text", read.cmd_text, "full text of a paper: the local cache/fulltext/<citekey>.md from pdf2md, "
             "else the PDF text Zotero indexed",
             json_=False)
    sp.add_argument("key")
    sp.add_argument("--pages", help="PDF page or range, e.g. 3 or 3-5 (local markdown only)")
    sp.add_argument("--max-chars", type=int, default=20000)

    add("collections", read.cmd_collections, "collection tree with keys")
    add("tags", read.cmd_tags, "all tags with item counts")

    # ---- write
    sp = add("tag", write.cmd_tag, "add/remove tags on items", json_=False, dry=True)
    sp.add_argument("keys", nargs="+")
    sp.add_argument("--add", "-a", nargs="+", metavar="TAG")
    sp.add_argument("--remove", "-r", nargs="+", metavar="TAG")

    sp = add("rename-tag", write.cmd_rename_tag, "rename a tag on every item", json_=False, dry=True)
    sp.add_argument("old")
    sp.add_argument("new")

    sp = add("delete-tag", write.cmd_delete_tag, "remove a tag from every item", json_=False, dry=True)
    sp.add_argument("tag")

    sp = add("add-to-collection", write.cmd_collection_add, "add items to a collection", json_=False, dry=True)
    sp.add_argument("collection", help="collection key")
    sp.add_argument("keys", nargs="+")

    sp = add("remove-from-collection", write.cmd_collection_remove, "remove items from a collection",
             json_=False, dry=True)
    sp.add_argument("collection", help="collection key")
    sp.add_argument("keys", nargs="+")

    sp = add("trash", write.cmd_trash, "move items to Zotero's Trash (notes only unless --any-type)",
             json_=False, dry=True)
    sp.add_argument("keys", nargs="+")
    sp.add_argument("--any-type", action="store_true", help="allow trashing non-note items")

    sp = add("add-notes", write.cmd_add_notes, "add child notes (one KEY + --text, or --file JSON)",
             json_=False, dry=True)
    sp.add_argument("key", nargs="?")
    sp.add_argument("--text")
    sp.add_argument("--file", help='JSON list of {"parent": KEY, "text": "..."}')

    sp = add("create-collection", write.cmd_create_collection, "create a collection", json_=False, dry=True)
    sp.add_argument("name")
    sp.add_argument("--parent", help="parent collection key")
    return p


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    args = build_parser().parse_args()
    try:
        args.fn(args)
    except ze.PyZoteroError as e:
        die(f"{type(e).__name__}: {e}")


if __name__ == "__main__":
    main()
