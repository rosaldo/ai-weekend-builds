# Prompts: Your Own Mentor

Every prompt from the [README](README.md), in order. Each one asks the agent to
look first and holds back the next step, for the reason in the
[build guide](../BUILD-GUIDE.md).

## Prompt 1: Start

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

## Prompt 2: Let it interview you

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

## Prompt 3: Check what the splitter made up

```
Here is one transcript and the lesson and people files split.py made from it:
{paste the transcript, then the files}

Go through every sentence in the files and mark it: said in the transcript,
reasonable reading of it, or made up. Then suggest one change to the PROMPT in
split.py that would have prevented the worst of them. Change nothing yet.
```

Three more prompts live in the code, because the scripts send them for you:
`PROMPT` in `split.py`, and `SYSTEM` and `DRAFT` in `mentor.py`. Change `SYSTEM`
first, since it decides how your mentor talks to you.

## Tuning

- **It reaches for a cloud API**: add "localhost only. local_model.py is the one
  file that talks to a model."
- **It wants a vector database**: add "a few hundred notes fit in one JSON file."
- **It gives generic advice**: add "if the sentence would be true for anyone,
  leave it out."
- **It wants to send the messages**: add "drafts only. I send them."

## A note on privacy

These notes are about real people. Prompts 2 and 3 show your words to whichever
assistant you paste them into, so for anything you would not say in public, use
one that runs on your machine.
