import unittest

from tools.render_catalogue import FIELDS, OUT, load, render


class TestCatalogue(unittest.TestCase):
    def test_twelve_complete_entries(self):
        items = load()
        self.assertEqual([s["id"] for s in items],
                         ["A1", "A2", "A3", "A4", "B5", "B6", "B7", "C8", "C9", "C10", "C11", "D12"])
        for s in items:
            for key, _ in FIELDS:
                self.assertTrue(s.get(key, "").strip(), f"{s['id']}.{key} is empty")
                self.assertNotIn("|", s[key])  # would break the table
            self.assertIn(s["source_read"], {"FULL", "ABSTRACT", "INDEX"})

    def test_document_is_current(self):
        self.assertEqual(OUT.read_text(encoding="utf-8"), render(load()))


if __name__ == "__main__":
    unittest.main()
