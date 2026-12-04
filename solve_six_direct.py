import os
import urllib.request, json, time

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

questions = [
    {
        "name": "Node.js CLI Calculator",
        "asg": "5zlz5h8a6frq",
        "qh": "of0ubffn79rh",
        "inspect": True
    },
    {
        "name": "Add two numbers passed as command-line input",
        "asg": "5zlz5h8a6frq",
        "qh": "xgf2ihv04mlq",
        "inspect": True
    },
    {
        "name": "Todo Application - FS Module - Synchronous operations",
        "asg": "5zlz5h8a6frq",
        "qh": "jc2q9iwr744s",
        "inspect": True
    },
    {
        "name": "Express GET Route",
        "asg": "x2uwtermia4u",
        "qh": "pjgryimscwcf",
        "inspect": True
    },
    {
        "name": "Get Products",
        "asg": "ids0bi9wznwi",
        "qh": "g0wv3ynm6zlg",
        "inspect": True
    },
    {
        "name": "Middleware: express.json()",
        "asg": "vl7yjv41oi1d",
        "qh": "7l68ne5pbq5z",
        "inspect": True
    }
]

for q in questions:
    asg = q["asg"]
    qh = q["qh"]
    name = q["name"]
    url = f"https://my.newtonschool.co/api/v1/course/h/clbqs5nn2v57/assignment/h/{asg}/question/h/{qh}/details/"
    with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS)) as resp:
        d = json.load(resp)
        pgh = d.get('hash')
        
    req = urllib.request.Request(f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/', headers=HEADERS)
    with urllib.request.urlopen(req) as resp:
        pg = json.load(resp)
        print(f"\n==================== {name} ({pgh}) ====================")
        print("Text:", pg['assignment_question']['question_text'][:400])
        print("Tests:", pg['assignment_question']['assignment_question_project_playground_mappings'])
        print("Upstream:", pg.get('upstream_project_playground'))

