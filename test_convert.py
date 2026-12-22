"""End-to-end tests for convert.py. Run with `python3 -m unittest`. Needs pandoc on PATH."""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CONVERT = Path(__file__).with_name("convert.py")

DIAGRAM = """\
..  diataxis-diagram:: axes
    :title: The map
    :desc: Two axes make four quadrants.
      Top left: tutorials.

    :name-top-left:     Tutorials
    :axis-label-top:    Directs action
"""

COMPASS_TABLE = """\
.. list-table::
   :header-rows: 1

   * - If the content...
     - ...then it must belong to...
   * - directs action
     - a tutorial
"""


class ConvertTest(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.source = Path(tmp.name, "source")
        self.out = Path(tmp.name, "out")
        self.source.mkdir()

    def write(self, name: str, text: str) -> None:
        path = self.source / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def run_convert(self) -> subprocess.CompletedProcess[str]:
        pandoc = shutil.which("pandoc")
        assert pandoc, "pandoc must be on PATH"
        return subprocess.run(
            [sys.executable, str(CONVERT), "--source", str(self.source), "--out", str(self.out),
             "--pandoc", pandoc, "--commit", "abc123", "--date", "2026-01-01"],
            capture_output=True,
            text=True,
        )

    def convert(self, body: str, title: str = "The compass\n===========\n\n") -> str:
        """Convert a one-page corpus and return the page without its provenance header."""
        self.write("compass.rst", title + body)
        result = self.run_convert()
        self.assertEqual(result.returncode, 0, result.stderr)
        page = (self.out / "compass.md").read_text(encoding="utf-8")
        return page.split("-->\n\n", 1)[1]

    def assert_rejected(self, *expected: str) -> None:
        result = self.run_convert()
        self.assertNotEqual(result.returncode, 0)
        for text in expected:
            self.assertIn(text, result.stderr)

    def test_diagram_becomes_its_title_and_description(self) -> None:
        self.assertEqual(
            self.convert(DIAGRAM),
            "# The compass\n\n"
            "*Figure: The map.* Two axes make four quadrants. Top left: tutorials.\n",
        )

    def test_unpunctuated_diagram_description_lines_stay_separate(self) -> None:
        page = self.convert(
            "..  diataxis-diagram:: x-axis\n"
            "    :title: Two halves\n"
            "    :desc:\n"
            "      Above: action, doing\n"
            "      Below: truth, knowing\n\n"
            "    :top-half: manual, **practical expression**\n"
        )
        self.assertIn("*Figure: Two halves.* Above: action, doing. Below: truth, knowing\n", page)
        self.assertNotIn("top-half", page)

    def test_diagram_body_prose_is_kept(self) -> None:
        page = self.convert(DIAGRAM + "\n    Prose in the body.\n\nAfter.\n")
        self.assertIn("Prose in the body.\n\nAfter.\n", page)
        self.assertNotIn("name-top-left", page)

    def test_diagram_without_description_is_rejected(self) -> None:
        self.write("compass.rst", "The compass\n===========\n\n..  diataxis-diagram:: axes\n    :title: X\n")
        self.assert_rejected("compass.rst", "diataxis-diagram", ":desc:")

    def test_include_resolves_from_the_source_root(self) -> None:
        self.write("snippets/compass.rst", COMPASS_TABLE)
        page = self.convert("Before.\n\n..  include:: /snippets/compass.rst\n\nAfter.\n")
        self.assertRegex(page, r"\| directs action +\| a tutorial +\|")
        self.assertLess(page.index("Before."), page.index("directs action"))
        self.assertLess(page.index("directs action"), page.index("After."))

    def test_included_directives_and_roles_are_converted(self) -> None:
        self.write("snippets/diagram.rst", DIAGRAM + "\nSee :doc:`map`.\n")
        page = self.convert("..  include:: /snippets/diagram.rst\n")
        self.assertIn("*Figure: The map.*", page)
        self.assertIn("See [The map](map.md).", page)

    def test_indented_include_stays_in_its_parent_block(self) -> None:
        self.write("snippets/aside.rst", "First.\n\nSecond.\n")
        page = self.convert("..  sidebar::\n\n    ..  include:: /snippets/aside.rst\n")
        self.assertIn("> First.\n>\n> Second.\n", page)

    def test_unusable_include_is_rejected(self) -> None:
        self.write("snippets/ok.rst", "Text.\n")
        self.source.with_name("secret.txt").write_text("outside the source root", encoding="utf-8")
        for include in ("/snippets/gone.rst", "/../secret.txt", "/snippets/ok.rst\n    :start-line: 1"):
            with self.subTest(include):
                self.write("compass.rst", f"The compass\n===========\n\n..  include:: {include}\n")
                self.assert_rejected("compass.rst", include.split("\n")[0])

    def test_page_metadata_is_dropped(self) -> None:
        page = self.convert("Body.\n", title=":orphan:\n\nThe compass\n===========\n\n")
        self.assertEqual(page, "# The compass\n\nBody.\n")

    def test_unknown_directive_is_rejected(self) -> None:
        for name in ("hologram", "py:function"):
            with self.subTest(name):
                self.write("compass.rst", f"The compass\n===========\n\n..  {name}:: spin\n\n    Text.\n")
                self.assert_rejected("compass.rst", name)

    def test_page_without_a_title_is_rejected(self) -> None:
        self.write("compass.rst", "Just a paragraph.\n")
        self.assert_rejected("compass.rst", "H1")

    def test_source_without_pages_is_rejected(self) -> None:
        self.assert_rejected("no .rst pages", str(self.source))
        self.assertFalse(self.out.exists())

    def test_a_rejected_page_leaves_existing_output_untouched(self) -> None:
        self.convert("Good.\n")
        before = {p.name: p.read_text(encoding="utf-8") for p in self.out.iterdir()}
        self.write("compass.rst", "The compass\n===========\n\nChanged.\n")
        self.write("map.rst", "The map\n=======\n\n..  hologram:: spin\n")
        self.assert_rejected("map.rst")
        after = {p.name: p.read_text(encoding="utf-8") for p in self.out.iterdir()}
        self.assertEqual(before, after)


if __name__ == "__main__":
    unittest.main()
