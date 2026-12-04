import os
import urllib.request, json, time

NS_TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {NS_TOKEN}', 'User-Agent': 'Mozilla/5.0', 'Content-Type': 'application/json'}
CID = "clbqs5nn2v57"

# 1. Build a WebSeries Table Using Prisma (lh7andybfm6f) in asg: Prisma Models, Prisma Migration...
# 2. Create a Prisma User Model for WebSeries (jh94to8mpxj9)
# 3. Create Product Inventory Model using Prisma (snebnci1xrig)

# Let's inspect their details:
for qh in ["lh7andybfm6f", "jh94to8mpxj9", "snebnci1xrig"]:
    # find asg
    url = f"https://my.newtonschool.co/api/v2/course/h/{CID}/assignment/all/?limit=30&offset=0"
    with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS)) as resp:
        data = json.load(resp)
    found_asg = None
    for a in data['results']:
        for q in a['assignment_questions']:
            if q['hash'] == qh:
                found_asg = a['hash']
                break
        if found_asg:
            break
            
    q_url = f"https://my.newtonschool.co/api/v1/course/h/{CID}/assignment/h/{found_asg}/question/h/{qh}/details/"
    with urllib.request.urlopen(urllib.request.Request(q_url, headers=HEADERS)) as resp:
        qd = json.load(resp)
        pgh = qd.get('hash')
        
    pg_url = f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/"
    with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp:
        pg = json.load(resp)
        gl_id = pg.get('git_lab_project_id')
        gl_token = pg.get('access_token')

    # inspect files in repo
    tree_url = f"https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/tree?recursive=true"
    with urllib.request.urlopen(urllib.request.Request(tree_url, headers={'PRIVATE-TOKEN': gl_token})) as resp:
        print(f"=== {qh} ({pgh}) files ===")
        print([f['path'] for f in json.load(resp)])

