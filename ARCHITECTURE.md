# Architecture: Mail Assistant

## Overview

Support teams answer the same questions every day, and important messages get lost between spam and small talk. Sorts messages and writes reply drafts for a person to check.

## Diagram

```mermaid
flowchart LR
  n0["Message<br/><small>Sample inbox</small>"]
  n1["Spam check<br/><small>Rules with reasons</small>"]
  n2["Label<br/><small>Topic and priority</small>"]
  n3["Note search<br/><small>Best matching note</small>"]
  n4["Draft<br/><small>Checked by a person</small>"]
  n0 --> n1
  n1 --> n2
  n1 --> n3
  n2 --> n4
  n3 --> n4
```

## Components

| Component | Location | Responsibility |
|---|---|---|
| Start | `main.py` | Runs the demo |
| Steps | `tasks/task_dispatcher.py` | Order of the work |
| Note search | `ai_engine/vector_db.py` | Finds the best note |
| Spam | `applications/gmail/spam_detection.py` | Rules with reasons |
| Tests | `tests/test_gmail.py` | Five tests |

## Data flow

1. Read a message
2. Check for spam
3. Set label and priority
4. Search the notes
5. Write a draft or ask a person

## Key design decisions

- Works offline and explains its decisions
- It writes drafts, it never sends

## Limitations and current status

**Status:** Completed core - offline demo

- Not connected to Gmail or Chrome
- Uses rules, not a language model
- About 45 other files in this folder are still empty
- A customer who writes 'Forgot my password, I need it immediately' lands in the spam folder, and a parcel message with a false link does not
