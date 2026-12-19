import tempfile, unittest
from pathlib import Path
from markdown_link_check import check_file, extract_links

class TestLinkCheck(unittest.TestCase):
    def _write(self, root, name, text):
        p = Path(root) / name; p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text); return p
    def test_finds_broken_and_ignores_external(self):
        with tempfile.TemporaryDirectory() as d:
            self._write(d, "docs/page.md", "# Hi")
            md = self._write(d, "README.md",
                "[ok](docs/page.md) [bad](docs/missing.md) "
                "[web](https://example.com) [anchor](#top)\n")
            broken = check_file(md)
            self.assertEqual(len(broken), 1)
            self.assertEqual(broken[0][2], "docs/missing.md")
    def test_ignores_code_blocks_and_inline_code(self):
        text = "```\n[x](nope.md)\n```\n`[y](nope.md)`\n[z](real.md)\n"
        self.assertEqual([t for _, t in extract_links(text)], ["real.md"])
    def test_anchor_and_title_targets(self):
        with tempfile.TemporaryDirectory() as d:
            self._write(d, "a.md", "# A")
            md = self._write(d, "README.md", '[a](a.md#section "Title")\n')
            self.assertEqual(check_file(md), [])

if __name__ == "__main__":
    unittest.main()
