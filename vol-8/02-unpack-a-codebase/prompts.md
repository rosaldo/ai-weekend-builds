# Prompts: Unpack a Codebase

Every prompt from the [README](README.md), in order. Each one asks the agent to
look first and holds back the next step, for the reason in the
[build guide](../BUILD-GUIDE.md).

## Prompt 1: Start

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

## Prompt 2: Plan a task from the map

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

## Prompt 3: Fix a missing door

```
The map is missing doors. In {file}, this import does not resolve:
{paste the import line}

Work out why: a path alias, a workspace package, a source root the script does
not know, or something else. Fix that one case in unpack.py with the smallest
change that works, and show me the number of imports before and after. Do not
restructure the script.
```

The script also sends its own prompt, once per file. It is the `PROMPT` text at
the top of `unpack.py`, and it is worth editing: ask for the thing you always
want to know about a file.

## Tuning

- **It opens every file "to be thorough"**: add "you have room for five files.
  Choose them from the map."
- **It rewrites the parser with a library**: add "standard library only, and fix
  one import at a time."
- **The notes all sound the same**: add an example of a good one to `PROMPT`.

## A note on privacy

The default keeps your code on your machine. Your coding assistant is separate:
if it runs in the cloud, then what it opens goes there too.
