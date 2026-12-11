"""The zotero.org Web API client, plus the guarded fetch/edit/save cycle used by write commands."""
from __future__ import annotations

import re

from pyzotero import errors as ze
from pyzotero import zotero

from zotkit import config
from zotkit.config import KEY_URL, die, note
from zotkit.format import tag_names, trunc

BATCH = 50  # Web API maximum for multi-item reads and writes

_client = None


def api_key() -> str:
    key = config.get("ZOTERO_API_KEY")
    if not key:
        die("ZOTERO_API_KEY is not set.\n"
            f"Create a key at {KEY_URL} (allow library access, notes access and write access)\n"
            f"and put it in {config.ENV_PATH} as ZOTERO_API_KEY=...")
    return key


def library(args) -> tuple[str, str]:
    """(library_id, library_type) for this run: --group / ZOTERO_GROUP_ID, else the key owner's user library."""
    group = getattr(args, "group", None) or config.get("ZOTERO_GROUP_ID")
    if group:
        return group, "group"
    uid = config.get("ZOTERO_USER_ID")
    if not uid:
        info = key_info()
        uid = str(info.get("userID") or "")
        if not uid:
            die("could not work out your Zotero user ID from the API key; set ZOTERO_USER_ID in .env")
    return uid, "user"


def key_info() -> dict:
    # /keys/{key} needs no library ID, so any placeholder works here.
    try:
        return zotero.Zotero("0", "user", api_key()).key_info()
    except ze.PyZoteroError as e:
        die(f"API key rejected ({type(e).__name__}: {e}). Check ZOTERO_API_KEY or make a new key at {KEY_URL}")


def client(args):
    global _client
    if _client is None:
        lib_id, lib_type = library(args)
        _client = zotero.Zotero(lib_id, lib_type, api_key())
        # Attachments now carry `lastRead` (when Zotero last opened them), which pyzotero 1.18's field check doesn't
        # know: any edit of an attachment failed with InvalidItemFieldsError. temp_keys is the set of extra fields
        # that check accepts; update_items still sends the field back unchanged.
        _client.temp_keys.add("lastRead")
    return _client


# --------------------------------------------------------------------------- guarded edits

def fresh_items(z, keys: list[str]) -> list[dict]:
    """Fetch exactly these items (trashed ones included), in batches. Abort if the
    server returns anything other than the requested keys, so only they can be edited."""
    keys = list(dict.fromkeys(keys))
    got: dict[str, dict] = {}
    for i in range(0, len(keys), BATCH):
        batch = keys[i:i + BATCH]
        for it in z.items(itemKey=",".join(batch), includeTrashed=1, limit=BATCH):
            got[it["key"]] = it
    extra = set(got) - set(keys)
    if extra:
        die(f"server returned items that were not asked for ({', '.join(sorted(extra))}); aborting")
    missing = [k for k in keys if k not in got]
    if missing:
        die(f"items not found: {', '.join(missing)}")
    return [got[k] for k in keys]


def push(z, datas: list[dict]):
    for i in range(0, len(datas), BATCH):
        z.update_items(datas[i:i + BATCH])


def apply_edits(args, keys: list[str], edit, label: str):
    """Fetch items fresh, run edit(data) -> bool on each, and save the changed ones."""
    z = client(args)
    for attempt in (1, 2):
        items = fresh_items(z, keys)
        changed = []
        for it in items:
            d = it["data"]
            before = tag_names(d), list(d.get("collections", []))
            if edit(d):
                changed.append(d)
                after = tag_names(d), d.get("collections", [])
                label_text = d.get("title") or re.sub(r"<[^>]+>", " ", d.get("note", "")).strip()
                print(f"{d['key']}  {d.get('itemType')}  {trunc(label_text, 60)}")
                if before[0] != after[0]:
                    print(f"    tags: {before[0]} -> {after[0]}")
                if before[1] != after[1]:
                    print(f"    collections: {before[1]} -> {after[1]}")
        if not changed:
            print("nothing to change")
            return
        if args.dry_run:
            print(f"[dry run] would {label} on {len(changed)} of {len(items)} items")
            return
        try:
            push(z, changed)
            print(f"done: {label} on {len(changed)} items")
            return
        except ze.PreConditionFailedError:
            if attempt == 2:
                raise
            note("version conflict, refetching and retrying once")
