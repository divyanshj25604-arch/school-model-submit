# Unit 1: Backend & Node.js Fundamentals

---

## 1. Backend vs Frontend

| Aspect | Frontend (Client-Side) | Backend (Server-Side) |
| :--- | :--- | :--- |
| **Where it runs** | User's browser or mobile app | Remote server (cloud / data center) |
| **What it does** | Renders UI, handles user clicks/forms, displays data | Business logic, database access, authentication, security |
| **Tech stack** | HTML, CSS, JavaScript, React | Node.js, Express, PostgreSQL/MySQL, Prisma |
| **Visibility** | Visible to the user (Inspect Element) | Hidden from the user (private code, secrets, DB) |

---

## 2. Client/Server Architecture

The web works on a **Request–Response** model:
1. **Client** (browser, mobile app, Postman, `curl`) sends an **HTTP Request** to a server.
2. **Server** processes the request (runs logic, talks to a database, checks auth).
3. **Server** sends back an **HTTP Response** (HTML, JSON, status code like `200 OK` or `404 Not Found`).

```
[ Client (Browser) ]  --- HTTP Request --->   [ Server (Node.js) ]  --->  [ Database ]
                      <-- HTTP Response ---                         <---
```

---

## 3. What a Server Actually Is

- **Hardware meaning:** A computer running 24/7 connected to the internet with a public IP address.
- **Software meaning:** A **program** running on that machine that listens on a specific **port** (e.g., `3000`, `80`, `443`) and waits for incoming network requests.
- When you run `node index.js` with `app.listen(3000)`, **your Node.js process becomes a server**.

---

## 4. Why Backend Is Needed

You cannot put everything in the frontend because:
1. **Security & Secrets:** API keys, database passwords, and JWT secrets would be exposed in browser DevTools.
2. **Data Persistence:** Frontend state disappears on refresh; a backend stores data permanently in a database.
3. **Validation & Authorization:** Users can bypass frontend checks—the backend must verify *"Who are you?"* (Auth) and *"Are you allowed to do this?"* (RBAC).
4. **Heavy Processing & Integrations:** Talking to payment gateways, sending emails, or querying large datasets.

---

## 5. Why Node.js?

Before Node.js (2009), JavaScript only ran inside browsers. **Node.js** is a **JavaScript runtime** built on Chrome's **V8 engine** that lets JS run on servers.

**Key advantages:**
- **Same language everywhere:** JavaScript on both frontend and backend.
- **Non-blocking, event-driven I/O:** Great for handling thousands of concurrent connections (chat apps, APIs, streaming) without creating a new OS thread per request.
- **Huge ecosystem:** `npm` (Node Package Manager) has libraries for everything (`express`, `prisma`, `jsonwebtoken`, etc.).

---

## 6. Node.js Architecture

Node.js is **single-threaded** for executing your JavaScript code, yet it handles concurrent I/O efficiently using three main pieces:

1. **V8 Engine (C++):** Compiles your JavaScript into fast machine code.
2. **Libuv (C library):** Provides the **Event Loop** and a **Thread Pool** (default 4 threads) for heavy/blocking OS operations (like file system `fs`, DNS, crypto).
3. **Event Loop & Non-Blocking I/O:**
   - Synchronous code runs immediately on the **Call Stack**.
   - Slow I/O tasks (DB queries, file reads, timers) are offloaded to the OS / Libuv.
   - When an I/O task finishes, its callback is queued and executed by the **Event Loop** once the Call Stack is empty.

**Event Loop Execution Priority (important for exams!):**
1. **Synchronous code** (top-level `console.log`)
2. **Microtasks:** `process.nextTick()` (highest microtask priority) → `Promise.then()` / `queueMicrotask()`
3. **Timers phase:** `setTimeout()` / `setInterval()`
4. **Poll phase:** I/O callbacks (`fs.readFile`, network)
5. **Check phase:** `setImmediate()`
6. **Close callbacks:** e.g. `socket.on('close', ...)`

---    

## Practice Questions to Solve (Unit 1)

Try answering these on your own before checking or asking me for the solutions:

