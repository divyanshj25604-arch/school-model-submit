import os
import urllib.request, json

NS_TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {NS_TOKEN}', 'User-Agent': 'Mozilla/5.0'}

# In passed question (iwvqtkdr66g8), the iframe_url was:
# https://iwvqtkdr66g8.edison-codeserver.newtonschool.co/?folder=/root/code
# Let's check what edison-codeserver responds to or how newtonbox triggers evaluation:
pgh = "iwvqtkdr66g8"
# Let's check previous session logs or git grep for create_and_run_build or similar:
