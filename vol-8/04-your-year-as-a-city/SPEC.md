# SPEC: Your Year as a City

The spec the starter code was written from. Paste it into your assistant with
the first prompt in [prompts.md](prompts.md), or change it first.

## One sentence

My calendar, my photos and my notes from one year become a small city I can walk
through, where tall buildings are heavy weeks and streets are people.

## Inputs

- A calendar export, `.ics`, with repeating events
- A folder of photos. Only the EXIF date and location are read
- A folder of notes with a date in each file name. The files are not opened
- Sample data: `sample-data/calendar.ics` (3 entries), `sample-data/notes/`
  (4 files, 3 with a date) and `sample-data/year.json` (a full invented year)

## Outputs

- `year.json`: `year` and `weeks`, and per week `week`, `start`, `month`,
  `events`, `meeting_hours`, `photos`, `notes`, `people` (up to 5) and `places`
  (up to 3)
- `viewer/index.html`: the city

## Out of scope

- Connecting to any account. I download my exports by hand
- Reading what is in a photo or a note
- More than one year at a time

## Constraints

- Runs where: local only, no network code in the script
- Python 3.9+, `icalendar`, `recurring-ical-events`, `Pillow`, `pillow-heif`
- three.js 0.160.0 from jsdelivr, no other library and no build step
- Weeks run Monday to Sunday and belong to the month of their Thursday. Some
  years have 53
- An event is a meeting when it has a time and at least one other person
- Overlapping meetings are counted once
- Locations are rounded to one decimal place

## Milestones

### M1: Totals
- Build: calendar and notes
- Acceptance check: step 2 of the README prints `52 weeks, 6 events, 4.5 hours in
  meetings, 0 photos, 3 notes, 47 empty weeks`

### M2: Photos
- Build: EXIF dates and locations
- Acceptance check: a folder with 10 of my own photos from one week gives
  `10 photos`, and that week in `year.json` has 10

### M3: The city
- Build: districts, blocks, empty lots
- Acceptance check: the sample shows 12 districts and says `52 weeks, 4 empty
  lots`. The tallest building is week 38

### M4: Streets
- Build: people as streets
- Acceptance check: the sample lists 5 people, and choosing Noor leaves only
  Noor's street and weeks lit

### M5: Walking
- Build: arrow keys, and walls you cannot walk through
- Acceptance check: from the middle, holding the up arrow brings me to January

## Done means

- [ ] Every acceptance check passes
- [ ] My own year, with totals I checked for two weeks
- [ ] One thing about my year I had not noticed
