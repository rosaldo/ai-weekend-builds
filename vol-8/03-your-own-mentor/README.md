# 03: Your Own Mentor

**Status: starter code, smoke tested.** Every check in [SPEC.md](SPEC.md) passed
on my laptop, with `gemma3:4b`, the invented notes and a 40-second recording read
by a computer voice. It has not been tested on a real person's notes or voice.

The best advice for your next hard week is often something you already learned
and forgot, or someone you already know and have not called. You talk about your
work, your laptop writes it down, and it becomes two folders: lessons and
people. Then you ask a question, and a local model answers from those files and
tells you which one it used. When the answer involves a person, it also drafts
the message to them.

| Difficulty | Time | Suggested stack |
|-|-|-|
| Medium | 5-8h | Python, faster-whisper, Ollama with Gemma and EmbeddingGemma |

## What you will have at the end

- `transcribe.py`: recordings become text, on your machine
- `split.py`: text becomes one markdown file per lesson and one per person
- `mentor.py`: a conversation in your terminal that answers from those files,
  cites them, and saves a draft message when a person comes up
- Two folders of plain markdown that stay useful even if you delete the scripts

## What you will learn, and why it matters

- **Retrieval**: a model knows nothing about your life, so the script finds the
  five notes closest to your question and hands them over with it. Most tools
  that "chat with your documents" work this way
- **Citations as a check**: an answer that names its file can be verified in ten
  seconds, and one that does not is a guess you have to trust
- **Structured output**: `split.py` gives the model a shape to fill in, so the
  reply can be saved as a file without cleaning it up first
- **Stopping before the action**: it drafts and never sends. That line between
  preparing and doing is the most useful one you can draw for any agent

## Prerequisites

- Python 3.9+
- `faster-whisper`, for transcription. The package is small, around 1 MB, and
  what it depends on brings that to a few hundred MB. The `small.en` speech model
  is about 480 MB and downloads the first time you run it
