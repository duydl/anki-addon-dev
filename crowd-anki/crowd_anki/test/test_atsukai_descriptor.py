import json
import tempfile
import unittest
from pathlib import Path

from crowd_anki.importer.anki_importer import AnkiJsonImporter


class AtsukaiDescriptorTest(unittest.TestCase):
    def test_html_authority_requires_matching_note_files(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "deck.json").write_text(json.dumps({
                "name": "Synthetic", "children": [], "media_files": [],
            }))
            (root / "notes.json").write_text("[]")
            (root / "notes.html").write_text('<html><div class="cards"/></html>')
            descriptor = {
                "schema_version": 1,
                "field_encoding": "escaped-html",
                "notes_authority": "html",
            }
            (root / "atsukai-learning.json").write_text(json.dumps(descriptor))
            importer = AnkiJsonImporter(None)
            self.assertEqual(importer.read_deck(root, root / "deck.json")["notes"], [])
            self.assertEqual(importer.atsukai_descriptor, descriptor)

            (root / "notes.json").write_text('[{"guid":"other"}]')
            with self.assertRaisesRegex(ValueError, "disagree"):
                AnkiJsonImporter(None).read_deck(root, root / "deck.json")

            (root / "notes.json").write_text("[]")
            descriptor["field_encoding"] = "dom-html"
            (root / "atsukai-learning.json").write_text(json.dumps(descriptor))
            with self.assertRaisesRegex(ValueError, "Unsupported"):
                AnkiJsonImporter(None).read_deck(root, root / "deck.json")


if __name__ == "__main__":
    unittest.main()
