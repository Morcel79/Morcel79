"""Run: python3 -m unittest    (from the projects folder)"""
import tempfile
import unittest
from pathlib import Path

import build_list

LINES = "Summary: Does a | b.\nNeeds: Python only\nStatus: Not tested.\n"


class BuildListTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def add(self, name, text):
        path = self.root / name
        path.parent.mkdir(exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def test_reads_readme_python_and_arduino_styles(self):
        self.add("one_thing/README.md", "# One\n\n- " + LINES.replace("\n", "\n- "))
        self.add("one_thing/code.py", '"""Summary: ignored, the README wins."""')
        self.add("two/two.py", '"""Two.\n\n' + LINES + '"""\n')
        self.add("three/three.ino", "// " + LINES.replace("\n", "\n// "))
        page = build_list.build_page(self.root)
        self.assertEqual(page.count("| Does a \\| b. | Python only | Not tested. |"), 3)
        self.assertIn("[One thing](one_thing/)", page)

    def test_reports_every_problem_at_once(self):
        self.add("empty/a.py", "print('Status: not at the start of a line')\n")
        self.add("twice/a.py", LINES)
        self.add("twice/b.py", LINES)
        with self.assertRaises(ValueError) as caught:
            build_list.build_page(self.root)
        self.assertIn("empty: missing Summary, Needs, Status", str(caught.exception))
        self.assertIn("twice: keep the three lines in one file", str(caught.exception))

    def test_committed_page_is_up_to_date(self):
        root = Path(build_list.__file__).resolve().parent
        self.assertEqual((root / "README.md").read_text(encoding="utf-8"),
                         build_list.build_page(root), "Run python3 build_list.py")


if __name__ == "__main__":
    unittest.main()