- [Ollama](https://ollama.com), then `ollama pull gemma3:4b` (about 3.3 GB) and
  `ollama pull embeddinggemma` (about 620 MB). With 16 GB of memory or more you
  can try `gpt-oss:20b` (about 14 GB)
- A way to record yourself. The voice memo app on your phone is enough
- No API key

The sizes are approximate, so check them before you download on a phone
connection.

## What runs where

| Part | Runs where |
|-|-|
| Transcription | 100% local, faster-whisper on your CPU |
| Splitting, search, answers, drafts | 100% local, Ollama on `localhost` |
| Your notes | Markdown files on your disk, ignored by git |
| Sending a message | Nowhere. You copy the draft and send it yourself |

**With the default setup nothing leaves the machine.** The internet is only used
to download the models.

If you change `local_model.py` to call a cloud model, this is what would leave:

- from `split.py`, the full text of every transcript, once
- from `mentor.py`, each question, the last few turns, and the five files it
  found, with the names and contact details of people who never agreed to that
- from the search step, if you move that too, every note you have

Your recordings would still stay, because only the text is sent.

## How it works

```
recordings/monday.m4a
   |   transcribe.py, faster-whisper
   v
transcripts/monday.txt
   |   split.py, Gemma fills in a fixed shape
   v
lessons/*.md      people/*.md
   |   mentor.py: EmbeddingGemma turns each file into numbers, once
   v
your question  =>  the 5 closest files  =>  Gemma answers and cites them
                                               |
                             a person is named in the answer?
                                               |
                                               v
                             drafts/2026-12-12-ilse-varga.md, not sent
```

## Start with this prompt

Paste this into Claude Code or Codex, opened in this folder:

```
I am building a mentor that runs on my own laptop and answers from my own
experience. The starter is in this folder: transcribe.py, split.py, mentor.py,
local_model.py, the two _template.md files, and SPEC.md.

Read them first. Then take me through the sample data, one step at a time:
run mentor.py with -d sample-data and ask it "a client wants a date today, what
do I do?". Check that the answer cites a file that exists and says what the
answer claims. Do not touch my own recordings, and do not add any network call
beyond localhost. Stop after the sample works and tell me what you saw.
```

## Build it

### Step 1: Talk to the sample first

```
ollama pull gemma3:4b
ollama pull embeddinggemma
python3 mentor.py -d sample-data
```

The sample is an invented person with two lessons and two colleagues. Ask "a
client wants a date today, what do I do?" and see whether it cites
`lessons/never-give-a-date-in-the-meeting.md`. If it names Ilse, there is a
draft in `sample-data/drafts/`.

### Step 2: Set up transcription

```
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Step 3: Record twenty minutes

Walk and talk about one project: what went wrong, what you would do
differently, who helped. Put the file in `recordings/`, then:

```
python3 transcribe.py
```

If you would rather type, let your assistant interview you. If that assistant
runs in the cloud, your answers go there, so use a local one when that matters:

```
Interview me so that my mentor has something to work with. Ask me one question
at a time and wait for my answer. Cover: a project that went wrong, a decision
I would make differently, the best advice I ever got at work, and three people
I learned from.

For each person ask what they are good at, where we worked together, how to
reach them, and the last thing we did together. When I say "stop", write my
answers as plain text to transcripts/interview-1.txt, in my words, with nothing
added. Do not summarize.
```

### Step 4: Split it into lessons and people

```
python3 split.py
```

It never overwrites a file, so you can correct anything by hand. When a person
comes up again, their file gets one more line.

### Step 5: Correct what it wrote

This is the step that decides whether the mentor is any good, because everything
it says later comes from these files. Use an invented transcript, or a local
assistant, when you paste into this one:

```
Here is one transcript and the lesson and people files split.py made from it:
{paste the transcript, then the files}

Go through every sentence in the files and mark it: said in the transcript,
reasonable reading of it, or made up. Then suggest one change to the PROMPT in
split.py that would have prevented the worst of them. Change nothing yet.
```

You can also write files yourself. Copy [people/_template.md](people/_template.md)
or [lessons/_template.md](lessons/_template.md), and rename the copy.

### Step 6: Ask it something real

```
python3 mentor.py
```

After every answer it prints the files it read. If it cites one it was never
given, it warns you.

## Verify checklist

- [ ] The sample question is answered with a citation that opens
- [ ] A question the notes cannot answer gets "I do not know" and a question back
- [ ] A recording becomes a transcript with the Wi-Fi off, once the speech model
      is downloaded
- [ ] Five files from your own transcript, read and corrected
- [ ] An answer about a person leaves a file in `drafts/` marked `not sent`
- [ ] `git status` shows none of your own notes

## Extend it

- Ask it once a week who you have not talked to in six months, and let it draft
  three messages
- Add a `decisions/` folder, with what you expected next to what happened
- Compare `gemma3:4b` and `gpt-oss:20b` on the same ten questions, and count the
  citations that hold up
- Let it argue with you: one line in `SYSTEM` that asks for the lesson that goes
  against what you want to do

## Common pitfalls

- **It says your notes do not cover something they do.** Before answering, it asks
  the model whether the notes are about your question, because without that step
  it stretched a lesson about deadlines into advice on hiring. The check got 10 of
  10 test questions right, and it will still be wrong sometimes. Ask again with
  the word you used in the note.
- **It invents a memory.** Read the files it lists under the answer. If the claim
  is in none of them, lower the temperature or try a larger model.
- **Names come out misspelled.** The speech model has never met your colleagues.
  Fix the transcript before you split it, or you will get two files for one
  person.
- **Every answer sounds the same.** With ten notes, five are always retrieved.
  It gets better as the folder grows.
- **An old answer after you changed a file.** Notes are read when it starts, so
  restart `mentor.py`.
- **Recording other people.** In many places you need their consent, and it is
  the decent thing anyway. Talk about your own work, on your own.

## Files

- `transcribe.py`, `split.py`, `mentor.py`: the three steps
- `local_model.py`: the only file that talks to a model
- `people/_template.md`, `lessons/_template.md`: the shape of a note
- `recordings/`, `transcripts/`, `drafts/`: empty, waiting for yours
- `sample-data/`: an invented transcript, two lessons, two people
- [SPEC.md](SPEC.md): the spec, with acceptance checks
- [prompts.md](prompts.md): every prompt on this page

## Made by

[@qendresahhoti](https://instagram.com/qendresahhoti) on Instagram, [@qbuilder](https://tiktok.com/@qbuilder) on TikTok.
