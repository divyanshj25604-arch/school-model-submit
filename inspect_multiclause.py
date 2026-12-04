import json

with open("lab_b_detailed_unsolved.json") as f:
    items = json.load(f)

for item in items:
    if item['title'] in ['Common Students in Two Clubs', 'Multi-Clause: Scalar SELECT and Correlated WHERE']:
        print(f"=== {item['title']} (pgh: {item['pgh']}, lid: {item['lid']}) ===")
        print("Question Text:\n", item['q_text'])
        print("Output:\n", item['output'])
