# SPEC: Unpack a Codebase

The spec the starter code was written from. Paste it into your assistant with
the first prompt in [prompts.md](prompts.md), or change it first.

## One sentence

Point it at any repo and walk through the code as a building, with a plain note
in every room that says what the file is for.

## Inputs

- A folder with Python, TypeScript or JavaScript files, ideally a git repo
- Sample data: `sample-data/map.json`, an invented repo that is already mapped

## Outputs

- `map.json`: `repo`, `start_here` (five files), `nodes` (`id`, `folder`,
  `language`, `loc`, `external`, `imported_by`, `explanation`, `hash`) and
  `edges` (`from`, `to`)
- `viewer/index.html`: rooms sized by `loc`, doors, notes, and a search box

## Out of scope

- Calls between functions. This maps files only
- Connections over the network, such as a website calling an API
- Changing anything in the repo

## Constraints

- Runs where: local by default. The cloud is one flag, `-c`, and it prints a
  warning before it sends anything
- Python 3.9+, standard library only
- Model: `gemma3:4b` through Ollama, changeable with `-m`
- three.js 0.160.0 from jsdelivr, no other library and no build step
- `loc` counts lines that are not blank
- Files over 400 KB, minified files and type declarations are skipped

## Milestones

### M1: The graph
- Build: file list and import parsing
- Acceptance check: `python3 unpack.py . -n -o self.json`, run in this folder,
  prints `1 files, 0 imports`

### M2: Doors you can trust
- Build: resolving relative imports, package imports and `@/` aliases
- Acceptance check: on a repo I know, five imports picked at random match the
  real files

### M3: Notes
- Build: one call to Ollama per file, saved after each one
- Acceptance check: `python3 unpack.py . -o self.json` writes one explanation,
  and running it again finishes without calling the model

### M4: The building
- Build: `viewer/index.html`
- Acceptance check: the sample shows `14 rooms, 21 doors`, and clicking
  `api/models.py` shows its note and five files under "Imported by"

### M5: Search
- Build: the search box
- Acceptance check: typing `basket` and pressing Enter opens
  `web/src/Basket.tsx`

## Done means

- [ ] Every acceptance check passes
- [ ] One repo I did not know, mapped, and one real task finished in it
- [ ] Ten notes checked against the code, with the number that were wrong
