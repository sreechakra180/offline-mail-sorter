import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from applications.gmail import labeler, spam_detection, summarization
from core.security import mask
from tasks.task_dispatcher import Dispatcher

DATA = json.loads((ROOT / "dataset" / "examples" / "gmail_examples.json").read_text(encoding="utf-8"))


class MailTests(unittest.TestCase):
    def test_spam_needs_more_than_one_weak_sign(self):
        self.assertFalse(spam_detection.check({"subject": "Urgent question", "body": "Can we talk?"})["spam"])
        self.assertTrue(spam_detection.check({"subject": "You won a prize", "body": "Send your password"})["spam"])

    def test_labels(self):
        self.assertEqual(labeler.label({"subject": "Invoice", "body": "I was charged twice"}), {"label": "billing", "priority": "high"})
        self.assertEqual(labeler.label({"subject": "Hello", "body": "Nice website"})["label"], "general")

    def test_summary_prefers_the_question(self):
        self.assertEqual(summarization.summarize("Hi. I ordered a lamp. Where is it?"), "Where is it?")
        self.assertEqual(summarization.summarize(""), "")

    def test_mask(self):
        self.assertEqual(mask("asha@example.com 98765 43210"), "a***@example.com [number]")

    def test_every_sample_ends_as_expected(self):
        dispatcher = Dispatcher(DATA["notes"])
        for message in DATA["messages"]:
            with self.subTest(message["subject"]):
                self.assertEqual(dispatcher.process(message)["action"], message["expected"])


if __name__ == "__main__":
    unittest.main()
