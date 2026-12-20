import unittest
from logic import LABELS, MAX_CHARS, format_prediction, validate_input

class ValidationTests(unittest.TestCase):
    def test_valid_input(self):
        self.assertEqual(validate_input("  I forgot my password. "), "I forgot my password.")
    def test_limit(self):
        self.assertEqual(len(validate_input("a" * MAX_CHARS)), MAX_CHARS)
        with self.assertRaises(ValueError):
            validate_input("a" * (MAX_CHARS + 1))
    def test_empty(self):
        for invalid in ("", "   ", None):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                validate_input(invalid)
    def test_private_information(self):
        for invalid in ("Please email example@example.com", "Call +1 555 123 4567", "password: sample-secret", "card: 4111 1111 1111 1111"):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                validate_input(invalid)
    def test_routing(self):
        labels = list(LABELS)
        route, scores = format_prediction({"labels": labels, "scores": [.75, .10, .08, .04, .03]})
        self.assertEqual(route, "Billing and payments")
        self.assertEqual(len(scores), 5)
    def test_uncertain_routing(self):
        labels = list(LABELS)
        route, _ = format_prediction({"labels": labels, "scores": [.43, .41, .07, .05, .04]})
        self.assertIn("Human review", route)

if __name__ == "__main__":
    unittest.main()
