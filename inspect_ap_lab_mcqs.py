import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "Mozilla/5.0"}
CID = "xvm61g7z7ayt"

mcqs = [
    ("The I/O Callback Challenge", "g3f8y3x8s0p3", "fg98q8nn1bi6"),
    ("Sorting the Async Tasks", "g3f8y3x8s0p3", "sw8sr2nlw6lf"),
    ("Fix the Execution Order", "g3f8y3x8s0p3", "kswz22tm3ekf"),
    ("The Engine Behind Node.js", "g3f8y3x8s0p3", "xqypjz3y0963"),
    ("The Hidden Workers of Node.js", "g3f8y3x8s0p3", "72yaz0xfvoes"),
    ("The Classic Async Order Test", "g3f8y3x8s0p3", "ngo7behk3mb8"),
    ("The Event Loop Components", "g3f8y3x8s0p3", "jke44nyxe9bu"),
    ("The Single-Threaded Paradox", "g3f8y3x8s0p3", "vdz54u2ezbxq")
]

for title, asg_h, qh in mcqs:
    url = f"https://my.newtonschool.co/api/v1/course/h/{CID}/assignment/h/{asg_h}/question/h/{qh}/details/"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS)) as resp:
            d = json.load(resp)
            print(f"=== {title} ===")
            print("Type:", d.get("type"))
            print("Hash:", d.get("hash"))
            print("Keys:", d.keys())
    except Exception as e:
        print(f"Error {title}: {e}")

