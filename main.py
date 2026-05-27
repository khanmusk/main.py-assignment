import json
import math
import random
import csv


# FUNCTION TO CALCULATE DISTANCE
def calculate_distance(point1, point2):

    x1, y1 = point1
    x2, y2 = point2

    return math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)


# OPEN JSON FILE (robust path: relative to this script)
from pathlib import Path

script_dir = Path(__file__).resolve().parent

base_case_path = script_dir / "base_case.json"
if not base_case_path.exists():
    # handle accidental duplicate extension like base_case.json.json
    alt_path = script_dir / "base_case.json.json"
    if alt_path.exists():
        base_case_path = alt_path
    else:
        raise FileNotFoundError(
            f"Could not find base_case.json in {script_dir}. "
            f"Tried: base_case.json and base_case.json.json"
        )

# If the fallback file exists but is not valid JSON (e.g., contains wrong content),
# this will fail fast with a JSONDecodeError.


with open(base_case_path, "r", encoding="utf-8") as file:
    raw = file.read().strip()

# If file content is not JSON (your repo currently has base_case.json.json that looks like Python code),
# fail with a clear message.
if not raw.startswith('{') and not raw.startswith('['):
    raise ValueError(
        "base_case file does not appear to contain valid JSON. "
        "Check that base_case.json is actual JSON data. "
        "Your file currently looks like Python source (imports), not JSON."
    )

data = json.loads(raw)





# CONVERT DATA INTO DICTIONARIES
warehouses = {
    warehouse["id"]: warehouse["location"]
    for warehouse in data["warehouses"]
}

agents = {
    agent["id"]: agent["location"]
    for agent in data["agents"]
}

packages = data["packages"]


# REPORT
report = {}


# INITIALIZE REPORT
for agent_id in agents:

    report[agent_id] = {
        "packages_delivered": 0,
        "total_distance": 0,
        "efficiency": 0
    }


# PROCESS PACKAGES
for package in packages:

    package_id = package["id"]

    warehouse_id = package["warehouse_id"]

    warehouse_location = warehouses[warehouse_id]

    destination = package["destination"]

    nearest_agent = None

    shortest_distance = float("inf")


    # FIND NEAREST AGENT
    for agent_id, agent_location in agents.items():

        distance_to_warehouse = calculate_distance(
            agent_location,
            warehouse_location
        )

        if distance_to_warehouse < shortest_distance:

            shortest_distance = distance_to_warehouse

            nearest_agent = agent_id


    # TOTAL DISTANCE
    total_distance = (
        shortest_distance
        + calculate_distance(
            warehouse_location,
            destination
        )
    )


    # UPDATE REPORT
    report[nearest_agent]["packages_delivered"] += 1

    report[nearest_agent]["total_distance"] += round(
        total_distance,
        2
    )


    # RANDOM DELAY
    delay = random.randint(0, 5)


    # PRINT DETAILS
    print("--------------------------------")
    print(f"Package ID : {package_id}")
    print(f"Assigned Agent : {nearest_agent}")
    print(f"Warehouse : {warehouse_id}")
    print(f"Delivery Delay : {delay} minutes")
    print("Route:")
    print(f"{nearest_agent} --> {warehouse_id} --> Destination")


# CALCULATE EFFICIENCY
for agent_id in report:

    packages_delivered = report[agent_id]["packages_delivered"]

    total_distance = report[agent_id]["total_distance"]

    if packages_delivered > 0:

        efficiency = total_distance / packages_delivered

    else:

        efficiency = 0

    report[agent_id]["efficiency"] = round(
        efficiency,
        2
    )


# FIND BEST AGENT
best_agent = min(
    report,
    key=lambda agent: report[agent]["efficiency"]
)


report["best_agent"] = best_agent


# SAVE REPORT JSON
with open("report.json", "w") as file:

    json.dump(report, file, indent=4)


print("================================")
print("REPORT GENERATED SUCCESSFULLY")
print("================================")


# EXPORT TOP PERFORMER CSV
with open("top_performer.csv", "w", newline="") as csv_file:

    writer = csv.writer(csv_file)

    writer.writerow([
        "Agent",
        "Packages Delivered",
        "Total Distance",
        "Efficiency"
    ])

    writer.writerow([
        best_agent,
        report[best_agent]["packages_delivered"],
        report[best_agent]["total_distance"],
        report[best_agent]["efficiency"]
    ])


print("Top performer exported successfully")