# SPEC: Flight Recorder

The spec the starter code was written from. Paste it into your assistant with
the first prompt in [prompts.md](prompts.md), or change it first.

## One sentence

Every step my agent takes is written to a file while it happens, so when a run
goes wrong I can scrub back to the moment it did.

## Inputs

- One JSON object on stdin per event, in the shape Claude Code hooks send:
  `session_id`, `hook_event_name`, `cwd`, `transcript_path`, and per event
  `prompt`, `tool_name`, `tool_input`, `tool_use_id`, `tool_response`, `error`
  or `last_assistant_message`
- Sample data: `sample-data/session.jsonl`, an invented run of 18 events

## Outputs

- `recorder/sessions/<session-id>.jsonl`, one line per event: `ts`, `event`,
  `tool`, `call`, `input`, `files`, `ok`, `result_size`, `result`, `context`
- `viewer/index.html`: a timeline of any such file

## Out of scope

- Blocking or changing what the agent does. This only watches
- Uploading, syncing or sharing recordings
- Catching files changed inside shell commands

## Constraints

- Runs where: local only, no network code
- Python 3.9+, standard library only. The viewer is one file of plain JavaScript
- The recorder always exits 0 and never prints, whatever goes wrong
- Inputs and results are cut short, and strings that look like keys are hidden
- `context` is `null` when the size cannot be found

## Milestones

### M1: One line
- Build: `record.py` for one event
- Acceptance check: the `echo` command in step 2 of the README adds one line to
  `recorder/sessions/test.jsonl` with `"tool": "Read"` and
  `"files": ["README.md"]`, and prints nothing

### M2: It never gets in the way
- Build: error handling
- Acceptance check: `echo nonsense | python3 recorder/record.py; echo $?` prints
  only `0`, and `recorder/sessions/errors.log` has a new line

### M3: The viewer, on the sample
- Build: `viewer/index.html`
- Acceptance check: the sample opens as `10 steps, 1 failed`, and the context
  label says `48,300 at the peak`

### M4: A real session
- Build: the hooks in `.claude/settings.json`
- Acceptance check: after one small task, the session's file starts with
  `UserPromptSubmit`, ends with `Stop`, and opens in the viewer

### M5: A failure
- Build: nothing new
- Acceptance check: ask the agent to run `ls no-such-folder`. The recording has
  a `PostToolUseFailure` line and the viewer shows a red tick

## Done means

- [ ] Every acceptance check passes
- [ ] One full day of my own work recorded without noticing it
- [ ] One failed run where I can name the step that caused it
