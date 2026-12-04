import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

pgh = '901aqv6rw5p7'
url = f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/'
req = urllib.request.Request(url, headers=HEADERS)
with urllib.request.urlopen(req) as resp:
    pg = json.loads(resp.read().decode())
    gl_id = pg.get('git_lab_project_id')
    gl_token = pg.get('access_token')

c_url = f'https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/commits'
req_c = urllib.request.Request(c_url, headers={'PRIVATE-TOKEN': gl_token})
with urllib.request.urlopen(req_c) as resp_c:
    commits = json.load(resp_c)
    print("Recent commits:")
    for c in commits[:5]:
        print(" ", c.get('id'), c.get('title'), c.get('created_at'))

sub_url = f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/latest_submission/?username=vanshikarajoria14'
req_s = urllib.request.Request(sub_url, headers=HEADERS)
with urllib.request.urlopen(req_s) as resp_s:
    sub = json.load(resp_s)
    print("Latest sub commit_hash:", sub.get('commit_hash'))
    print("Latest sub created_at:", sub.get('created_at'))
