import unittest

from search import BM25, NO_ANSWER, checked_answer, passages


class SearchTests(unittest.TestCase):
    def test_sections_preserve_line_numbers_and_fenced_headings(self):
        content = "# Install\nUse pip.\n~~~bash\n# comment\n~~~\n\n# Usage\nRun the app."
        first, second = passages("setup.md", content)
        self.assertEqual((first.heading, first.start, first.end), ("Install", 1, 5))
        self.assertEqual((second.heading, second.start, second.end), ("Usage", 7, 8))

    def test_search_ranks_relevant_passage_and_handles_no_match(self):
        index = BM25(passages("setup.md", "# Install dependencies\nRun pip.\n# Usage\nStart the app."))
        self.assertEqual(index.search("How do I install dependencies?")[0].heading, "Install dependencies")
        self.assertEqual(index.search("Where are the penguins?"), [])

    def test_citations_are_required_and_checked(self):
        self.assertEqual(checked_answer("Run pip. [1]", 1), "Run pip. [1]")
        self.assertEqual(checked_answer(NO_ANSWER, 1), NO_ANSWER)
        for bad in ("Run pip.", "Run pip. [2]", "Run pip. [0]", "Run pip. [1]\nExtra claim"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                checked_answer(bad, 1)


if __name__ == "__main__":
    unittest.main()
