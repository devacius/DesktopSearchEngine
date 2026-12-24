import tempfile
import unittest
from pathlib import Path

from docx import Document
from DB_File import database, search
from index import refresh, convert_2_Bi_trigrams


class IndexTests(unittest.TestCase):
    def test_last_window(self):
        self.assertEqual(convert_2_Bi_trigrams("a b c".split()), ["a b", "b c", "a b c"])

    def test_incremental(self):
        with tempfile.TemporaryDirectory() as folder, database(":memory:") as db:
            path = Path(folder, "note.TXT")
            path.write_text("One last phrase NX-071")
            self.assertEqual(refresh(db, folder)["indexed"], 1)
            self.assertEqual(refresh(db, folder)["unchanged"], 1)
            self.assertTrue(search(db, "NX-071", "txt"))
            self.assertFalse(search(db, "NX-071", "pdf"))
            path.write_text("Replacement text")
            self.assertEqual(refresh(db, folder)["indexed"], 1)
            self.assertFalse(search(db, "last phrase"))
            self.assertTrue(search(db, "replacement text"))
            path.unlink()
            self.assertEqual(refresh(db, folder)["removed"], 1)
            self.assertFalse(search(db, "replacement"))

    def test_partial_failure(self):
        with tempfile.TemporaryDirectory() as folder, database(":memory:") as db:
            Path(folder, "broken.pdf").write_bytes(b"broken")
            doc = Document()
            doc.add_paragraph("Quiet harbor")
            doc.save(Path(folder, "demo.docx"))
            self.assertEqual(refresh(db, folder)["failed"], 1)
            self.assertTrue(search(db, "quiet harbor"))
            self.assertTrue(search(db, "demo", filename=True))
