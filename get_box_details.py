import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}"}

# Let's check question details for tjgkgnq591sq without assignment in url
urls = [
    "https://my.newtonschool.co/api/v1/assignment-question/h/tjgkgnq591sq/",
    "https://my.newtonschool.co/api/v1/assignment-question/h/tjgkgnq591sq/details/",
    "https://my.newtonschool.co/api/v1/newton-box/h/tjgkgnq591sq/",
    "https://my.newtonschool.co/api/v1/course/assignment-question/h/vklfsadx5syy/",
    "https://my.newtonschool.co/api/v1/course/h/clbqs5nn2v57/assignment/h/9zhrkkfkffnh/question/h/tjgkgnq591sq/details/"
]

for u in urls:
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers=HEADERS)) as resp:
            print("SUCCESS", u)
            d = json.load(resp)
            print(str(d)[:200])
    except Exception as e:
        print("FAIL", u, ":", e)

