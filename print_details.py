import json

with open("remaining_details.json") as f:
    data = json.load(f)

for item in data:
    pgh = item['pgh']
    qh = item['q_hash']
    title = item['title']
    asg = item['asg_title']
    print(f"=== PGH: {pgh} | Q: {qh} | Title: {title} ===")
    print(f"ASG: {asg}")
    print("DESCRIPTION:")
    print(item.get("description", ""))
    print("OUTPUT:")
    print(item.get("output", ""))
    print("-" * 50)
