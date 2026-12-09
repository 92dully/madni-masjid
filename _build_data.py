"""
Build prayer-times.js — one entry per day with Start (begin) and Jamaat times.

WHERE THE TIMES COME FROM
  - Start times: the same every year, so we reuse the days already in
    prayer-times.js for BEGIN_TIMES_YEAR (2026, originally taken from the
    Glasgow Central Mosque spreadsheet, Hanafi Asr).
    The only difference between years is the clock change (BST). If a date
    is in BST one year but GMT the other, its times are moved by one hour.
  - Jamaat times: copied by hand from the masjid's yearly jamaat image into
    the JAMAAT_RULES lists below.
  - Maghrib Jamaat = Maghrib start time.

HOW TO ADD A NEW YEAR
  1. Copy the 2027 block in JAMAAT_RULES, change the year and type in the
     dates/times from the new jamaat image.
  2. Set YEAR_TO_BUILD to the new year.
  3. Run:   python3 _build_data.py
  Other years already in prayer-times.js are kept exactly as they are.

RULE FORMAT
  ("MM-DD", "HH:MM") means "from this date onwards, jamaat is at this time".
  None means "Refer to Ramadan timetable" (shown as — on the website).
  Days before a list's first date use that list's LAST entry (carried over
  from the end of the previous year).
"""
import json
from datetime import date, timedelta

YEAR_TO_BUILD    = 2027
BEGIN_TIMES_YEAR = 2026
DATA_FILE        = "prayer-times.js"


# ---------------------------------------------------------------------------
# JAMAAT RULES — one block per year, copied from the jamaat timetable image
# ---------------------------------------------------------------------------
JAMAAT_RULES = {

    # 2026 — kept for the record. 2026 data is already in prayer-times.js.
    # Fajr 01:35 from 4 May was confirmed by the masjid (the image said 01:50).
    2026: {
        "fajr": [
            ("01-01", None), ("03-22", "05:30"), ("03-29", "06:00"),
            ("04-07", "05:45"), ("04-12", "05:30"), ("04-18", "05:15"),
            ("04-23", "05:00"), ("05-01", "04:45"), ("05-04", "01:35"),
            ("08-09", "05:00"), ("08-16", "05:15"), ("08-23", "05:30"),
            ("08-31", "05:45"), ("09-08", "06:00"), ("09-16", "06:15"),
            ("09-23", "06:30"), ("10-01", "06:45"), ("10-08", "07:00"),
            ("10-25", "06:45"), ("11-06", "07:00"),
        ],
        "zohar": [("01-01", "13:00"), ("03-29", "14:00"), ("10-25", "13:00")],
        "asr": [
            ("01-19", "15:15"), ("02-03", "15:45"), ("02-16", None),
            ("03-21", "17:30"), ("03-29", "19:00"), ("05-23", "19:15"),
            ("06-27", "20:00"), ("08-10", "19:00"), ("09-03", "18:00"),
            ("09-11", "17:45"), ("10-01", "17:00"), ("10-08", "16:45"),
            ("10-25", "15:15"), ("11-16", "14:45"),
        ],
        "isha": [
            ("01-29", "19:15"), ("02-07", "19:30"), ("02-15", "19:45"),
            ("02-20", None), ("03-20", "20:45"), ("03-29", "22:00"),
            ("04-22", "22:15"), ("05-02", "22:45"), ("05-13", "23:00"),
            ("05-25", "23:15"), ("07-14", "23:00"), ("07-25", "22:45"),
            ("08-04", "22:30"), ("08-13", "22:15"), ("08-29", "22:00"),
            ("09-19", "21:45"), ("09-24", "21:30"), ("09-29", "21:15"),
            ("10-04", "21:00"), ("10-09", "20:45"), ("10-15", "20:30"),
            ("10-21", "20:15"), ("10-25", "19:00"),
        ],
    },

    # 2027 — from "JAMAAT TIMINGS 2027" image.
    # Ramadan start for Asr/Isha isn't printed; 8 Feb 2027 used (expected 1st Ramadan).
    2027: {
        "fajr": [
            ("01-01", None),          # Refer to Ramadan timetable
            ("03-11", "05:45"), ("03-21", "05:30"), ("03-28", "06:00"),
            ("04-07", "05:45"), ("04-12", "05:30"), ("04-18", "05:15"),
            ("04-23", "05:00"), ("05-05", "01:35"), ("08-09", "05:00"),
            ("08-16", "05:15"), ("08-23", "05:30"), ("08-31", "05:45"),
            ("09-08", "06:00"), ("09-16", "06:15"), ("09-23", "06:30"),
            ("10-01", "06:45"), ("10-08", "07:00"), ("10-31", "06:45"),
            ("11-06", "07:00"),
        ],
        # Zohar & Jumu'ah: 1pm, 2pm during BST (28 Mar – 30 Oct), then 1pm
        "zohar": [("01-01", "13:00"), ("03-28", "14:00"), ("10-31", "13:00")],
        "asr": [
            ("01-01", "15:00"), ("01-11", "15:15"), ("02-03", "15:45"),
            ("02-08", None),          # Refer to Ramadan timetable
            ("03-10", "16:45"), ("03-28", "18:30"), ("04-05", "19:00"),
            ("05-15", "19:15"), ("06-26", "20:00"), ("08-09", "19:00"),
            ("09-06", "18:00"), ("09-13", "17:45"), ("10-11", "16:45"),
            ("10-31", "15:15"), ("11-16", "15:00"), ("11-27", "14:45"),
        ],
        "isha": [
            ("01-30", "19:15"),
            ("02-08", None),          # Refer to Ramadan timetable
            ("03-09", "20:45"), ("03-28", "22:00"), ("04-22", "22:15"),
            ("05-02", "22:45"), ("05-13", "23:00"), ("05-25", "23:15"),
            ("07-14", "23:00"), ("07-25", "22:45"), ("08-04", "22:30"),
            ("08-13", "22:15"), ("08-29", "22:00"), ("09-19", "21:45"),
            ("09-24", "21:30"), ("09-29", "21:15"), ("10-04", "21:00"),
            ("10-09", "20:45"), ("10-15", "20:30"), ("10-21", "20:15"),
            ("10-31", "19:00"),
        ],
    },
}


