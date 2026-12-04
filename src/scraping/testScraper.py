# from bs4 import BeautifulSoup
# import requests
# import csv

# url = "https://books.toscrape.com"
# response =  requests.get(url)

# print(response.status_code)

# soup = BeautifulSoup(response.text, "html.parser")
# books = soup.find_all("article", class_= "product_pod")

# for book in books:
#     title = book.h3.a["title"]
#     price = book.find("p", class_="price_color").text
#     print(f"{title} - {price}")

# with open("books.csv", "w", newline="") as f:
#     writer = csv.writer(f)
#     writer.writerow(["Title", "Price"])

#     for book in books:
#         title = book.h3.a["title"]
#         price = book.find("p", class_="price_color").text
#         writer.writerow([title, price])

"""Pull sections (CRN, instructors, meeting days/times, building/room) from Purdue's
public Banner class search. No login is used or needed.

Usage:
    python banner_sections.py -sem "Spring 2027" -subjects AAE,MA
    python banner_sections.py -sem "Spring 2027" -subjects AAE --raw   # also save one raw section to inspect

Output: sections_<term>.json  (one record per section)
Untested against the live site. Field names follow standard Banner 9 ("meetingsFaculty");
if meetings come out empty, open raw_sample.json (--raw) and adjust flatten() to match.
"""
import argparse
import json
import re
import sys
import time
import requests

BASE = "https://apps.mypurdue.purdue.edu/StudentRegistrationSsb/ssb/"
HEADERS = {"User-Agent": "my-schedule-tool (student project)"}
PAGE = 100
DELAY = 0.5  # seconds between requests
CAMPUS = "PWL"  # West Lafayette
DAYS = [("monday", "M"), ("tuesday", "T"), ("wednesday", "W"), ("thursday", "R"),
        ("friday", "F"), ("saturday", "S"), ("sunday", "U")]


def call(session, endpoint, method="GET", **kwargs):
    r = session.request(method, BASE + endpoint, timeout=30, **kwargs)
    r.raise_for_status()
    time.sleep(DELAY)
    return r.json()


def lookup(session, endpoint, **params):
    """Term/subject lists use one-based page numbers."""
    rows, offset, seen = [], 1, set()
    while True:
        page = call(session, "classSearch/" + endpoint,
                    params={**params, "searchTerm": "", "offset": offset, "max": PAGE})
        if not page:
            return rows
        if page[0]["code"] in seen:  # server ignored the offset; stop instead of looping forever
            raise ValueError(f"Repeated page from {endpoint}")
        seen.update(row["code"] for row in page)
        rows.extend(page)
        offset += 1


def get_term_code(name):
    with requests.Session() as s:
        s.headers.update(HEADERS)
        for term in lookup(s, "getTerms"):
            if re.sub(r"\s*\(View Only\)\s*$", "", term["description"], flags=re.I).strip() == name:
                return term["code"]
    raise ValueError(f"Term {name!r} not found")


def get_subject_codes(term_code):
    with requests.Session() as s:
        s.headers.update(HEADERS)
        return [row["code"] for row in lookup(s, "get_subject", term=term_code)]


def get_sections(term_code, subject):
    # Banner ties search state to a session cookie, so use a fresh session per subject.
    with requests.Session() as s:
        s.headers.update(HEADERS)
        call(s, "term/search", method="POST", params={"mode": "search"}, data={"term": term_code})
        rows = []
        while True:
            page = call(s, "searchResults/searchResults", params={
                "txt_subject": subject, "txt_term": term_code, "txt_campus": CAMPUS,
                "pageOffset": len(rows), "pageMaxSize": PAGE,
                "sortColumn": "subjectDescription", "sortDirection": "asc"})
            if page.get("success") is not True:
                raise ValueError(f"Search failed for {subject}")
            data = page.get("data") or []
            rows.extend(data)
            if len(rows) >= int(page["totalCount"]) or not data:
                return rows


def hhmm(value):
    return f"{value[:2]}:{value[2:]}" if value and len(value) == 4 else value


def flatten(section):
    meetings = []
    for mf in section.get("meetingsFaculty") or []:
        mt = mf.get("meetingTime") or {}
        meetings.append({
            "days": "".join(letter for key, letter in DAYS if mt.get(key)),
            "begin": hhmm(mt.get("beginTime")),
            "end": hhmm(mt.get("endTime")),
            "building": mt.get("buildingDescription") or mt.get("building"),
            "room": mt.get("room"),
            "start_date": mt.get("startDate"),
            "end_date": mt.get("endDate"),
            "type": mt.get("meetingTypeDescription") or mt.get("meetingType"),
        })
    return {
        "crn": section.get("courseReferenceNumber"),
        "subject": section.get("subject"),
        "number": section.get("courseNumber"),
        "title": section.get("courseTitle"),
        "section": section.get("sequenceNumber"),
        "schedule_type": section.get("scheduleTypeDescription"),
        "credits": section.get("creditHours") if section.get("creditHours") is not None else section.get("creditHourLow"),
        "instructors": [p["displayName"].strip() for p in section.get("faculty") or [] if p.get("displayName")],
        "meetings": meetings,
        "enrollment": section.get("enrollment"),
        "capacity": section.get("maximumEnrollment"),
        "seats_available": section.get("seatsAvailable"),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-sem", default="Spring 2027")
    ap.add_argument("-subjects", help="comma-separated, e.g. AAE,MA (default: every subject; slow)")
    ap.add_argument("--raw", action="store_true", help="save the first raw section to raw_sample.json")
    args = ap.parse_args()

    term_code = get_term_code(args.sem)
    subjects = get_subject_codes(term_code)
    if args.subjects:
        wanted = [s.strip().upper() for s in args.subjects.split(",") if s.strip()]
        bad = set(wanted) - set(subjects)
        if bad:
            sys.exit(f"Unknown subjects: {sorted(bad)}")
        subjects = wanted

    records, saved_raw = [], False
    for subject in subjects:
        sections = get_sections(term_code, subject)
        if args.raw and sections and not saved_raw:
            with open("raw_sample.json", "w", encoding="utf-8") as f:
                json.dump(sections[0], f, indent=2)
            saved_raw = True
        records.extend(flatten(s) for s in sections)
        print(f"{subject}: {len(sections)} sections")

    if records and not any(r["meetings"] for r in records):
        print("warning: no meeting data found; run with --raw and inspect raw_sample.json", file=sys.stderr)

    out = f"sections_{args.sem.replace(' ', '').lower()}.json"
    with open(out, "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2)
    print(f"Wrote {len(records)} sections to {out}")


if __name__ == "__main__":
    main()