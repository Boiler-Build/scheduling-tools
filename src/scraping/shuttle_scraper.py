
import requests
from bs4 import BeautifulSoup
import pandas as pd
from datetime import datetime

# Official Purdue Campus Connect schedule
URL = "https://www.purdue.edu/operations/campus-mobility/home/campus-connect-shuttle/"

response = requests.get(URL, timeout=30)
response.raise_for_status()

soup = BeautifulSoup(response.text, "html.parser")

# Find the Spring 2027 schedule section
spring_heading = soup.find(
    lambda tag: tag.name == "h2"
    and "Spring 2027 Semester Schedules" in tag.get_text(" ", strip=True)
)

if spring_heading is None:
    raise ValueError("Spring 2027 schedule not found.")

def format_time(value):
    """Convert 12-hour times into 24-hour HH:MM format."""
    value = value.strip().replace("\xa0", " ")
    return datetime.strptime(
        value.upper().replace(".", "").replace(" ", ""),
        "%I:%M%p"
    ).strftime("%H:%M") if ":" in value else datetime.strptime(
        value.upper().replace(".", "").replace(" ", ""),
        "%I%p"
    ).strftime("%H:%M")

all_shuttles = []

# Look through the Spring 2027 section only
for heading in spring_heading.find_all_next(["h2", "h3"]):

    if heading.name == "h2":
        break

    title = heading.get_text(" ", strip=True)

    if "Bound:" not in title:
        continue

    table = heading.find_next("table")

    if table is None:
        continue

    direction = (
        "Indianapolis"
        if "Indianapolis Bound" in title
        else "West Lafayette"
    )

    days = (
        "Monday-Friday"
        if "Monday-Friday" in title
        else "Saturday-Sunday"
    )

    for tr in table.find_all("tr"):
        cells = [
            td.get_text(" ", strip=True)
            for td in tr.find_all("td")
        ]

        if len(cells) != 3:
            continue

        try:
            first, second, third = [
                format_time(value) for value in cells
            ]
        except ValueError:
            continue

        if direction == "Indianapolis":
            departure = second  # PMU/STEW
            arrival = third     # Indianapolis
            origin = "West Lafayette"
            destination = "Indianapolis"
        else:
            departure = first   # Indianapolis
            arrival = second    # PMU/STEW
            origin = "Indianapolis"
            destination = "West Lafayette"

        all_shuttles.append({
            "days": days,
            "origin": origin,
            "destination": destination,
            "departure_time": departure,
            "arrival_time": arrival
        })

# Save the shuttle schedule
df = pd.DataFrame(all_shuttles)

df.to_csv("spring2027_shuttles.csv", index=False)

print(df.to_string(index=False))
print(f"\nTotal shuttle trips: {len(df)}")
print("Saved to spring2027_shuttles.csv")
