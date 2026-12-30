import unittest

from tools import build_full_report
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

    def test_full_report_is_current_and_complete(self):
        self.assertEqual(build_full_report.OUT.read_text(encoding="utf-8"), build_full_report.render(), "run tools/build_full_report.py")
        docs = {p.relative_to(build_full_report.ROOT).as_posix() for p in (build_full_report.ROOT / "docs").rglob("*.md")}
        self.assertEqual(docs - set(build_full_report.ANCHOR), set())


if __name__ == "__main__":
    unittest.main()
