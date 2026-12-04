import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

pghs = [
    ('ofe8w4vejacm', 'Customer Region Filtering'),
    ('wqe6i47ne1rz', 'Multi-Condition Search Dashboard'),
    ('juvlx6tu1wj2', 'Amazon-Style Product Listing System'),
    ('33q10x2xe5jp', 'Full Retrieval Workflow System'),
    ('1oxubagqbzf0', 'Extract Email Domain')
]

for pgh, title in pghs:
    sub_url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/latest_submission/?username=sikunjyadav"
    req_s = urllib.request.Request(sub_url, headers=HEADERS)
    with urllib.request.urlopen(req_s) as resp:
        d = json.load(resp)
        print(f"\n==================== {title} ({pgh}) ====================")
        print("Status:", d.get("current_status"))
        print("Compile err:", d.get("compile_error"))
        print("Runtime err:", d.get("runtime_error"))
        print("Actual output:\n", d.get("actual_output"))
        print("Expected output:\n", d.get("expected_output"))
