import json

for cid, name in [("jdkhmuaug991", "DE - B"), ("bbfp0ruoeruc", "DE Lab 1 - B")]:
    with open(f"unsolved_{cid}.json") as f:
        unsolved = json.load(f)
    print(f"=== {name} Unsolved ({len(unsolved)}) ===")
    for i, u in enumerate(unsolved):
        print(f"{i+1}. asg: {u['asg_hash']} | q: {u['q_hash']} | {u['asg_title']} -> {u['q_title']}")
