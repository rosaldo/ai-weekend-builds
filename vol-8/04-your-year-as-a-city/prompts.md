# Prompts: Your Year as a City

Every prompt from the [README](README.md), in order. Each one asks the agent to
look first and holds back the next step, for the reason in the
[build guide](../BUILD-GUIDE.md).

## Prompt 1: Start

```
I want to walk through my year as a city. The starter is in this folder:
import_year.py, viewer/index.html, sample-data/, and SPEC.md.

Read them first. Then run the import on the sample calendar and notes with the
command from the README, and check the totals it prints against the ones in
SPEC.md. If they match, help me export my own calendar and run the import on
it. Print totals only, never the names or titles of my events. Do not change
the viewer until I have seen my own year in it.
```

## Prompt 2: Check the totals

```
Here are the totals my import printed: {paste them}
And here is what I know about my year: {two or three facts, such as the week I
moved, or the month I had no meetings}

Tell me which totals look wrong and the most likely reason for each one:
recurring events, time zones, all day events, photos without a date, or my own
name counted as a person. Give me one small check per suspicion. Do not change
the code yet.
```

## Prompt 3: Decide what a heavy week is

```
In viewer/index.html the function load(week) decides how tall a building is.
Ask me three questions about what made a week heavy for me this year, then
propose new weights and tell me, in one sentence each, what would grow and
what would shrink. Change only that function, and keep the old weights in a
comment so I can compare.
```

## Tuning

- **It wants to connect to your calendar account**: add "I download the export
  myself. The script reads files only."
- **It opens the photos to describe them**: add "date and location only."
- **It adds a framework**: add "one HTML file, three.js from the CDN, no build
  step."
- **It smooths over an empty week**: add "an empty week stays an empty lot."

## A note on privacy

A calendar is a list of the people in your life and where you met them. Paste
totals into a cloud assistant, never the `.ics` file or your own `year.json`.
