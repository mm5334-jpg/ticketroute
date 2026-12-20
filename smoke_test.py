"""Test the bundled model without contacting Hugging Face."""
import math
from app import classify, get_classifier
from logic import LABELS
get_classifier()
examples = [
    "My subscription was charged twice this month.",
    "The app crashes whenever I try to upload a photograph.",
    "I cannot sign in because I forgot my password.",
    "Does your software support multiple languages?",
]
for example in examples:
    route, scores = classify(example)
    assert set(scores) == set(LABELS.values()), (route, scores)
    assert all(0 <= score <= 1 for score in scores.values())
    assert math.isclose(sum(scores.values()), 1, abs_tol=0.001), scores
    print(f"Example: {example}\nRoute: {route}\nScores: {scores}\n")
assert classify("")[1] == {}
assert classify("x" * 801)[1] == {}
assert classify("My email is test@example.com")[1] == {}
print("Model smoke test passed.")
