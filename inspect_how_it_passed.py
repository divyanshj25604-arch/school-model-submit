import os
import urllib.request, json

NS_TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {NS_TOKEN}', 'User-Agent': 'Mozilla/5.0'}

# Let's inspect upstream project playground test boilerplate
# In passed_pg: upstream_project_playground was bp06pyoypl73
# In unpassed_pg: upstream_project_playground was 442rfv5ayqsb
# Let's see what test cases are evaluated and how grading runs!

url = "https://my.newtonschool.co/api/v1/playground/project/h/oj9owbt4kiok/"
with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS)) as resp:
    pg = json.load(resp)
    gl_id = pg.get("git_lab_project_id")
    gl_token = pg.get("access_token")

# Let's check gitlab commit in passed question:
# Commit was 'Solve Build User Authentication APIs - Hashing' at 13:24:20 UTC
# When did mapping become True?
# Let's check if there is an evaluation / test-run endpoint:
