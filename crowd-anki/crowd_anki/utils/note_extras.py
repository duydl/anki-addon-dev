"""Preserve portable note extras across a local Anki collection roundtrip.

Anki's Note backend persists fields/tags/GUID, but silently discards unknown
Python attributes. CrowdAnki keeps those attributes in a collection-local table
so a later export can reconstruct the original portable JSON. The table is local
authoring state; Anki's sync protocol does not promise to replicate it.
"""

import json


NATIVE_KEYS = frozenset({
    "guid", "note_model_uuid", "fields", "tags", "__type__",
    "id", "mid", "mod", "usn", "flags", "data",
})
RESERVED_INTERNAL = frozenset({
    "col", "config", "portable_extras", "anki_object", "anki_object_dict",
    "_fmap", "_model",
})
TABLE = "crowdanki_note_extras"


def from_portable(note):
    if any(key in note for key in RESERVED_INTERNAL):
        raise ValueError("Reserved CrowdAnki note metadata")
    return {key: value for key, value in note.items() if key not in NATIVE_KEYS}


def store(collection, guid, extras):
    collection.db.execute(
        f"create table if not exists {TABLE} (guid text primary key, content text not null)"
    )
    if extras:
        content = json.dumps(extras, ensure_ascii=False, sort_keys=True)
        if len(content.encode("utf-8")) > 1_000_000:
            raise ValueError("CrowdAnki note extras exceed one megabyte")
        collection.db.execute(
            f"insert into {TABLE}(guid,content) values (?,?) "
            "on conflict(guid) do update set content=excluded.content",
            guid, content,
        )
    else:
        collection.db.execute(f"delete from {TABLE} where guid=?", guid)


def load(collection, guid):
    exists = collection.db.scalar(
        "select 1 from sqlite_master where type='table' and name=?", TABLE
    )
    if not exists:
        return {}
    content = collection.db.scalar(f"select content from {TABLE} where guid=?", guid)
    if content is None:
        return {}
    extras = json.loads(content)
    if not isinstance(extras, dict) or any(
        key in NATIVE_KEYS or key in RESERVED_INTERNAL for key in extras
    ):
        raise ValueError("Invalid CrowdAnki note extras")
    return extras
