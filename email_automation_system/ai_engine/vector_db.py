"""Small text search over company notes (TF-IDF). It runs offline and needs no database."""
import math
import re
from collections import Counter


COMMON = set("and are can for from has have hello how not our please that the there this was we what when where will with would you your".split())


def tokens(text):
    return [w for w in re.findall(r"[a-z0-9]{3,}", text.lower()) if w not in COMMON]


class NoteStore:
    def __init__(self, notes):
        self.notes = notes
        counts = [Counter(tokens(n["title"] + " " + n["text"])) for n in notes]
        seen = Counter(word for c in counts for word in c)
        self.idf = {word: math.log(1 + len(notes) / n) for word, n in seen.items()}
        self.vectors = [self._vector(c) for c in counts]

    def _vector(self, counts):
        v = {w: n * self.idf.get(w, 0.0) for w, n in counts.items()}
        size = math.sqrt(sum(x * x for x in v.values())) or 1.0
        return {w: x / size for w, x in v.items()}

    def search(self, text, minimum=0.15):
        """Return (note, score) for the best note, or (None, score) when nothing is close enough."""
        query = self._vector(Counter(tokens(text)))
        scores = [sum(x * v.get(w, 0.0) for w, x in query.items()) for v in self.vectors]
        if not scores:
            return None, 0.0
        best = max(range(len(scores)), key=scores.__getitem__)
        return (self.notes[best] if scores[best] >= minimum else None), scores[best]
