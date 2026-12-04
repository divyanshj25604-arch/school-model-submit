import os
import urllib.request, json, time

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "Mozilla/5.0", "Content-Type": "application/json"}

with open("all_known_solutions.json") as f:
    all_sols = json.load(f)

for title in ["Fix Mistaken Student Record", "Add Today’s Dinner Menu to the Dining Hall Collection", "Mongo Optional"]:
    print(f"\n--- Checking '{title}' ---")
    for k in all_sols:
        if title.lower() in k.lower():
            print(f"Key: {k}")
            print(f"Code:\n{all_sols[k]}")

