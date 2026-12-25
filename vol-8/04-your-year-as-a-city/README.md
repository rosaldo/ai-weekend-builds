# 04: Your Year as a City

**Status: starter code, not run yet.** The import script, the viewer and an
invented year are in this folder. I wrote them and read them through, and I have
not run them, so nothing on this page is a measurement. The checks in
[SPEC.md](SPEC.md) are how you find out whether they hold on your data.

You already have a record of your year, spread over a calendar, a camera roll
and a notes folder, and nobody reads a calendar export for pleasure. This turns
it into a place. Twelve districts stand in a ring, one per month. Every week is
a building, and the heavier the week, the taller it is. The people who kept
coming back are streets, and the weeks where nothing was recorded are empty
lots. Then you walk through it.

| Difficulty | Time | Suggested stack |
|-|-|-|
| Medium | 5-8h | Python, icalendar, Pillow, three.js |

## What you will have at the end

- `import_year.py`: reads a calendar export, the dates and locations of your
  photos, and the dates in your note names, and writes `year.json`
- `viewer/index.html`: the city, in 3D. Look at it from above, hover for the
  details of a week, pick a person to light up their street, or walk with the
  arrow keys

## What you will learn, and why it matters

- **Turning messy data into one shape**: three sources that agree on nothing
  become 52 rows with the same fields. Most data work is this step, and the
  chart at the end is the easy part
- **Choosing what a number looks like**: whether an hour of meetings weighs more
  than twenty photos is your decision, and the skyline changes with it. Every
  chart you have ever read contains a choice like that
- **What data leaves out**: an empty lot means nothing was recorded. It may have
  been the best week of your year

## Prerequisites

- Python 3.9+ and the packages in `requirements.txt`
- A calendar export as an `.ics` file. Google Calendar and Apple Calendar both
  have one in their settings or their File menu
- A folder of original photos. Copies sent through a messaging app have usually
  lost their date
- Notes with dates in their names, such as `2025-03-05 planning.md`
- A browser with internet access, because the viewer loads three.js from a CDN
- No API key and no model

You need one of the three sources, and the rest can wait.

## What runs where

| Part | Runs where |
|-|-|
| Calendar, photos, notes | 100% local. Photos are opened for their date and location only, and notes are never opened |
| `year.json` | A local file, ignored by git |
| The viewer | Local. It downloads three.js from jsdelivr and sends nothing from your year |

**The import script never uploads anything.** There is no network code in it.
Photo locations are rounded to one decimal place, about 11 km, so the file knows
the city and not the street. It does hold the names of people you met, so think
before you share a screenshot with labels on it.

## How it works

```
calendar.ics          photos/               notes/
events, guests        EXIF date, place      dates in file names
     |                     |                     |
     +=====================+=====================+
                           |  import_year.py
                           v
year.json    one row per week: events, meeting_hours, photos,
             notes, people, places
                           |
                           v
viewer       month            =>  district in the ring
             week             =>  block
             load             =>  height of the building
             a shared name    =>  street between two weeks
             nothing recorded =>  empty lot
```

## Start with this prompt

Paste this into Claude Code or Codex, opened in this folder:

```
I want to walk through my year as a city. The starter is in this folder:
import_year.py, viewer/index.html, sample-data/, and SPEC.md.

Read them first. Then run the import on the sample calendar and notes with the
command from the README, and check the totals it prints against the ones in
SPEC.md. If they match, help me export my own calendar and run the import on
it. Print totals only, never the names or titles of my events. Do not change
the viewer until I have seen my own year in it.
```

## Build it

### Step 1: Walk through the sample

```
python3 -m http.server 8000
```

Open `http://localhost:8000/viewer/`. The sample is an invented year with 52
weeks, 4 empty lots and 5 people. Press an arrow key to start walking and Escape
to go back up. You can also open `viewer/index.html` directly and pick
`sample-data/year.json` with the button.

### Step 2: Import the small sample

```
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 import_year.py 2025 -c sample-data/calendar.ics \
  -n sample-data/notes -o my-year.json
```

