# 02: Unpack a Codebase

**Status: starter code, not run yet.** The script, the viewer and an invented
map are in this folder. I wrote them and read them through, and I have not run
them, so nothing on this page is a measurement. The checks in
[SPEC.md](SPEC.md) are how you find out whether they hold on your repo.

Your first week in a new codebase usually goes to opening files at random until
a shape appears. This draws the shape first. Every file is a room, sized by its
lines of code, every import is a door, and when you click a room there is a note
on the wall that tells you what it is for.

| Difficulty | Time | Suggested stack |
|-|-|-|
| Medium | 4-6h | Python (standard library only), Ollama with Gemma, three.js |

## What you will have at the end

- `unpack.py`: walks a repo, reads the imports of Python, TypeScript and
  JavaScript files, asks a model for two plain sentences about each file, and
  writes `map.json`
- `viewer/index.html`: the building, in 3D. Click a room to read its note,
  search for a word, follow a door to the next room
- A short list of the files to open first, worked out from the imports

## What you will learn, and why it matters

- **Dependency graphs**: who imports whom says more about a project than its
  folders do. The file that everything imports is the one you break most easily
- **What an agent opens first**: it faces the same problem you do on day one, so
  once you see the map you can see why it reads what it reads
- **Context as a budget**: a repo does not fit in front of a model, so somebody
  has to choose what goes in. Two sentences per file is one way to choose

## Prerequisites

- Python 3.9+, no packages
- [Ollama](https://ollama.com) and `ollama pull gemma3:4b` (about 3.3 GB). With
  16 GB of memory or more you can try `gpt-oss:20b` (about 14 GB)
- A browser with internet access, because the viewer loads three.js from a CDN
- A repo you want to understand
- No API key, unless you choose the cloud option

## What runs where

| Part | Runs where |
|-|-|
| Finding files and imports | 100% local. Your repo is read, never changed |
| Explanations, the default | 100% local, Ollama on `localhost` |
| Explanations with `-c` | **CLOUD.** The first 6,000 characters of every file go to Anthropic, along with file names |
| The viewer | Local. It downloads three.js from jsdelivr and sends nothing from your map |

Check whether you are allowed to use `-c` before you point it at a repo from
work.

## How it works

```
your repo
   |
   |  git ls-files, keep .py .ts .tsx .js .jsx
   v
parse imports          Python with ast, the rest with a pattern
   |
   |  "./api" in web/src/Menu.tsx  =>  web/src/api.ts
   v
graph                  files are nodes, imports are edges
   |
   |  one file at a time, with the names of its neighbors
   v
Gemma, two sentences   what it does, and why the project needs it
   |
   v
map.json               => viewer/index.html
```

## Start with this prompt

Paste this into Claude Code or Codex, opened in this folder:

```
I want to see any codebase as a building: files are rooms, imports are doors,
and each room has a note on the wall that explains it. The starter is in this
folder: unpack.py, viewer/index.html, sample-data/map.json, and SPEC.md.

Read all four first. Then run unpack.py on {path to a repo I know well} with
-n, so no model is involved, and check five of its imports against the real
files by hand. Show me those five: the import line, the file it points to, and
whether the map agrees. Do not add the explanations until I confirm the doors
are right.
```

## Build it

### Step 1: Walk through the sample

```
python3 -m http.server 8000
```

Open `http://localhost:8000/viewer/`. The sample loads by itself: an invented
bakery with 14 rooms and 21 doors. You can also open `viewer/index.html`
directly and pick `sample-data/map.json` with the button.

### Step 2: Map a repo you know, without a model

```
python3 unpack.py ~/code/my-repo -n
```

Start with one you know well, because then you can tell when a door is wrong.
It prints the number of files and imports, and the five files to open first.

### Step 3: Add the notes

```
ollama pull gemma3:4b
python3 unpack.py ~/code/my-repo
```

It saves after every file, so you can stop it and run it again. Files that have
not changed keep their note.

### Step 4: Check ten notes

Open ten rooms and compare each note with the file. A small model describes what
it sees well and guesses at why it matters, so the second sentence is the one to
check.

### Step 5: Use the map for a real task

Take a repo you do not know and let the agent plan from the map:

```
Here is the map of a repo I have never worked in: {path to map.json}
My task there: {one sentence}

Using only the map, before you open any file, give me:
1. the five files you would open, in order, with one reason each
2. the files that look relevant and that you would leave closed, and why
3. what you would write down from each file so you can close it again

Then open them one at a time. After each one, tell me whether the note in the
map was right, and whether your order changed.
```

### Step 6: Fix the doors that are missing

Every project has its own import habits, and the script knows the common ones:

```
The map is missing doors. In {file}, this import does not resolve:
{paste the import line}

Work out why: a path alias, a workspace package, a source root the script does
not know, or something else. Fix that one case in unpack.py with the smallest
change that works, and show me the number of imports before and after. Do not
restructure the script.
```

## How an agent decides what to open first

It starts with almost nothing: your request, its instructions file, and maybe a
list of folders. So it does what you would do. It searches for a word from your
request, opens the best looking match, and follows the imports from there.

That works when the name in your request is the name in the code. When it is
not, the agent opens the wrong file with full confidence, and everything after
that builds on it. A map helps because it can choose from what files do, and
not only from what they are called.

**What to carry in context** is the second choice. Everything it opens stays in
front of it and takes up space, so a good agent keeps three things: the file it
is changing, the shapes that file depends on, and one line about each neighbor.
The rest it can open again. That is what `map.json` is for: 14 files of the
sample are 1,327 lines of code, and their notes are 28 sentences.

When you onboard yourself, use the same rule. Read one entry point and the file
with the most doors, and take the note for everything else.

## The sample data

`sample-data/map.json` is an invented bakery: a Python API, a nightly job and a
small website in TypeScript. The website and the API are not connected by any
door, and that is correct. They talk over the network, and an import graph
cannot see that.

## Verify checklist

- [ ] The sample opens with `14 rooms, 21 doors`
- [ ] Searching for "price" lights up the rooms that mention it
- [ ] `unpack.py -n` on your repo finds a number of files you believe
- [ ] Five imports checked by hand are right
- [ ] Ten notes checked by hand, and you know how many were wrong
- [ ] A second run with nothing changed does not call the model

## Extend it

- Color the rooms by how often they changed in the last 90 days, from `git log`.
  The large, busy ones are where the bugs are
- Add another language: one function that takes a file and returns its imports
- Put `map.json` in front of your agent at the start of a session, and compare
  which files it opens with and without it
- Draw the network doors too, by matching the addresses the website calls with
  the ones the API serves

## Common pitfalls

- **An empty page.** The viewer needs internet access once for three.js.
- **A room with no doors.** It may be an entry point, a file a framework loads by
  name, or an import the script could not resolve. Prompt 3 is for the last one.
- **Files are missing.** Only files that git tracks are included, when the folder
  is a git repo. Add new files to git first.
- **Believing the notes.** They are a guess by a small model that read the first
  6,000 characters. Use them to decide what to open, then read the file.

## Files

- `unpack.py`: files, imports, notes, `map.json`
- `viewer/index.html`: the building, in one file
- `sample-data/map.json`: an invented repo with 14 files
- [SPEC.md](SPEC.md): the spec, with acceptance checks
- [prompts.md](prompts.md): every prompt on this page

## Made by

[@qendresahhoti](https://instagram.com/qendresahhoti) on Instagram, [@qbuilder](https://tiktok.com/@qbuilder) on TikTok.
