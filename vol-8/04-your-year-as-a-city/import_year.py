#!/usr/bin/env python3
"""A calendar export, a photo folder and a notes folder become year.json.

    python3 import_year.py 2025 -c calendar.ics -p ~/Pictures/2025 -n ~/notes -m "My Name"

Every source is optional. This script has no network code in it, so nothing is
uploaded. Photos are opened only to read their EXIF date and location, and notes
are never opened at all, because the date is in the file name.
"""
import argparse
import json
import re
import sys
from collections import Counter
from datetime import date, datetime, timedelta
from pathlib import Path

PHOTOS = {".jpg", ".jpeg", ".heic", ".heif", ".tif", ".tiff", ".png"}
NOTES = {".md", ".txt", ".org", ".rtf", ".docx", ".pdf"}
NOTE_DATE = re.compile(r"(?<!\d)(20\d\d)[-_. ]?([01]\d)[-_. ]?([0-3]\d)(?!\d)")
# "Lunch with Maya", "1:1 with Ana Costa and Leo"
WITH = re.compile(r"\b[Ww]ith\s+([A-Z][\w'-]+(?:\s+[A-Z][\w'-]+)?(?:\s*(?:,|&|and)\s*[A-Z][\w'-]+(?:\s+[A-Z][\w'-]+)?)*)")


# ===== calendar =====

def people_in(event, me):
    """Attendees by name, plus names in titles such as "Lunch with Maya"."""
    guests = event.get("ATTENDEE", [])
    if not isinstance(guests, list):
        guests = [guests]
    names = []
    for guest in guests:
        name = str(getattr(guest, "params", {}).get("CN", "")).strip().strip('"')
        if not name or "@" in name:     # no name given, so make one from the address
            address = re.sub(r"(?i)^mailto:", "", name or str(guest))
            name = re.sub(r"[._]+", " ", address.split("@")[0]).title()
        names.append(name)
    match = WITH.search(str(event.get("SUMMARY", "")))
    if match:
        names += re.split(r"\s*(?:,|&|\band\b)\s*", match.group(1))
    return {n.strip() for n in names if n.strip() and n.strip().lower() not in me}


def read_calendar(path, first, last, me):
    """Return events per day, meeting spans, and people per day."""
    import icalendar
    import recurring_ical_events
    calendar = icalendar.Calendar.from_ical(path.read_bytes())
    events, spans, people = Counter(), [], []
    # The library turns "every Tuesday until June" into each Tuesday, with the exceptions.
    for event in recurring_ical_events.of(calendar).between(first, last + timedelta(days=1)):
        if str(event.get("STATUS", "")).upper() == "CANCELLED":
            continue
        start = event.get("DTSTART").dt
        end = event.get("DTEND").dt if event.get("DTEND") else start
        timed = isinstance(start, datetime)
        if timed and start.tzinfo:
            start = start.astimezone()      # one clock for everything: this computer's
        if isinstance(end, datetime) and end.tzinfo:
            end = end.astimezone()
        day = start.date() if timed else start
        if not first <= day <= last:
            continue
        names = people_in(event, me)
        events[day] += 1
        people += [(day, name) for name in names]
        if timed and names and isinstance(end, datetime) and end > start:
            spans.append((start.replace(tzinfo=None), end.replace(tzinfo=None)))
    return events, spans, people


def meeting_hours(spans):
    """Two meetings at the same time are one hour of your life, so overlaps are merged."""
    hours, busy_until = Counter(), None
    for start, end in sorted(spans):
        begin = max(start, busy_until) if busy_until else start
        if end > begin:
            hours[start.date()] += (end - begin).total_seconds() / 3600
            busy_until = end
    return hours


# ===== photos =====

def degrees(parts, ref):
    d, m, s = (float(x) for x in parts)
    value = d + m / 60 + s / 3600
    if value != value:      # some cameras write 0/0, which is not a number
        raise ValueError("no location")
    return -value if ref in ("S", "W") else value


