
import requests
import json

# Spring 2027
TERM = "202720"

# Courses the student wants
courses = [
    "cs-25000",
    "cs-34800",
    "cs-38100"
]

url = "https://boiler.tools/api/v1/schedule/build"

params = {
    "courses": ",".join(courses),
    "term": TERM,
    "goal": "days",
    "open_only": "false",
    "limit": 10
}

response = requests.get(url, params=params, timeout=30)
response.raise_for_status()

result = response.json()
schedules = result.get("data", [])

print(f"Found {len(schedules)} schedule options")

for i, schedule in enumerate(schedules, start=1):
    print(f"\n--- Schedule {i} ---")
    print(schedule.get("reason", ""))

    for course in schedule.get("courses", []):
        name = f"{course['subject']} {course['number']}"

        for section in course.get("sections", []):
            campus = (
                "Indianapolis"
                if section.get("campus") == "PIN"
                else "West Lafayette"
            )

            print(
                f"{name} | {section['section']} "
                f"| {campus} | CRN: {section['crn']}"
            )

            for meeting in section.get("meetings", []):
                days = "".join(meeting["days"])
                start = meeting["start"]
                end = start + meeting["minutes"]

                print(
                    f"  {days}: "
                    f"{start // 60:02d}:{start % 60:02d} - "
                    f"{end // 60:02d}:{end % 60:02d}"
                )

# Save results
with open("possible_schedules.json", "w") as file:
    json.dump(result, file, indent=4)

print("\nSaved schedules to possible_schedules.json")

if not schedules:
    print("No matching schedules.")
    print("Possible reasons:", result.get("meta", {}).get("blockers"))
