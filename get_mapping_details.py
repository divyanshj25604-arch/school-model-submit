import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}"}

# Check mapping details
url = "https://my.newtonschool.co/api/v1/assignment-course-user-question-mapping/h/vklfsadx5syy/"
try:
    with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS)) as resp:
        d = json.load(resp)
        print("Mapping response:", d)
except Exception as e:
    print("Err mapping:", e)

# Check question details on course v2
url2 = "https://my.newtonschool.co/api/v2/course/h/clbqs5nn2v57/assignment/h/9zhrkkfkffnh/question/h/tjgkgnq591sq/"
try:
    with urllib.request.urlopen(urllib.request.Request(url2, headers=HEADERS)) as resp:
        d2 = json.load(resp)
        print("V2 question details:", d2)
except Exception as e:
    print("Err v2 question:", e)

