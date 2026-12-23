"""Pick the sentence that carries the request."""
import re


def summarize(body, limit=90):
    sentences = [s.strip() for s in re.split(r"(?<=[.?!])\s+", body) if s.strip()]
    if not sentences:
        return ""
    asks = [s for s in sentences if s.endswith("?") or re.search(r"\b(please|need|want|can you)\b", s, re.I)]
    text = (asks or sentences)[0]
    return text if len(text) <= limit else text[: limit - 3].rstrip() + "..."