# ---------------------------------------------------------------------------
# HELPERS
# ---------------------------------------------------------------------------
PRAYERS   = ["fajr", "zohar", "asr", "maghrib", "isha"]
DAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday",
             "Friday", "Saturday", "Sunday"]


def jamaat_for(rules, d):
    """Walk the ("MM-DD", time) list and return the time in force on date d."""
    md = d.strftime("%m-%d")
    chosen = rules[-1][1]          # before the first rule: carry over from last year
    for rule_md, value in rules:
        if rule_md <= md:
            chosen = value
        else:
            break
    return chosen


def last_sunday(year, month):
    """UK clocks change on the last Sunday of March and October."""
    d = date(year, month + 1, 1) - timedelta(days=1)   # last day of the month
    while d.weekday() != 6:                              # 6 = Sunday
        d -= timedelta(days=1)
    return d


def is_bst(d):
    return last_sunday(d.year, 3) <= d < last_sunday(d.year, 10)


def shift(time_str, hours):
    """Move an "HH:MM" string by a whole number of hours."""
    if not time_str or hours == 0:
        return time_str
    h, m = map(int, time_str.split(":"))
    return f"{(h + hours) % 24:02d}:{m:02d}"


def load_existing():
    with open(DATA_FILE, encoding="utf-8") as f:
        text = f.read()
    start = text.index("[")
    end   = text.rindex("]") + 1
    return json.loads(text[start:end])


# ---------------------------------------------------------------------------
# BUILD
# ---------------------------------------------------------------------------
def main():
    existing = load_existing()
    rules    = JAMAAT_RULES[YEAR_TO_BUILD]

    # Start times from the template year, looked up by "MM-DD"
    template = {d["date"][5:]: d for d in existing
                if d["date"].startswith(str(BEGIN_TIMES_YEAR))}

    new_days = []
    d = date(YEAR_TO_BUILD, 1, 1)
    while d.year == YEAR_TO_BUILD:
        md  = d.strftime("%m-%d")
        src = template.get(md) or template["02-28"]   # 29 Feb in leap years

        # Was the template day in BST? Zohar in Glasgow starts at 12:xx in GMT
        # and 13:xx in BST, so this reads it straight from the data (safer than
        # guessing, because the spreadsheet's clock-change day isn't always exact).
        src_was_bst = src["zohar_begin"] >= "13:00"

        # +1 hour if this date is BST now but was GMT in the template year (or -1 the other way)
        hours = int(is_bst(d)) - int(src_was_bst)

        day = {"date": d.isoformat(), "day": DAY_NAMES[d.weekday()]}
        for p in PRAYERS:
            begin = shift(src[p + "_begin"], hours)
            day[p + "_begin"] = begin
            day[p + "_jamaat"] = begin if p == "maghrib" else jamaat_for(rules[p], d)
            if p == "fajr":
                day["sunrise"] = shift(src["sunrise"], hours)
        new_days.append(day)
        d += timedelta(days=1)

    # Keep every other year as it is, replace this year, sort by date
    kept = [x for x in existing if not x["date"].startswith(str(YEAR_TO_BUILD))]
    all_days = sorted(kept + new_days, key=lambda x: x["date"])

    with open(DATA_FILE, "w", encoding="utf-8") as f:
        f.write("window.PRAYER_TIMES_DATA = " + json.dumps(all_days, indent=2) + ";\n")

    print(f"Built {YEAR_TO_BUILD}: {len(new_days)} days. "
          f"File now covers {all_days[0]['date']} to {all_days[-1]['date']}.")


if __name__ == "__main__":
    main()