def read_photos(folder, first, last):
    from PIL import Image
    try:
        import pillow_heif
        pillow_heif.register_heif_opener()
    except ImportError:
        print("pillow-heif is not installed, so HEIC photos are skipped")
    photos, places, undated = Counter(), [], 0
    for path in folder.rglob("*"):
        if path.suffix.lower() not in PHOTOS or path.name.startswith("."):
            continue
        try:
            with Image.open(path) as image:     # reads the header, never the picture itself
                exif = image.getexif()
                taken = exif.get_ifd(0x8769).get(0x9003) or exif.get(0x0132)
                gps = exif.get_ifd(0x8825)
            day = datetime.strptime(str(taken)[:10], "%Y:%m:%d").date()
        except Exception:       # no EXIF, a broken file, a screenshot
            undated += 1
            continue
        if not first <= day <= last:
            continue
        photos[day] += 1
        try:
            # One decimal place is about 11 km, enough for a city and too coarse for a home.
            places.append((day, (round(degrees(gps[2], gps[1]), 1), round(degrees(gps[4], gps[3]), 1))))
        except (KeyError, TypeError, ValueError, ZeroDivisionError):
            pass
    if undated:
        print(f"{undated} images had no readable date and were left out")
    return photos, places


# ===== notes =====

def read_notes(folder, first, last):
    notes = Counter()
    for path in folder.rglob("*"):
        match = NOTE_DATE.search(path.name)
        if path.suffix.lower() not in NOTES or not match:
            continue
        try:
            day = date(*map(int, match.groups()))
        except ValueError:
            continue
        if first <= day <= last:
            notes[day] += 1
    return notes


# ===== weeks =====

def build_weeks(year, events, hours, photos, places, notes, people):
    """ISO weeks run Monday to Sunday and belong to the month that holds their Thursday."""
    def total(counter, days):
        return sum(counter[d] for d in days)

    weeks, monday = [], date.fromisocalendar(year, 1, 1)
    while monday.isocalendar()[0] == year:
        days = {monday + timedelta(days=i) for i in range(7)}
        names = Counter(name for day, name in people if day in days)
        spots = Counter(spot for day, spot in places if day in days)
        weeks.append({
            "week": len(weeks) + 1,
            "start": monday.isoformat(),
            "month": (monday + timedelta(days=3)).month,
            "events": total(events, days),
            "meeting_hours": round(total(hours, days), 1),
            "photos": total(photos, days),
            "notes": total(notes, days),
            "people": [name for name, _ in names.most_common(5)],
            "places": [{"lat": lat, "lon": lon, "photos": n}
                       for (lat, lon), n in spots.most_common(3)],
        })
        monday += timedelta(days=7)
    return weeks


def main():
    parser = argparse.ArgumentParser(description="Turn a year of your own data into year.json")
    parser.add_argument("year", type=int)
    parser.add_argument("-c", dest="calendar", type=Path, help="calendar export, .ics")
    parser.add_argument("-p", dest="photos", type=Path, help="folder of photos")
    parser.add_argument("-n", dest="notes", type=Path, help="folder of notes with dates in the file names")
    parser.add_argument("-m", dest="me", action="append", default=[],
                        help="your own name as the calendar writes it, repeat for more")
    parser.add_argument("-o", dest="out", type=Path, default=Path("year.json"))
    args = parser.parse_args()
    if not (args.calendar or args.photos or args.notes):
        sys.exit("give me at least one of -c, -p or -n")
    for path in (args.calendar, args.photos, args.notes):
        if path and not path.expanduser().exists():
            sys.exit(f"not found: {path}")

    first = date.fromisocalendar(args.year, 1, 1)
    last = date.fromisocalendar(args.year + 1, 1, 1) - timedelta(days=1)
    events, spans, people = Counter(), [], []
    photos, places, notes = Counter(), [], Counter()
    if args.calendar:
        me = {name.lower() for name in args.me}
        events, spans, people = read_calendar(args.calendar.expanduser(), first, last, me)
    if args.photos:
        photos, places = read_photos(args.photos.expanduser(), first, last)
    if args.notes:
        notes = read_notes(args.notes.expanduser(), first, last)

    weeks = build_weeks(args.year, events, meeting_hours(spans), photos, places, notes, people)
    args.out.write_text(json.dumps({"year": args.year, "weeks": weeks}, indent=1, ensure_ascii=False),
                        encoding="utf-8")
    empty = sum(1 for w in weeks if not (w["events"] or w["photos"] or w["notes"]))
    print(f"{len(weeks)} weeks, {sum(w['events'] for w in weeks)} events, "
          f"{sum(w['meeting_hours'] for w in weeks):.1f} hours in meetings, "
          f"{sum(w['photos'] for w in weeks)} photos, {sum(w['notes'] for w in weeks)} notes, "
          f"{empty} empty weeks")
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
