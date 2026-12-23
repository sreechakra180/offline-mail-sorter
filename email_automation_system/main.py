"""Offline demo: read sample messages, sort them and write reply drafts. Nothing is sent.

    python main.py               all messages
    python main.py --drafts      also print the drafts
"""
import argparse
import json
from pathlib import Path

from core.security import mask
from tasks.task_dispatcher import Dispatcher

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description="Sort messages and write reply drafts")
    parser.add_argument("--file", type=Path, default=HERE / "dataset" / "examples" / "gmail_examples.json")
    parser.add_argument("--drafts", action="store_true", help="print the full drafts")
    args = parser.parse_args()

    data = json.loads(args.file.read_text(encoding="utf-8"))
    dispatcher = Dispatcher(data["notes"])
    for message in data["messages"]:
        result = dispatcher.process(message)
        print(f"{message['subject']}  ({mask(message['from'])})")
        if result["action"] == "spam folder":
            print(f"   spam folder: {', '.join(result['reasons'])}\n")
            continue
        print(f"   {result['label']}, {result['priority']} priority: {result['summary']}")
        print(f"   {result['action']}" + (f", based on the note '{result['source']}' (match {result['match']})" if result["source"] else ": no matching note") + "\n")
        if args.drafts:
            print("\n".join("      " + line for line in result["draft"].splitlines()) + "\n")


if __name__ == "__main__":
    main()
