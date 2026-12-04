
import pandas as pd
from itertools import combinations

# ==========================================
# 1. LOAD DATA
# ==========================================

courses = pd.read_csv("spring2027_courses.csv")
shuttles = pd.read_csv("spring2027_shuttles.csv")

print("Course records:", len(courses))
print("Shuttle trips:", len(shuttles))

# ==========================================
# 2. CONFIGURATION
# ==========================================

# Minimum walking time before and after shuttle
WALKING_BUFFER = 15

DAY_NAMES = {
    "M": "Monday",
    "T": "Tuesday",
    "W": "Wednesday",
    "R": "Thursday",
    "F": "Friday"
}


# ==========================================
# 3. HELPER FUNCTIONS
# ==========================================

def to_minutes(time_value):
    """Convert HH:MM into minutes after midnight."""
    hours, minutes = map(
        int, str(time_value).split(":")
    )
    return hours * 60 + minutes


def get_available_shuttles(origin, destination, day):
    """Find shuttles for a particular route and day."""

    day_type = (
        "Monday-Friday"
        if day in DAY_NAMES
        else "Saturday-Sunday"
    )

    available = shuttles[
        (shuttles["origin"] == origin) &
        (shuttles["destination"] == destination) &
        (shuttles["days"] == day_type)
    ]

    return available


# ==========================================
# 4. CHECK CLASS CONFLICTS
# ==========================================

def check_conflict(class1, class2):
    """
    Return True if two class meetings conflict.

    Checks:
    1. Shared meeting days
    2. Overlapping class times
    3. Campus differences
    4. Shuttle availability
    """

    # Check if classes meet on the same day
    days1 = set(str(class1["days"]))
    days2 = set(str(class2["days"]))

    shared_days = days1.intersection(days2)

    if not shared_days:
        return False

    # Convert times into minutes
    start1 = to_minutes(class1["start_time"])
    end1 = to_minutes(class1["end_time"])

    start2 = to_minutes(class2["start_time"])
    end2 = to_minutes(class2["end_time"])

    # Check for overlapping times
    if start1 < end2 and start2 < end1:
        return True

    # Same campus: no shuttle needed
    if class1["campus"] == class2["campus"]:
        return False

    # Determine which class happens first
    if end1 <= start2:
        first = class1
        second = class2
        first_end = end1
        second_start = start2
    else:
        first = class2
        second = class1
        first_end = end2
        second_start = start1

    # Check shuttle availability
    for day in shared_days:

        available = get_available_shuttles(
            first["campus"],
            second["campus"],
            day
        )

        for _, shuttle in available.iterrows():

            departure = to_minutes(
                shuttle["departure_time"]
            )

            arrival = to_minutes(
                shuttle["arrival_time"]
            )

            # Handle overnight shuttle trips
            if arrival < departure:
                arrival += 24 * 60

            if (
                departure >= first_end + WALKING_BUFFER
                and
                arrival + WALKING_BUFFER <= second_start
            ):
                # A feasible shuttle exists for this day
                break

        else:
            # No shuttle was feasible for this day
            return True

    # No conflicts found
    return False


# ==========================================
# 5. PREPARE COURSE RECORDS
# ==========================================

# Remove rows without meeting days or times
courses = courses.dropna(
    subset=["days", "start_time", "end_time"]
)

# Convert DataFrame into list of dictionaries
records = courses.to_dict("records")

print("\nAvailable courses:")
print(courses["course"].unique())

print("\nAvailable campuses:")
print(courses["campus"].unique())


# ==========================================
# 6. FIND CONFLICTING CLASSES
# ==========================================

print("\nChecking class conflicts...\n")

conflict_count = 0

for class1, class2 in combinations(records, 2):

    if check_conflict(class1, class2):

        conflict_count += 1

        print(
            f"CONFLICT: "
            f"{class1['course']} "
            f"({class1['section']}, "
            f"{class1['campus']}) "
            f"and "
            f"{class2['course']} "
            f"({class2['section']}, "
            f"{class2['campus']})"
        )


# ==========================================
# 7. SUMMARY
# ==========================================

print("\n================================")
print("BOILERBUILD SCHEDULING SUMMARY")
print("================================")

print(f"Total course meeting records: {len(records)}")
print(f"Total shuttle trips: {len(shuttles)}")
print(f"Total conflicting pairs: {conflict_count}")

print("\nConflict checking complete!")
