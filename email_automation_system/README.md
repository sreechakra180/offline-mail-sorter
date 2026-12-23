# Mail Assistant

<!-- demo-kit:generated -->

Sorts messages and writes reply drafts for a person to check.

## Why it exists

Support teams answer the same questions every day, and important messages get lost between spam and small talk.

## Features

- Finds spam and says why
- Label and priority
- Drafts based on company notes
- Asks a person when unsure

## Tech stack

Python, standard library

## Project structure

| Path | Purpose |
|---|---|
| `main.py` | Runs the demo |
| `tasks/task_dispatcher.py` | Order of the work |
| `ai_engine/vector_db.py` | Finds the best note |
| `applications/gmail/spam_detection.py` | Rules with reasons |
| `tests/test_gmail.py` | Five tests |

## Setup and run

```
python main.py --drafts
python -m unittest tests.test_gmail
```

**Demo video:** https://sreechakra180.github.io/project-videos/offline-mail-sorter/
