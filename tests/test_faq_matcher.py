import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from faq_matcher import FAQMatcher  # noqa: E402


class FAQMatcherTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.matcher = FAQMatcher.from_json()

    def assert_best_category(self, query, category):
        match = self.matcher.best_match(query)
        self.assertIsNotNone(match, f"No confident match for: {query}")
        self.assertEqual(match.faq.category, category)
        return match

    def test_admission_paraphrase(self):
        match = self.assert_best_category("How can I get admission?", "Admissions")
        self.assertIn("admission process", match.faq.question.lower())

    def test_fees_paraphrase(self):
        match = self.assert_best_category(
            "I want to submit my tuition payment. What should I do?", "Fees"
        )
        self.assertIn("pay", match.faq.question.lower())

    def test_hostel_paraphrase(self):
        match = self.assert_best_category(
            "I need dormitory accommodation. How do I apply?", "Hostel"
        )
        self.assertIn("hostel room", match.faq.question.lower())

    def test_library_paraphrase(self):
        match = self.assert_best_category(
            "Can I issue a book for a few days?", "Library"
        )
        self.assertIn("borrow", match.faq.question.lower())

    def test_unrelated_question_is_rejected(self):
        self.assertIsNone(
            self.matcher.best_match("Who won the cricket match yesterday?")
        )

    def test_empty_input_is_rejected(self):
        with self.assertRaises(ValueError):
            self.matcher.search("   ")

    def test_top_matches_are_ordered(self):
        matches = self.matcher.search("How can I apply for admission?", top_k=3)
        self.assertEqual(len(matches), 3)
        scores = [match.score for match in matches]
        self.assertEqual(scores, sorted(scores, reverse=True))

    def test_admin_add_search_edit_delete_and_reset(self):
        matcher = FAQMatcher.from_json()
        original_count = len(matcher.faqs)
        added = matcher.add_faq(
            "Student Affairs",
            "Where is the student affairs office?",
            "The student affairs office is beside the main administration block.",
            ["student support", "affairs desk"],
        )
        self.assertEqual(len(matcher.faqs), original_count + 1)
        match = matcher.best_match("Where can I find student support?")
        self.assertIsNotNone(match)
        self.assertEqual(match.faq.id, added.id)

        matcher.update_faq(
            added.id,
            "Student Affairs",
            "Where is the student support centre?",
            "The student support centre is beside the main administration block.",
            ["help desk", "student affairs"],
        )
        edited_match = matcher.best_match("Where is the student support centre?")
        self.assertIsNotNone(edited_match)
        self.assertEqual(edited_match.faq.id, added.id)

        matcher.remove_faq(added.id)
        self.assertEqual(len(matcher.faqs), original_count)
        self.assertNotIn(added.id, {faq.id for faq in matcher.faqs})

        matcher.add_faq("Test", "Temporary question?", "Temporary answer.")
        matcher.reset_to_base()
        self.assertEqual(len(matcher.faqs), original_count)
        self.assertNotIn("Temporary question?", {faq.question for faq in matcher.faqs})

    def test_admin_validation(self):
        matcher = FAQMatcher.from_json()
        with self.assertRaises(ValueError):
            matcher.add_faq("", "Question?", "Answer.")
        with self.assertRaises(ValueError):
            matcher.add_faq("Category", " ", "Answer.")
        with self.assertRaises(ValueError):
            matcher.add_faq("Category", "Question?", " ")

    def test_dataset_has_expected_coverage(self):
        categories = {faq.category for faq in self.matcher.faqs}
        self.assertGreaterEqual(len(self.matcher.faqs), 30)
        self.assertTrue(
            {
                "Admissions",
                "Fees",
                "Examinations",
                "Hostel",
                "Library",
                "Transport",
                "Scholarships",
                "IT Help Desk",
            }.issubset(categories)
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
