# Vol 8: 5 Builds That Take AI Apart (December 2026)

Each project maps to a part of unpacked, the site that takes AI apart: https://claude.ai/artifact/T3gb7C88WpBysZ7YSdvG9P

5 projects that open something up so you can see inside: an agent's run, a
codebase, your own experience, your year, and an image model. All five come with
starter code, a spec, the prompts and sample data, so you can finish them with an
assistant using the [build guide](BUILD-GUIDE.md).

| # | Project | Status | Difficulty | Time | What you get |
|-|-|-|-|-|-|
| 01 | [Flight Recorder](01-flight-recorder) | Starter code | Medium | 4-6h | A black box for your agent: every step on a timeline you can scrub, so you can see where a run went wrong |
| 02 | [Unpack a Codebase](02-unpack-a-codebase) | Starter code | Medium | 4-6h | Any repo as a building: files are rooms, imports are doors, and a note on each wall says what the room is for |
| 03 | [Your Own Mentor](03-your-own-mentor) | Starter code | Medium | 5-8h | Your own lessons and people, answering your questions on your own laptop, with the file each answer came from |
| 04 | [Your Year as a City](04-your-year-as-a-city) | Starter code | Medium | 5-8h | Your calendar, photos and notes as twelve districts you can walk through |
| 05 | [Train an Image Model](05-train-an-image-model) | Starter code | Advanced | Full day | A small diffusion model trained from scratch on your own photos, from static to pictures |

**Starter code** means the code is in the folder and complete enough to run, and
that I have not run it yet. The numbers in these READMEs are estimates or were
worked out by hand, and each one says which. The acceptance checks in every
`SPEC.md` are how you find out what holds on your machine.

**The keyword for this volume is BUILD.** Comment BUILD on the post and I'll send
you the link to this page.

## Start here: the build guide

[BUILD-GUIDE.md](BUILD-GUIDE.md) is how to turn any of these starters into a
working project with an AI assistant: read the spec first, ask for a plan before
any code, work on one milestone at a time, run the acceptance check after each
one, commit what passes, and always run on the sample data before your own.

## Each project teaches a different concept

- **Trajectories (#1)**: the list of steps behind an answer. When a run fails, the
  cause is usually earlier than the step that broke.
- **Context (#2)**: a repo does not fit in front of a model, so something has to
  choose what goes in. The map shows you that choice.
- **Retrieval (#3)**: the model knows nothing about you, so a search finds the
  right notes and hands them over with your question.
- **Data as a place (#4)**: messy exports become places, sizes and connections,
  and each of those is a decision somebody made.
- **Diffusion (#5)**: learn to remove noise, then start from noise. Most image
  generators are built on that.

## Local vs API, at a glance

**#1 Flight Recorder** is local, with no network code in the recorder. **#3 Your
Own Mentor** is local, with faster-whisper for speech and Gemma through Ollama
for everything else, and its README names what would leave if you swapped in a
cloud model. **#4 Your Year as a City** has no model and its script never uploads
anything. **#5 Train an Image Model** trains on your own GPU or CPU. **#2 Unpack
a Codebase** uses Gemma through Ollama by default and has one clearly marked
cloud option, off unless you ask for it. The viewers in #2 and #4 download
three.js from a CDN and send none of your data. Every README has a table saying
which part runs where.

## Pick one

If your agent says "done" and it is not: start with **#1 Flight Recorder**. The
sample recording takes five minutes to read.

If you just joined a project, or came back to an old one: **#2 Unpack a
Codebase**.

If you keep learning the same lesson twice: **#3 Your Own Mentor**.

If you want something to look at with other people at the end of the year:
**#4 Your Year as a City**.

If you want to know what an image generator does when it "draws":
**#5 Train an Image Model**.

## Want an earlier volume?

[Go back to the root](../README.md), where vol 7 through vol 1 are linked.
