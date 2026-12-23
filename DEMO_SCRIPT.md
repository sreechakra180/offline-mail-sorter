# Demo script: Mail Assistant

Video: [watch the video](https://sreechakra180.github.io/project-videos/offline-mail-sorter/) (2:46, 1080p)

| Time | On screen | Narration |
|---|---|---|
| 0:00 | The same question, again | Where is my order? A support team reads this question fifty times a day. |
| 0:04 | The same question, again | This assistant sorts the messages and writes a draft. A person reads it, and decides. |
| 0:10 | What it can do | These are the main features. Finds spam and says why. Label and priority. |
| 0:16 | What it can do | Also: drafts based on company notes. Asks a person when unsure. |
| 0:21 | Architecture | First, each message goes through a spam check. |
| 0:25 | Architecture | Then it gets a label, and the best note from the company is searched. |
| 0:29 | Architecture | From the note comes the draft. |
| 0:31 | One run, step by step | Here is one run, step by step. Read a message. Check for spam. Set label and priority. |
| 0:38 | One run, step by step | Then: search the notes. Write a draft or ask a person. |
| 0:43 | How the code is organised | The code has 5 main parts: start, steps, note search, spam and tests. |
| 0:49 | How the code is organised | The best place to start reading is the first one. Its job: runs the demo. |
| 0:55 | Four messages | Two questions fit to a note, so they get a draft. |
| 0:58 | Four messages | The prize message is spam, and you see all the reasons. |
| 1:02 | Four messages | For the school visit, there is no note. So it does not invent an answer, and asks a person. |
| 1:08 | Finding the right note | Rare words count more than common ones. That is how refund finds the refund rules. |
| 1:13 | Finding the right note | If nothing is close enough, it returns nothing. That is better than a bad draft. |
| 1:19 | Spam, with reasons | Each rule gives points, and three points mean spam. |
| 1:23 | Spam, with reasons | So one word alone is never enough. |
| 1:26 | Three harder cases | But look at the second one. A real customer forgot the password, and needs help fast. This lands in spam. |
| 1:33 | Three harder cases | And the false parcel message gets through. |
| 1:36 | Tests | Five tests pass. The customer from before should become number six. |
| 1:41 | The order of the steps | One short function shows the whole way of a message. If it is spam, nothing else happens. |
| 1:46 | The order of the steps | Without a fitting note, the action is: ask a person. So nobody gets an invented answer. |
| 1:53 | Why keep it this simple? | Each step is a small file, so you can change one without touching the others. |
| 1:58 | Design choices | Why is it built this way? Works offline and explains its decisions. |
| 2:02 | Design choices | Another choice: it writes drafts, it never sends. |
| 2:06 | Size and tools | It is built with Python and standard library. |
| 2:09 | Size and tools | In total, it has about 1,176 lines of code in 59 files, and 5 automated tests. |
| 2:17 | What a reviewer should know | Do not hide suspicious mail. Mark it, so a person can still see it. |
| 2:22 | What a reviewer should know | It is not connected to a real mailbox yet. The messages are samples. |
| 2:27 | What a reviewer should know | About forty five other files are still empty. Remove them, or finish them. |
| 2:32 | Run it yourself | To run it yourself, there are two commands. You find them in the README. |
| 2:37 | Run it yourself | Its status today: completed core, offline demo. |
| 2:41 | Closing card | Next: read a real mailbox, but only read. |

<!-- detailed-video:end -->