It should end with these totals, which I worked out by hand from the two sources:

```
52 weeks, 6 events, 4.5 hours in meetings, 0 photos, 3 notes, 47 empty weeks
```

The calendar holds only three entries. One repeats four times, and two overlap
by half an hour, which is why it is 4.5 hours and not 5.

### Step 3: Import your own year

```
python3 import_year.py 2025 -c calendar.ics -p ~/Pictures/2025 \
  -n ~/notes -m "Your Name"
```

`-m` is your own name the way your calendar writes it, because without it the
longest street in the city is you.

### Step 4: Check the totals against your memory

```
Here are the totals my import printed: {paste them}
And here is what I know about my year: {two or three facts, such as the week I
moved, or the month I had no meetings}

Tell me which totals look wrong and the most likely reason for each one:
recurring events, time zones, all day events, photos without a date, or my own
name counted as a person. Give me one small check per suspicion. Do not change
the code yet.
```

### Step 5: Decide what a heavy week is

Open `my-year.json` or `year.json` in the viewer. If the tallest building is not
the week you would have named, the weights are wrong for you:

```
In viewer/index.html the function load(week) decides how tall a building is.
Ask me three questions about what made a week heavy for me this year, then
propose new weights and tell me, in one sentence each, what would grow and
what would shrink. Change only that function, and keep the old weights in a
comment so I can compare.
```

## How messy data becomes a place

There are only three questions, and they work for any data you want to walk
through.

**What is a place?** Something you want to be able to go back to. Here it is the
week, because a day is too small to remember and a month hides everything. Weeks
do not fit into months, so each one belongs to the month that holds its
Thursday, which is also how the calendar standard counts them.

**What is a size?** The one number you want to notice from far away. Four counts
have to become one height, so `load` adds them up with weights: an hour in a
meeting is 1, an event or a note is 0.5, and a photo is 0.05. Those numbers are
opinions, and they sit in one function so you can disagree.

**What is a connection?** Something two places share. The same name in two weeks
draws a street between them, so a person you met every week becomes a main road,
and someone you saw twice, in March and in October, becomes one long line across
the middle of the city.

The messy part is everything before that. Meetings overlap, repeat and get
canceled. Photos lose their dates. Your own name is on every invitation. Each of
those has one rule in the script, with a comment that says why.

## Verify checklist

- [ ] The sample opens with 52 weeks and 4 empty lots
- [ ] Step 2 prints exactly the line above
- [ ] Your own totals look right for two weeks you remember well
- [ ] Your own name is not a street
- [ ] The arrow keys walk, and you cannot walk through a building
- [ ] Hovering over a building shows its week

## Extend it

- Two cities side by side, this year and last year
- Light the windows by hour, so late meetings glow
- Color the districts by where you were, from the `places` in each week
- Let a local model (Gemma through Ollama) write one sentence per district from
  the totals, with no names in the prompt

## Common pitfalls

- **Far too many events.** Shared and subscribed calendars, such as holidays, are
  often in the same export. Export one calendar at a time.
- **Photos are missing.** Screenshots, edited copies and anything sent through a
  chat app often have no date. The script tells you how many it left out.
- **HEIC photos are skipped.** `pillow-heif` is missing, so install the
  requirements again.
- **The same person has two streets.** "Ana" in a title and "Ana Costa" on an
  invitation are two names to the script. Merge them in `year.json`.
- **An empty page.** The viewer needs internet access once for three.js.

## Files

- `import_year.py`: three sources in, `year.json` out
- `viewer/index.html`: the city, in one file
- `sample-data/year.json`: an invented year, ready to walk through
- `sample-data/calendar.ics` and `sample-data/notes/`: small inputs with known
  totals
- [SPEC.md](SPEC.md): the spec, with acceptance checks
- [prompts.md](prompts.md): every prompt on this page

## Made by

[@qendresahhoti](https://instagram.com/qendresahhoti) on Instagram, [@qbuilder](https://tiktok.com/@qbuilder) on TikTok.
