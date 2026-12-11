"""Read-only commands."""
from __future__ import annotations

import json

from pyzotero import errors as ze

from zotkit import config, fulltext
from zotkit.client import client, key_info, library
from zotkit.config import die, note
from zotkit.format import print_items, tag_names, top_level, trunc


def fetch(z, fn, *a, limit=None, **kw):
    if limit:
        return fn(*a, limit=limit, **kw)
    return z.everything(fn(*a, **kw))


def cmd_status(args):
    print(f"settings file: {config.ENV_PATH} ({'found' if config.ENV_PATH.exists() else 'missing'})")
    info = key_info()
    access = info.get("access", {})
    user = access.get("user", {})
    print(f"API key: OK (user {info.get('username', '?')}, id {info.get('userID', '?')})")
    print(f"  personal library: read={bool(user.get('library'))} notes={bool(user.get('notes'))} "
          f"write={bool(user.get('write'))} files={bool(user.get('files'))}")
    groups = access.get("groups", {})
    if groups:
        print(f"  groups: {', '.join(f'{g} (write={bool(v.get('write'))})' for g, v in groups.items())}")
    lib_id, lib_type = library(args)
    z = client(args)
    print(f"library: {lib_type} {lib_id}, {z.num_items()} top-level items")
    if lib_type == "user" and not (user.get("write") and user.get("notes")):
        note(f"warning: this key cannot write items and/or notes. Make a new key at {config.KEY_URL}")


def cmd_search(args):
    z = client(args)
    kw = {"q": args.query}
    if args.fulltext:
        kw["qmode"] = "everything"
    if args.tag:
        kw["tag"] = args.tag
    if args.collection:
        items = fetch(z, z.collection_items_top, args.collection, limit=args.limit, **kw)
    else:
        items = fetch(z, z.top, limit=args.limit, **kw)
    if args.fulltext:
        # full-text hits come back on attachments; map them to their parents
        parents = {i["data"].get("parentItem") for i in items if i["data"].get("parentItem")}
        known = {i["key"] for i in items}
        items = top_level(items) + [z.item(k) for k in parents - known]
    print_items(top_level(items), args.json)


def cmd_list(args):
    z = client(args)
    kw = {}
    if args.tag:
        kw["tag"] = args.tag
    limit = None if args.all or args.untagged else args.limit
    if args.collection:
        items = fetch(z, z.collection_items_top, args.collection, limit=limit, **kw)
    else:
        items = fetch(z, z.top, limit=limit, **kw)
    items = top_level(items)
    if args.untagged:
        items = [i for i in items if not i["data"].get("tags")]
        if not args.all:
            items = items[: args.limit]
    print_items(items, args.json)


def cmd_show(args):
    z = client(args)
    out = []
    for key in args.keys:
        d = z.item(key)["data"]
        children = z.children(key) if not d.get("parentItem") else []
        rec = {k: v for k, v in d.items() if v not in ("", [], {}, None)}
        rec["children"] = [
            {"key": c["key"], "type": c["data"].get("itemType"),
             "title": c["data"].get("title") or c["data"].get("note", "")[:80],
             "contentType": c["data"].get("contentType")}
            for c in children
        ]
        out.append(rec)
    if args.json:
        print(json.dumps(out if len(out) > 1 else out[0], ensure_ascii=False, indent=1))
        return
    for rec in out:
        for k in ("key", "itemType", "title", "date", "publicationTitle", "DOI", "url", "citationKey"):
            if k in rec:
                print(f"{k:16} {rec[k]}")
        if rec.get("creators"):
            names = [f"{c.get('firstName', '')} {c.get('lastName', '')}".strip() or c.get("name", "")
                     for c in rec["creators"]]
            print(f"{'creators':16} {'; '.join(names)}")
        print(f"{'tags':16} {', '.join(tag_names(rec))}")
        print(f"{'collections':16} {', '.join(rec.get('collections', []))}")
        if rec.get("abstractNote"):
            print(f"abstract:\n  {rec['abstractNote']}")
        for c in rec["children"]:
            print(f"  child {c['key']}  {c['type']:10} {c.get('contentType') or ''}  {trunc(c['title'] or '', 60)}")
        print()


