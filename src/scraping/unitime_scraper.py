import requests
import pandas as pd
import json
import time

# Spring 2027
TERM = "202720"

# Courses to retrieve
courses = [
    "cs-25000",
    "cs-34800",
    "cs-37300",
    "cs-38100",
    "cs-47300"
]

BASE_URL = "https://boiler.tools/api/v1/courses"

all_rows = []
all_courses = []

# Convert minutes after midnight to readable time
def format_time(minutes):
    if minutes is None:
        return ""

    hours = minutes // 60
    mins = minutes % 60

    return f"{hours:02d}:{mins:02d}"


# Loop through every course
for course in courses:
    print(f"Fetching {course}...")

    url = f"{BASE_URL}/{course}/sections"

    try:
        response = requests.get(
            url,
            params={"term": TERM},
            timeout=30
        )
        response.raise_for_status()

        data = response.json()["data"]
        all_courses.append(data)

        for section in data.get("sections", []):
            seats = section.get("seats") or {}

            for meeting in section.get("meetings", []):
                start = meeting.get("start")
                duration = meeting.get("minutes")

                end = (
                    start + duration
                    if start is not None and duration is not None
                    else None
                )

                all_rows.append({
                    "course": f"{data['subject']} {data['number']}",
                    "title": data.get("title"),
                    "section": section.get("section"),
                    "crn": section.get("crn"),
                    "type": section.get("type"),
                    "campus": (
                        "Indianapolis"
                        if section.get("campus") == "PIN"
                        else "West Lafayette"
                    ),
                    "days": "".join(meeting.get("days", [])),
                    "start_time": format_time(start),
                    "end_time": format_time(end),
                    "room": meeting.get("room"),
                    "instructors": ", ".join(
                        meeting.get("instructors", [])
                    ),
                    "seats_open": seats.get("open"),
                    "capacity": seats.get("capacity")
                })

        print(f"Successfully retrieved {course}")

    except requests.RequestException as e:
        print(f"Error fetching {course}: {e}")

    time.sleep(1)


# Save all course information as JSON
with open("spring2027_courses.json", "w") as file:
    json.dump(all_courses, file, indent=4)


# Save all meeting times as CSV
df = pd.DataFrame(all_rows)

df.to_csv("spring2027_courses.csv", index=False)

print("\nFinished!")
print(f"Total meeting records: {len(df)}")
print(df.head(10).to_string(index=False))