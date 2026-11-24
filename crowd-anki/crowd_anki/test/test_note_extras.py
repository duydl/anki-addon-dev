import tempfile
import unittest
from pathlib import Path

from anki.collection import Collection

from crowd_anki.utils import note_extras


class NoteExtrasTest(unittest.TestCase):
    def test_collection_local_extras_survive_reload_and_replace(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "collection.anki2"
            collection = Collection(str(path))
            try:
                self.assertEqual(note_extras.load(collection, "guid-a"), {})
                note_extras.store(collection, "guid-a", {"evidence": [{"page": 2}]})
            finally:
                collection.close()
            collection = Collection(str(path))
            try:
                self.assertEqual(
                    note_extras.load(collection, "guid-a"),
                    {"evidence": [{"page": 2}]},
                )
                note_extras.store(collection, "guid-a", {"origin": "authored"})
                self.assertEqual(note_extras.load(collection, "guid-a"), {"origin": "authored"})
                note_extras.store(collection, "guid-a", {})
                self.assertEqual(note_extras.load(collection, "guid-a"), {})
            finally:
                collection.close()

    def test_native_keys_are_not_portable_extras(self):
        self.assertEqual(
            note_extras.from_portable({"guid": "a", "fields": ["x"], "origin": "authored"}),
            {"origin": "authored"},
        )
        with self.assertRaisesRegex(ValueError, "Reserved"):
            note_extras.from_portable({"guid": "a", "col": "unsafe"})


if __name__ == "__main__":
    unittest.main()
