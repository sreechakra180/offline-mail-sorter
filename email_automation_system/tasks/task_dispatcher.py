"""Send one message through every step."""
from ai_engine.vector_db import NoteStore
from applications.gmail import composition, labeler, spam_detection, summarization


class Dispatcher:
    def __init__(self, notes):
        self.store = NoteStore(notes)

    def process(self, message):
        spam = spam_detection.check(message)
        if spam["spam"]:
            return {"action": "spam folder", **spam}
        note, score = self.store.search(f"{message['subject']} {message['body']}")
        return {
            "action": "draft" if note else "ask a person",
            **labeler.label(message),
            "summary": summarization.summarize(message["body"]),
            "source": note["title"] if note else None,
            "match": round(score, 2),
            "draft": composition.draft(message, note),
        }
