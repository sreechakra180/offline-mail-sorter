# Demo script: Mail Assistant

Video: [watch the video](https://sreechakra180.github.io/project-videos/offline-mail-sorter/) (3:01, 1080p)

| Time | On screen | Narration |
|---|---|---|
| 0:00 | Forgot your password? You must be spam. | I wrote a normal customer message with the words password and immediately. The spam check added up its points, and put it in spam. |
| 0:08 | The same question, again | Where is my order? A support team reads this question fifty times a day. |
| 0:12 | The same question, again | This assistant sorts the messages and writes a draft. A person reads it, and decides. |
| 0:19 | What it can do | These are the main features. Finds spam and says why. Label and priority. |
| 0:25 | What it can do | Also: drafts based on company notes. Asks a person when unsure. |
| 0:30 | Architecture | First, each message goes through a spam check. |
| 0:34 | Architecture | Then it gets a label, and the best note from the company is searched. |
| 0:38 | Architecture | From the note comes the draft. |
| 0:41 | One run, step by step | Here is one run, step by step. Read a message. Check for spam. Set label and priority. |
| 0:48 | One run, step by step | Then: search the notes. Write a draft or ask a person. |
| 0:53 | How the code is organised | The code has 5 main parts: start, steps, note search, spam and tests. |
| 0:59 | How the code is organised | The best place to start reading is the first one. Its job: runs the demo. |
| 1:04 | Four messages | Two questions fit to a note, so they get a draft. |
| 1:08 | Four messages | The prize message is spam, and you see all the reasons. |
| 1:12 | Four messages | For the school visit, there is no note. So it does not invent an answer, and asks a person. |
| 1:18 | Finding the right note | Rare words count more than common ones. That is how refund finds the refund rules. |
| 1:24 | Finding the right note | If nothing is close enough, it returns nothing. That is better than a bad draft. |
| 1:30 | Spam, with reasons | Each rule gives points, and three points mean spam. |
| 1:34 | Spam, with reasons | So one word alone is never enough. |
| 1:37 | Three harder cases | But look at the second one. A real customer forgot the password, and needs help fast. This lands in spam. |
| 1:44 | Three harder cases | And the false parcel message gets through. |
| 1:48 | Tests | Five tests pass. The customer from before should become number six. |
| 1:53 | The order of the steps | One short function shows the whole way of a message. If it is spam, nothing else happens. |
| 1:59 | The order of the steps | Without a fitting note, the action is: ask a person. So nobody gets an invented answer. |
| 2:05 | Why keep it this simple? | Each step is a small file, so you can change one without touching the others. |
| 2:10 | Design choices | Why is it built this way? Works offline and explains its decisions. |
| 2:15 | Design choices | Another choice: it writes drafts, it never sends. |
| 2:19 | Size and tools | It is built with Python and standard library. |
| 2:23 | Size and tools | In total, it has about 1,176 lines of code in 59 files, and 5 automated tests. |
| 2:31 | What a reviewer should know | Do not hide suspicious mail. Mark it, so a person can still see it. |
| 2:36 | What a reviewer should know | It is not connected to a real mailbox yet. The messages are samples. |
| 2:41 | What a reviewer should know | About forty five other files are still empty. Remove them, or finish them. |
| 2:47 | Run it yourself | To run it yourself, there are two commands. You find them in the README. |
| 2:52 | Run it yourself | Its status today: completed core, offline demo. |
| 2:56 | Closing card | Next: read a real mailbox, but only read. |

<!-- detailed-video:end -->
