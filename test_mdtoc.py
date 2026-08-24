import unittest

from mdtoc import build_toc, extract_headings, render_document, slugify


class SlugifyTests(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(slugify("Hello World"), "hello-world")

    def test_strips_punctuation(self):
        self.assertEqual(slugify("What's New? (v2)"), "whats-new-v2")

    def test_collapses_spaces(self):
        self.assertEqual(slugify("  a   b  "), "a-b")


class ExtractHeadingsTests(unittest.TestCase):
    def test_levels(self):
        lines = ["# A", "## B", "###### C"]
        self.assertEqual(extract_headings(lines), [(1, "A"), (2, "B"), (6, "C")])

    def test_skips_code_fences(self):
        lines = ["```python", "# not a heading", "```", "# real"]
        self.assertEqual(extract_headings(lines), [(1, "real")])

    def test_closes_only_matching_fence(self):
        lines = ["~~~", "# no", "~~~", "# yes"]
        self.assertEqual(extract_headings(lines), [(1, "yes")])


class BuildTocTests(unittest.TestCase):
    def test_indent_and_anchor(self):
        toc = build_toc([(1, "Top"), (2, "Sub")])
        self.assertEqual(toc, "- [Top](#top)\n  - [Sub](#sub)")

    def test_duplicate_slugs(self):
        toc = build_toc([(2, "Same"), (2, "Same")])
        self.assertEqual(toc, "  - [Same](#same)\n  - [Same](#same-1)")

    def test_max_depth(self):
        toc = build_toc([(1, "A"), (3, "B")], max_depth=2)
        self.assertEqual(toc, "- [A](#a)")


class RenderDocumentTests(unittest.TestCase):
    def test_inserts_after_title(self):
        doc = "# Title\n\n## Section\n\nSome text.\n"
        out = render_document(doc)
        self.assertIn("<!-- TOC -->", out)
        self.assertIn("- [Title](#title)", out)
        self.assertIn("  - [Section](#section)", out)

    def test_replaces_existing_toc(self):
        doc = "# T\n<!-- TOC -->\n- old\n<!-- /TOC -->\n\n## Section\n"
        out = render_document(doc)
        self.assertNotIn("old", out)
        self.assertIn("- [Section](#section)", out)
        self.assertEqual(out.count("<!-- TOC -->"), 1)

    def test_idempotent(self):
        doc = "# T\n\n## One\n\n### Two\n"
        once = render_document(doc)
        twice = render_document(once)
        self.assertEqual(once, twice)


if __name__ == "__main__":
    unittest.main()
