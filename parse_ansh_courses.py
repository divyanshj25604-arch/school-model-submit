import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "Mozilla/5.0"}

learning_hashes = [
    "frn2whgdjh57", "4bo1lrkvcece", "lk5gnc3kswjz", "7ckzrg3m56na",
    "x055nb6v7tzn", "9pdk0ai0u7im", "nkm9z15llxx6", "t25z2g0wbovw",
    "9n0yo2v7onis", "fnhl1xuzd43j", "phps15nina5m", "ra85ozke2ukn",
    "xkoigc0oe14e", "w98mek7h8uuv", "nwlyor9y87p6", "zhz8zdq6pz8c",
    "yljgjf3rh4xu", "clbqs5nn2v57", "iwifu91eaccy", "sfaf1tr4hk0v",
    "03tas891y9kp", "fern6p9c6mg2", "xvm61g7z7ayt", "xgxxo3q2gef6"
]

target_courses = {}
print("Scanning courses...")
for h in learning_hashes:
    url = f"https://my.newtonschool.co/api/v1/course/h/{h}/details/"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS)) as resp:
            cd = json.loads(resp.read().decode())
            t = cd.get("title", "")
            print(f"{h}: {t}")
            t_low = t.lower()
            if "advanced programming lab" in t_low or "ap lab" in t_low:
                target_courses["AP Lab"] = (h, t)
            elif "advanced programming" in t_low or "ap " in t_low:
                target_courses["AP"] = (h, t)
            elif "data engineering lab" in t_low or "de lab" in t_low:
                target_courses["DE Lab"] = (h, t)
            elif "data engineering" in t_low or "de " in t_low:
                target_courses["DE"] = (h, t)
    except Exception as e:
        pass

print("\n--- Identified Target Courses ---")
for k, v in target_courses.items():
    print(f"{k}: {v[0]} -> {v[1]}")

with open("ansh_target_courses.json", "w") as f:
    json.dump(target_courses, f, indent=2)
