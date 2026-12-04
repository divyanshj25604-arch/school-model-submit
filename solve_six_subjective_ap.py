import os
import urllib.request, json, time

NS_TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {NS_TOKEN}', 'User-Agent': 'Mozilla/5.0', 'Content-Type': 'application/json'}
CID = 'clbqs5nn2v57'
asg = 'aq4udqtl9m23'

subjectives = [
    {
        "name": "HTTP methods",
        "qh": "l7kmyxrpkfc8",
        "text": """Idempotency in HTTP Methods:
An HTTP method is considered idempotent if making multiple identical requests with that method produces the exact same server-side effect and state as making a single request. While response codes or statistics may change, the resource's underlying representation and state on the server remain consistent.

Classification of Methods:
1. GET:
- Idempotent: Yes (Safe & Idempotent).
- Reason: GET requests are strictly intended for data retrieval without causing side effects or modifying server state. Performing multiple GET requests to the same URL returns identical resources without mutating state.

2. POST:
- Idempotent: No (Non-idempotent).
- Reason: POST requests typically append new data or create subordinate entities (e.g. inserting records, initiating transactions). Submitting multiple identical POST requests results in multiple duplicate resource creations or side effects.

3. PUT:
- Idempotent: Yes.
- Reason: PUT completely replaces the target resource at the specified URI. Executing the same PUT update repeatedly results in the same final resource state.

4. DELETE:
- Idempotent: Yes.
- Reason: DELETE removes the specified resource. The first DELETE request removes the entity; subsequent identical DELETE requests find the resource already deleted, leaving the server state unchanged.
"""
    },
    {
        "name": "Content-Type headers",
        "qh": "9j18zzjp2fh9",
        "text": """Communication Issue:
The primary communication failure is a mismatch between the payload serialization format sent by the client and the Content-Type header declaring how the server should parse that payload.

Detailed Breakdown:
1. Client-Side Conflict:
- The client serialized data as a JSON string using `JSON.stringify()`, but explicitly transmitted the header `Content-Type: text/plain` (or omitted it, letting it default to plaintext).
- Because `text/plain` was declared, body-parsing middlewares (such as `express.json()`) skip JSON deserialization.

2. Server-Side Failure:
- `req.body` either remains unparsed as undefined, an empty object `{}`, or raw plaintext string.
- When handler logic accesses properties (e.g., `req.body.name`), it throws `TypeError: Cannot read properties of undefined` or returns validation errors.

Solution:
Set the client request header to `Content-Type: application/json` so server body parsers accurately decode the JSON body.
"""
    },
    {
        "name": "POST request",
        "qh": "1zj8q08xo4en",
        "text": """Four Essential Components of an HTTP Request Message:

1. Request Line (Start Line):
- Contains the HTTP method (GET, POST, etc.), request target URL/URI path, and the HTTP version (e.g., HTTP/1.1).

2. Request Headers:
- Key-value metadata pairs providing client environment details, content specifications, authentication tokens, and caching policies (e.g., `Host`, `Content-Type`, `Authorization`).

3. Empty Line (CRLF - \r\n):
- A blank line indicating the transition from headers to the payload body.

4. Message Body (Payload):
- The data payload transmitted to the server (JSON, form-urlencoded data, binary blobs).

Component Typically Absent in a Standard GET Request:
- The **Message Body (Payload)** is typically absent in standard GET requests because GET semantics require parameters to be encoded within the URL path and query strings.
"""
    },
    {
        "name": "Http module",
        "qh": "j56niibncey2",
        "text": """Exact Role of req.url and req.method in Node.js HTTP Routing:

1. req.url:
- Represents the requested URL pathname and query string from the client request (e.g., `/api/users?page=1`).
- The router parses `req.url` to identify which endpoint path the client intends to access.

2. req.method:
- Represents the HTTP verb used by the client in uppercase string format (`GET`, `POST`, `PUT`, `DELETE`).
- Instructs the server on the intended action (retrieval, insertion, modification, removal).

Together:
They form the routing tuple `(method, pathname)` used by dispatchers to route incoming connections to the appropriate controller handler logic.
"""
    },
    {
        "name": "Stateless protocol",
        "qh": "6xyk4f5gfdeu",
        "text": """Meaning of 'Stateless' in HTTP:
HTTP is a stateless communication protocol, meaning every single request sent from a client to a server is treated as completely independent and isolated. The server does not maintain any persistent connection memory or conversational session state across sequential transactions.

How Modern Web Applications Maintain State:
1. HTTP Cookies & Session Identifiers:
- Server issues a unique session ID in a `Set-Cookie` header upon successful login.
- Browser automatically includes the session cookie with subsequent requests.

2. Token-Based Authentication (JWT):
- The server generates a digitally signed JSON Web Token containing claims.
- Client stores the token (e.g., in memory or storage) and sends it in the `Authorization: Bearer <token>` header on each request.
"""
    },
    {
        "name": "POST/PUT request",
        "qh": "jcljmo2wwb75",
        "text": """Why POST is Non-Idempotent and PUT is Idempotent:

1. POST (Non-Idempotent):
- POST requests are designed for resource creation or processing tasks where the server assigns the new resource identifier (e.g. creating a new order).
- Submitting an identical POST request 5 times results in 5 distinct resources created with 5 different IDs and repeated database inserts. Thus, it modifies server state repeatedly.

2. PUT (Idempotent):
- PUT requests specify the exact target URI of the resource being created or completely replaced (e.g., `PUT /api/users/42`).
- The client sends the entire replacement state. Executing the same PUT operation 1 time or 100 times results in the exact same state for resource `/api/users/42` without creating duplicates.
"""
    }
]

for item in subjectives:
    qh = item["qh"]
    name = item["name"]
    text = item["text"]
    
    det_url = f"https://my.newtonschool.co/api/v1/course/h/{CID}/assignment/h/{asg}/question/h/{qh}/details/"
    with urllib.request.urlopen(urllib.request.Request(det_url, headers=HEADERS)) as resp:
        det = json.load(resp)
        pgh = det.get('hash')
    
    url = f"https://my.newtonschool.co/api/v1/playground/subjective/h/{pgh}/"
    payload = json.dumps({"text_field": text}).encode('utf-8')
    req = urllib.request.Request(url, headers=HEADERS, data=payload, method="PATCH")
    try:
        with urllib.request.urlopen(req) as resp:
            print(f"Submitted subjective: {name} ({pgh})")
    except Exception as e:
        print(f"Error submitting {name}: {e}")
    time.sleep(1)