def print_capped(text: str, max_chars: int, hint: str = ""):
    print(text[:max_chars])
    if len(text) > max_chars:
        note(f"(truncated: {len(text)} chars total; use --max-chars{hint})")


def cmd_text(args):
    """Full text of a paper: pdf2md's local <citekey>.md, else the text Zotero indexed from a PDF/HTML attachment."""
    z = client(args)
    d = z.item(args.key)["data"]
    path = config.FULLTEXT_DIR / f"{d['citationKey']}.md" if d.get("citationKey") else None
    if path and path.exists():
        text = path.read_text(encoding="utf-8")
        file_doi = fulltext.normalize_doi(fulltext.parse(text)[0].get("doi"))
        item_doi = fulltext.normalize_doi(d.get("DOI"))
        if file_doi and item_doi and file_doi != item_doi:
            die(f"{path} has DOI {file_doi} but {args.key} has {item_doi}: the file belongs to another paper")
        if args.pages:
            try:
                text = fulltext.slice_pages(text, args.pages)
            except ValueError as e:
                die(f"{args.key}: {e}")
        print_capped(text, args.max_chars, " or --pages")
        return
    where = path or "the item has no citation key"
    if args.pages:
        die(f"no local full text for {args.key} ({where}), so --pages can't be used; convert its PDF with pdf2md")
    kids = [{"key": args.key, "data": d}] if d.get("itemType") == "attachment" else z.children(args.key)
    att_keys = [c["key"] for c in kids if c["data"].get("itemType") == "attachment"
                and c["data"].get("contentType") in ("application/pdf", "text/html", "application/epub+zip")]
    pdfs = {c["key"] for c in kids if c["data"].get("contentType") == "application/pdf"}
    att_keys.sort(key=lambda k: 0 if k in pdfs else 1)
    if not att_keys:
        die(f"no full text for {args.key}: no local file ({where}) and no PDF/HTML attachment in Zotero")
    for k in att_keys:
        try:
            ft = z.fulltext_item(k)
        except ze.ResourceNotFoundError:
            continue
        content = ft.get("content", "") if isinstance(ft, dict) else str(ft)
        if content:
            print_capped(content, args.max_chars)
            return
    die(f"no indexed full text for {args.key} (Zotero may not have indexed or synced the PDF yet)")


def cmd_collections(args):
    z = client(args)
    cols = z.everything(z.collections())
    if args.json:
        print(json.dumps([{"key": c["key"], "name": c["data"]["name"],
                           "parent": c["data"].get("parentCollection") or None,
                           "numItems": c.get("meta", {}).get("numItems")} for c in cols],
                         ensure_ascii=False, indent=1))
        return
    by_parent: dict = {}
    for c in cols:
        by_parent.setdefault(c["data"].get("parentCollection") or None, []).append(c)

    def walk(parent, depth):
        for c in sorted(by_parent.get(parent, []), key=lambda c: c["data"]["name"].lower()):
            n = c.get("meta", {}).get("numItems", "")
            print(f"{'  ' * depth}{c['key']}  {c['data']['name']}  ({n})")
            walk(c["key"], depth + 1)
    walk(None, 0)


def cmd_tags(args):
    z = client(args)
    items = top_level(z.everything(z.top()))
    counts: dict[str, int] = {}
    for i in items:
        for t in tag_names(i["data"]):
            counts[t] = counts.get(t, 0) + 1
    ordered = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0].lower()))
    if args.json:
        print(json.dumps(dict(ordered), ensure_ascii=False, indent=1))
    else:
        for t, n in ordered:
            print(f"{n:5}  {t}")
        note(f"({len(ordered)} tags across {len(items)} items)")