### Conceptual / End-Sem Theory Questions
1. **Why can't we connect a React frontend directly to a PostgreSQL database without a backend?** Give 3 reasons.
2. **What is the difference between `V8` and `Libuv` in Node.js?**
3. **If Node.js is single-threaded, how does it handle 1,000 simultaneous API requests without freezing?**
4. **Event Loop Output Question:** Predict the exact output order of this code:
   ```js
   console.log("1");

   setTimeout(() => console.log("2"), 0);

   Promise.resolve().then(() => console.log("3"));

   process.nextTick(() => console.log("4"));

   console.log("5");
   ```
5. **I/O + `setImmediate` vs `setTimeout`:** Inside an `fs.readFile` callback, which runs first: `setTimeout(fn, 0)` or `setImmediate(fn)`? Why?

---

## Answers & Explanations (Unit 1)

### 1. Why can't we connect a React frontend directly to PostgreSQL without a backend?
1. **Security & Credential Exposure:** Frontend code runs in the user's browser. Any database URL, username, or password placed in React can be viewed by anyone via DevTools/Network tab.
2. **No Access Control / Authorization:** Even if the frontend tries to restrict what a user can see, an attacker can inspect and modify requests to run arbitrary SQL queries (`DROP TABLE`, read other users' private data).
3. **Browser Limitations:** Browsers only speak HTTP/WebSockets—they cannot open raw TCP socket connections required by PostgreSQL (`pg`).

### 2. Difference between `V8` and `Libuv` in Node.js
- **V8 Engine:** Google's C++ JavaScript engine that parses and compiles JS code into machine code and manages the **Call Stack** and **Memory Heap**. (V8 alone has no idea about files, networks, or timers).
- **Libuv:** A C library that gives Node.js **asynchronous I/O** capabilities. It manages the **Event Loop** and the **Thread Pool** (default 4 threads) for OS-level operations like file system (`fs`), DNS lookups, and cryptography.

### 3. How does single-threaded Node.js handle 1,000 simultaneous API requests?
- Node.js uses **non-blocking, event-driven I/O**.
- When Request 1 arrives and needs a database query or file read, Node.js **offloads** that slow I/O work to the OS / Libuv and immediately moves on to handle Request 2, Request 3, etc., without waiting.
- Once Request 1's I/O finishes, its callback is placed in a queue, and the **Event Loop** picks it up to send the HTTP response.
- *(Note: CPU-heavy tasks like video encoding or huge loops WOULD block the single thread, which is why Node.js shines for I/O-heavy workloads.)*

### 4. Event Loop Output Question
```js
console.log("1");
setTimeout(() => console.log("2"), 0);
Promise.resolve().then(() => console.log("3"));
process.nextTick(() => console.log("4"));
console.log("5");
```'

**Output:**
```text
1
5
4
3
2
```
**Why:**
1. Synchronous code runs first: `1`, then `5`.
2. Next, **microtasks** drain before moving to timers: `process.nextTick` (`4`) has higher priority than `Promise.then` (`3`).
3. Finally, the Event Loop enters the **Timers** phase and runs `setTimeout` (`2`).

### 5. `setImmediate` vs `setTimeout(fn, 0)` inside `fs.readFile`
**`setImmediate(fn)` ALWAYS runs first** inside an I/O callback.
**Why:** `fs.readFile` callbacks execute in the **Poll phase** of the Event Loop. Immediately after the Poll phase finishes, the Event Loop moves to the **Check phase** (`setImmediate`) *before* looping back around to the **Timers phase** (`setTimeout`).

---

### Bonus Practice Questions (Try & Check)

**Q6.** Predict the output:
```js
Promise.resolve().then(() => {
  console.log("A");
  process.nextTick(() => console.log("B"));
});
process.nextTick(() => console.log("C"));
console.log("D");
```
<details>
<summary>Show Answer</summary>

**Output:** `D` → `C` → `A` → `B`  
**Why:** Sync (`D`) → `nextTick` queue (`C`) → Promise microtask (`A`), which queues a new `nextTick` (`B`) that runs right after.
</details>

**Q7.** True or False: *Every `fs` operation in Node.js runs on the main JS thread.*
<details>
<summary>Show Answer</summary>

**False.** Asynchronous `fs` methods (like `fs.readFile`) are offloaded to Libuv's **Thread Pool** (4 worker threads by default) so they don't block the main JS thread. Only `fs.*Sync` methods block the main thread.
</details>
