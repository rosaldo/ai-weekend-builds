# SPEC: Your Own Mentor

The spec the starter code was written from. Paste it into your assistant with
the first prompt in [prompts.md](prompts.md), or change it first.

## One sentence

I talk about my work, and later a model on my own laptop answers my questions
from what I said, shows me where it got it, and drafts a message to the person
who could help.

## Inputs

- `recordings/`: audio files from any phone
- `transcripts/`: plain text, from the script or typed by hand
- `people/` and `lessons/`: markdown in the shape of each `_template.md`
- Sample data: `sample-data/`, one invented transcript, two lessons, two people

## Outputs

- `transcripts/<recording>.txt` with a time at the start of each line
- One file per lesson and one per person, each naming its source
- Answers in the terminal with citations such as `[lessons/example.md]`
- `drafts/<date>-<person>.md`, marked `not sent`
- `index.json`: the numbers the search uses, rebuilt when a note changes

## Out of scope

- Sending anything to anyone
- Recording meetings or other people
- A web interface

## Constraints

- Runs where: local only. `localhost` is the only host in the code
- Transcription: `faster-whisper` with `small.en`, on the CPU
- Models: `gemma3:4b` for text and `embeddinggemma` for search, through Ollama
- A file that exists is never overwritten. A known person gets one more note
- Details the transcript does not contain stay empty, contact details above all
- My own notes are ignored by git

## Milestones

### M1: Answers from the sample
- Build: search and the chat loop
- Acceptance check: `python3 mentor.py -d sample-data`, asked "a client wants a
  date today, what do I do?", cites
  `lessons/never-give-a-date-in-the-meeting.md`

### M2: It admits what it does not know
- Build: the system prompt
- Acceptance check: asked "what did I learn about hiring?", it says the notes do
  not cover it and asks one question back

### M3: Drafts
- Build: finding people in the answer, and the draft
- Acceptance check: asked "who could help me with a slow database?", it names
  Ilse, and a file ending in `ilse-varga.md` appears in `sample-data/drafts/`

### M4: Splitting
- Build: `split.py`
- Acceptance check: copy `sample-data/transcripts/` alone to a new folder and run
  `python3 split.py -d` on it. It writes at least two lessons and two people, and
  "How to reach them" is empty for both, because the transcript never says

### M5: Transcription
- Build: `transcribe.py`
- Acceptance check: a one-minute recording becomes a text file, and running it
  again prints `nothing new in recordings/`

## Done means

- [ ] Every acceptance check passes
- [ ] Ten questions of my own, with every citation opened
- [ ] One draft that I edited and sent myself
