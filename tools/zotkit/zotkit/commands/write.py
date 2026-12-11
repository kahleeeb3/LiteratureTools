"""Commands that change the library. Each one supports --dry-run."""
from __future__ import annotations

import html
import json
from pathlib import Path

from zotkit.client import BATCH, apply_edits, client
from zotkit.config import die
from zotkit.format import SKIP_TYPES, trunc


def add_remove_tags(add: list[str], remove: list[str]):
    rm = {t.lower() for t in remove}

    def edit(d):
        tags = d.get("tags", [])
        new = [t for t in tags if t["tag"].lower() not in rm]
        have = {t["tag"].lower() for t in new}
        for t in add:
            if t.lower() not in have:
                new.append({"tag": t})
                have.add(t.lower())
        if new != tags:
            d["tags"] = new
            return True
        return False
    return edit


def keys_with_tag(args, tag: str) -> list[str]:
    z = client(args)
    return [i["key"] for i in z.everything(z.items(tag=tag))]


def cmd_tag(args):
    if not args.add and not args.remove:
        die("give --add and/or --remove")
    apply_edits(args, args.keys, add_remove_tags(args.add or [], args.remove or []), "update tags")


def cmd_rename_tag(args):
    keys = keys_with_tag(args, args.old)
    if not keys:
        die(f"no items tagged {args.old!r}")
    old, new_name = args.old, args.new

    def edit(d):
        out, seen, hit = [], set(), False
        for t in d.get("tags", []):
            name = new_name if t["tag"] == old else t["tag"]
            hit |= t["tag"] == old
            if name.lower() in seen:
                continue
            seen.add(name.lower())
            out.append({"tag": name, **({"type": t["type"]} if t.get("type") and name != new_name else {})})
        if hit:
            d["tags"] = out
        return hit
    apply_edits(args, keys, edit, f"rename tag {old!r} -> {new_name!r}")


def cmd_delete_tag(args):
    keys = keys_with_tag(args, args.tag)
    if not keys:
        die(f"no items tagged {args.tag!r}")

    def edit(d):
        new = [t for t in d.get("tags", []) if t["tag"] != args.tag]
        if len(new) != len(d.get("tags", [])):
            d["tags"] = new
            return True
        return False
    apply_edits(args, keys, edit, f"delete tag {args.tag!r}")


def cmd_collection_add(args):
    def edit(d):
        cols = d.setdefault("collections", [])
        if args.collection in cols:
            return False
        cols.append(args.collection)
        return True
    apply_edits(args, args.keys, edit, f"add to collection {args.collection}")


def cmd_collection_remove(args):
    def edit(d):
        cols = d.get("collections", [])
        if args.collection not in cols:
            return False
        d["collections"] = [c for c in cols if c != args.collection]
        return True
    apply_edits(args, args.keys, edit, f"remove from collection {args.collection}")


def cmd_trash(args):
    """Move items to Zotero's Trash (recoverable) by setting deleted=1."""
    def edit(d):
        if d.get("itemType") != "note" and not args.any_type:
            die(f"{d['key']} is a {d.get('itemType')}, not a note; pass --any-type to trash it anyway")
        if d.get("deleted"):
            return False
        d["deleted"] = 1
        return True
    apply_edits(args, args.keys, edit, "move to trash")


def text_to_note_html(text: str) -> str:
    paras = [p.strip() for p in text.replace("\r", "").split("\n\n") if p.strip()]
    return "".join(f"<p>{html.escape(p).replace(chr(10), '<br/>')}</p>" for p in paras)


def cmd_add_notes(args):
    """Create child notes. Input: --file JSON list of {"parent": KEY, "text": ...} (or "html"),
    or a single KEY + --text."""
    if args.file:
        specs = json.loads(Path(args.file).read_text(encoding="utf-8"))
    elif args.key and args.text:
        specs = [{"parent": args.key, "text": args.text}]
    else:
        die("give --file JSON, or KEY and --text")
    z = client(args)
    payload = []
    for s in specs:
        parent = s["parent"]
        body = s.get("html") or text_to_note_html(s["text"])
        z_parent = z.item(parent)  # raises if missing
        if z_parent["data"].get("itemType") in SKIP_TYPES:
            die(f"{parent} is a {z_parent['data']['itemType']}, cannot hold a child note")
        existing = [c["data"].get("note", "") for c in z.children(parent)
                    if c["data"].get("itemType") == "note" and not c["data"].get("deleted")]
        if body in existing:
            print(f"{parent}  skip (identical note exists)")
            continue
        payload.append({"itemType": "note", "parentItem": parent, "note": body,
                        "tags": [], "collections": [], "relations": {}})
        print(f"{parent}  {trunc(z_parent['data'].get('title', ''), 50)}  <- {trunc(s.get('text') or body, 70)}")
    if not payload:
        print("nothing to add")
        return
    if args.dry_run:
        print(f"[dry run] would add {len(payload)} notes")
        return
    created, failed = 0, {}
    for i in range(0, len(payload), BATCH):
        res = z.create_items(payload[i:i + BATCH])
        created += len(res.get("successful") or res.get("success") or {})
        failed.update(res.get("failed") or {})
    print(f"done: added {created} notes")
    if failed:
        die(f"{len(failed)} failed: {failed}")


def cmd_create_collection(args):
    payload = {"name": args.name}
    if args.parent:
        payload["parentCollection"] = args.parent
    if args.dry_run:
        print(f"[dry run] would create collection {payload}")
        return
    res = client(args).create_collections([payload])
    for v in (res.get("successful") or res.get("success") or {}).values():
        print(f"created {v if isinstance(v, str) else v.get('key')}  {args.name}")
    if res.get("failed"):
        die(f"failed: {res['failed']}")
