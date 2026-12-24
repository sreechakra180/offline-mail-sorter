# Mail Assistant

Sorts messages and writes reply drafts for a person to check.

<!-- demo:start -->
[![Watch the demo of Mail Assistant](https://sreechakra180.github.io/project-videos/offline-mail-sorter/thumb.jpg)](https://sreechakra180.github.io/project-videos/offline-mail-sorter/)

**[Watch the video](https://sreechakra180.github.io/project-videos/offline-mail-sorter/)** (3:01, AI voice) · [Google Drive](https://drive.google.com/file/d/1nCqs9YFJZ4yBuL1FzfovZl0FEe3EuUWE/view) · **[MP4 file](https://sreechakra180.github.io/project-videos/offline-mail-sorter/video.mp4)** · [Architecture](./ARCHITECTURE.md) · [Narration script](./DEMO_SCRIPT.md)

**Status:** Completed core - offline demo
<!-- demo:end -->

## The problem

Support teams answer the same questions every day, and important messages get lost between spam and small talk.

## What it does

- Finds spam and says why
- Label and priority
- Drafts based on company notes
- Asks a person when unsure

## How it works

```mermaid
flowchart LR
    n00["Message<br/>Sample inbox"]
    n10["Spam check<br/>Rules with reasons"]
    n20["Label<br/>Topic and priority"]
    n21["Note search<br/>Best matching note"]
    n30["Draft<br/>Checked by a person"]
    n00 --> n10
    n10 --> n20
    n10 --> n21
    n20 --> n30
    n21 --> n30
```

| Part | Where | What it does |
|---|---|---|
| Start | `email_automation_system/main.py` | Runs the demo |
| Steps | `email_automation_system/tasks/task_dispatcher.py` | Order of the work |
| Note search | `email_automation_system/ai_engine/vector_db.py` | Finds the best note |
| Spam | `email_automation_system/applications/gmail/spam_detection.py` | Rules with reasons |
| Tests | `email_automation_system/tests/test_gmail.py` | Five tests |

## Design decisions

- Works offline and explains its decisions
- It writes drafts, it never sends

## Run it

```
cd email_automation_system
python main.py --drafts
python -m unittest tests.test_gmail
```

## Built with

Python, standard library

## Known limits

- Not connected to Gmail or Chrome
- Uses rules, not a language model
- About 45 other files in this folder are still empty
