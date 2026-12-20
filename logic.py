"""Pure input validation and routing result formatting (no storage)."""
import re

MAX_CHARS = 800
MIN_SCORE = 0.40
MIN_MARGIN = 0.08
LABELS = {
    "billing or payment issue": "Billing and payments",
    "technical problem or software error": "Technical support",
    "account access or password problem": "Account access",
    "question about a product or service": "Product and service questions",
    "other customer support request": "General support",
}
_EMAIL = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I)
_PHONE = re.compile(r"(?<!\w)(?:\+?\d[\s().-]*){8,}(?!\w)")
_SECRET = re.compile(r"\b(?:password|passcode|api[ _-]?key|token|pin)\s*[:=]\s*\S+", re.I)

def validate_input(message):
    """Return a cleaned message; reject invalid or likely identifying data."""
    if not isinstance(message, str) or not message.strip():
        raise ValueError("Enter a short, anonymized English support message.")
    if len(message) > MAX_CHARS:
        raise ValueError(f"Message exceeds the {MAX_CHARS}-character limit.")
    if _EMAIL.search(message) or _PHONE.search(message) or _SECRET.search(message):
        raise ValueError("Remove email addresses, phone or card numbers, and credentials.")
    return message.strip()

def format_prediction(result):
    """Convert ranked model scores into a human-readable route and score map."""
    ranked = sorted(zip(result["labels"], result["scores"]), key=lambda item: item[1], reverse=True)
    scores = {LABELS[label]: float(score) for label, score in ranked}
    top_label, top_score = ranked[0]
    margin = top_score - ranked[1][1] if len(ranked) > 1 else 1.0
    if top_score < MIN_SCORE or margin < MIN_MARGIN:
        route = "Human review recommended (uncertain classification)"
    else:
        route = LABELS[top_label]
    return route, scores
