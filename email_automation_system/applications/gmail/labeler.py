"""Give each message one label and a priority, based on key words."""
import re

LABELS = {
    "billing": r"\b(invoice|refund|payment|charged|bill)\b",
    "delivery": r"\b(delivery|parcel|shipping|arrive|tracking|order)\b",
    "support": r"\b(error|broken|not working|crash|log ?in|reset)\b",
    "meeting": r"\b(meeting|schedule|calendar|available|call)\b",
}
HIGH = r"\b(urgent|today|asap|twice|broken|cannot)\b"


def label(message):
    text = f"{message['subject']} {message['body']}"
    counts = {name: len(re.findall(pattern, text, re.I)) for name, pattern in LABELS.items()}
    best = max(counts, key=counts.get)
    return {"label": best if counts[best] else "general", "priority": "high" if re.search(HIGH, text, re.I) else "normal"}
