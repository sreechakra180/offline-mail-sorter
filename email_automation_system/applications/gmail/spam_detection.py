"""Rule-based spam score. Every point has a reason, so a person can check the decision."""
import re

RULES = [
    (r"\b(won|winner|prize|lottery)\b", 2, "promises a prize"),
    (r"\b(password|otp|bank details|card number)\b", 2, "asks for secret details"),
    (r"\b(urgent|immediately|within 24 hours)\b", 1, "creates pressure"),
    (r"https?://\d+\.\d+\.\d+\.\d+", 2, "links to a bare IP address"),
    (r"!{3,}", 1, "uses many exclamation marks"),
]
LIMIT = 3


def check(message):
    text = f"{message['subject']} {message['body']}"
    hits = [(points, reason) for pattern, points, reason in RULES if re.search(pattern, text, re.I)]
    score = sum(points for points, _ in hits)
    return {"spam": score >= LIMIT, "score": score, "reasons": [reason for _, reason in hits]}
