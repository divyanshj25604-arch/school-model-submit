import os
import urllib.request, json, time

NS_TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {NS_TOKEN}', 'User-Agent': 'Mozilla/5.0', 'Content-Type': 'application/json'}

subjectives = [
    {
        "name": "The I/O Callback Challenge",
        "pgh": "fg98q8nn1bi6",
        "text": """Step-by-step execution explanation of the code:

1. Initial Synchronous Execution:
- Node.js registers the asynchronous `fs.readFile` call and offloads the file reading task to the Libuv thread pool or underlying OS kernel.
- Synchronous statements continue to execute: "Start" and "End" are logged immediately to the console.

2. Timer & SetImmediate Scheduling:
- `setTimeout` with 0ms delay is placed into the Timers phase.
- `setImmediate` is scheduled into the Check phase of the Event Loop.

3. I/O Completion & Polling Phase:
- Once the file read completes, its callback is placed in the Poll phase queue.
- Inside the I/O callback, subsequent callbacks (`setTimeout` and `setImmediate`) are registered. In an I/O cycle, the Event Loop progresses from Poll to Check phase, so `setImmediate` executes before `setTimeout`.

4. Output Sequence:
- Start
- End
- Timer 1
- Immediate 1
- File Read Complete
- Immediate 2
- Timer 2
"""
    },
    {
        "name": "Sorting the Async Tasks",
        "pgh": "sw8sr2nlw6lf",
        "text": """Categorization of Microtasks and Macrotasks in Node.js / JavaScript:

1. Microtasks (Executed immediately after the current operation and before the event loop continues to the next phase):
- process.nextTick() (Highest priority microtask queue in Node.js)
- Promise callbacks (.then, .catch, .finally)
- queueMicrotask()

2. Macrotasks (Executed during specific phases of the Libuv Event Loop):
- Timers Phase: setTimeout(), setInterval()
- Poll Phase: I/O callbacks (fs.readFile, net, http socket callbacks)
- Check Phase: setImmediate()
- Close Phase: close event callbacks (socket.on('close'))

Order of Precedence:
Synchronous Code -> process.nextTick Queue -> Promise Microtask Queue -> Macrotask Phases (Timers -> Poll -> Check -> Close).
"""
    },
    {
        "name": "Fix the Execution Order",
        "pgh": "kswz22tm3ekf",
        "text": """To achieve the required output:
Start
End
Timer 1
Timer 2

Rearranged Code:
```javascript
console.log("Start");

console.log("End");

setTimeout(() => {
  console.log("Timer 1");
}, 0);

setTimeout(() => {
  console.log("Timer 2");
}, 0);
```

Explanation:
- Synchronous `console.log("Start")` and `console.log("End")` execute immediately on the call stack.
- The two `setTimeout` calls are placed in the Timers phase queue in the order they were registered and execute after synchronous execution finishes.
"""
    },
    {
        "name": "The Engine Behind Node.js",
        "pgh": "xqypjz3y0963",
        "text": """What is Libuv and Why is it Essential in Node.js:

1. What is Libuv:
Libuv is a multi-platform, high-performance C library designed specifically for Node.js to provide asynchronous, non-blocking I/O operations based on an event loop mechanism.

2. Key Responsibilities:
- Implements the Event Loop with distinct phases (Timers, Pending Callbacks, Idle/Prepare, Poll, Check, Close Callbacks).
- Manages the Thread Pool (default 4 threads, configurable via UV_THREADPOOL_SIZE) for handling blocking operations such as file system I/O (fs), DNS lookups (dns.lookup), and CPU-bound crypto tasks (crypto.pbkdf2).
- Provides abstraction over OS-specific asynchronous mechanisms like epoll (Linux), kqueue (macOS/BSD), and IOCP (Windows).

3. Why It Is Essential:
Without Libuv, Node.js would not be able to achieve scalable, concurrent, non-blocking asynchronous operations on a single JavaScript execution thread.
"""
    },
    {
        "name": "The Hidden Workers of Node.js",
        "pgh": "72yaz0xfvoes",
        "text": """Why Node.js Uses a Thread Pool and Which Operations Use It:

1. Why Node.js Uses a Thread Pool:
Node.js executes JavaScript on a single thread. If long-running synchronous or blocking OS operations were executed on the main thread, the entire application would freeze. Libuv offloads these heavy tasks to a background worker thread pool so the main thread remains free to handle incoming requests and event loop phases.

2. Operations That Use the Libuv Thread Pool:
- File System Operations: All asynchronous `fs` calls (`fs.readFile`, `fs.writeFile`, `fs.stat`, etc.).
- DNS Operations: `dns.lookup()` and `dns.lookupService()` which rely on blocking system calls.
- Cryptography: Asynchronous cryptographic functions like `crypto.pbkdf2()`, `crypto.scrypt()`, `crypto.randomBytes()`, and `crypto.generateKeyPair()`.
- Compression / Zlib: Asynchronous compression methods like `zlib.gzip()`, `zlib.deflate()`, etc.

3. Operations That DO NOT Use the Thread Pool:
- Network I/O (HTTP requests, TCP sockets) does not use the thread pool; instead, it uses OS-native non-blocking polling mechanisms (epoll, kqueue, IOCP).
"""
    },
    {
        "name": "The Classic Async Order Test",
        "pgh": "ngo7behk3mb8",
        "text": """Predicted Output:
Start
End
Promise
Timer

Explanation of Execution:
1. Synchronous Code:
- `console.log("Start")` executes immediately on the Call Stack. Output: "Start".
- `setTimeout(..., 0)` registers a macrotask callback into the Timers phase.
- `Promise.resolve().then(...)` registers a microtask callback into the Microtask Queue.
- `console.log("End")` executes synchronously on the Call Stack. Output: "End".

2. Microtask Queue Processing:
- Before moving to the next phase of the Event Loop, Node.js exhausts all microtasks.
- The Promise callback executes. Output: "Promise".

3. Macrotask (Timers Phase):
- The Event Loop enters the Timers phase and executes the timer callback. Output: "Timer".
"""
    },
    {
        "name": "The Event Loop Components",
        "pgh": "jke44nyxe9bu",
        "text": """Difference between Call Stack, Callback Queue, and Microtask Queue:

1. Call Stack (LIFO - Last In, First Out):
- Where synchronous JavaScript code is executed frame by frame.
- Functions are pushed onto the stack when invoked and popped off when they return.
- If the call stack is occupied, nothing else can run.

2. Microtask Queue (FIFO - First In, First Out):
- Holds high-priority callbacks from `process.nextTick` and Promises (`.then`, `.catch`, `async/await`).
- Microtasks are processed immediately whenever the Call Stack becomes empty, between operations and before entering the next phase of the Event Loop.

3. Callback Queue / Macrotask Queue (FIFO):
- Holds callbacks from asynchronous macrotasks such as `setTimeout`, `setInterval`, `setImmediate`, and I/O callbacks.
- Tasks in this queue are processed phase by phase according to the Event Loop lifecycle (Timers -> Poll -> Check -> Close).
"""
    },
    {
        "name": "The Single-Threaded Paradox",
        "pgh": "vdz54u2ezbxq",
        "text": """How Single-Threaded Node.js Handles Tasks Concurrently Without Blocking:

1. Single Main Thread for JavaScript:
Node.js executes application JavaScript on a single thread (V8 engine Call Stack), eliminating race conditions and lock contention common in traditional multithreaded environments.

2. Event-Driven, Non-Blocking Architecture:
When an asynchronous operation (like network request, database query, or timer) is initiated:
- Node.js registers the operation and an associated callback.
- The task is delegated to the operating system kernel (via epoll/kqueue for non-blocking network I/O) or the Libuv worker thread pool (for blocking file I/O).
- The main JavaScript thread immediately continues executing subsequent code without waiting.

3. Event Loop Notification:
- Once the background operation completes, the OS or worker thread notifies the Libuv Event Loop.
- The Event Loop places the callback into the appropriate queue (Poll, Check, Timers).
- When the Call Stack is empty, the Event Loop pushes the callback onto the stack to execute.

This allows a single thread to handle thousands of concurrent connections efficiently.
"""
    }
]

for item in subjectives:
    pgh = item["pgh"]
    name = item["name"]
    text = item["text"]
    url = f"https://my.newtonschool.co/api/v1/playground/subjective/h/{pgh}/"
    payload = json.dumps({"text_field": text}).encode('utf-8')
    req = urllib.request.Request(url, headers=HEADERS, data=payload, method="PATCH")
    try:
        with urllib.request.urlopen(req) as resp:
            print(f"Submitted subjective: {name} ({pgh})")
    except Exception as e:
        print(f"Error submitting {name} ({pgh}): {e}")
    time.sleep(1)

