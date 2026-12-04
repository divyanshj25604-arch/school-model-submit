# Unit 3: EventEmitter & Streams

---

## 1. The Observer Pattern
The **Observer Pattern** is a design pattern where an object (called the **Subject** or **Emitter**) maintains a list of dependents (**Observers** / **Listeners**) and notifies them automatically whenever a specific event happens.

- **Real-world analogy:** You subscribe to a YouTube channel (register a listener). Whenever a new video is uploaded (`emit`), all subscribers get notified (`on`).
- **Why Node.js uses it:** Node.js is event-driven. Almost all core async APIs (`http.Server`, `fs.ReadStream`, `process`) inherit from `EventEmitter`.

---

## 2. `EventEmitter` (`on`, `once`, `emit`)

Built-in module: `const EventEmitter = require("events");`

```js
const EventEmitter = require("events");
const emitter = new EventEmitter();

// 1. Register a listener with .on(eventName, callback)
emitter.on("orderPlaced", (orderId, amount) => {
  console.log(`Order #${orderId} placed for ₹${amount}`);
});

// 2. Register a one-time listener with .once(eventName, callback)
emitter.once("serverStart", () => {
  console.log("Initial setup ran once!");
});

// 3. Trigger (fire) an event with .emit(eventName, ...args)
emitter.emit("serverStart"); // Runs
emitter.emit("serverStart"); // Ignored (was .once)

emitter.emit("orderPlaced", 101, 499); // Order #101 placed for ₹499
```

### Key Methods to Remember for Exams
| Method | Behavior |
| :--- | :--- |
| `emitter.on(event, fn)` | Runs `fn` **every time** `event` is emitted. (Alias: `addListener`) |
| `emitter.once(event, fn)` | Runs `fn` **at most once**, then automatically removes itself. |
| `emitter.emit(event, ...args)` | Synchronously calls all listeners registered for `event`, passing `...args`. |
| `emitter.off(event, fn)` | Removes a specific listener. (Alias: `removeListener`) |

> **Important Exam Detail:**
> 1. Listeners must be registered **before** calling `.emit()`.
> 2. If you emit an `"error"` event with **no listener** attached, Node.js throws an uncaught exception and crashes! Always attach `emitter.on("error", (err) => ...)`.

---

## 3. Streams
Suppose you need to read a **2 GB video or log file**.
- `fs.readFile()` loads the **entire 2 GB into RAM** at once → slow & crashes with Out-Of-Memory!
- **Streams** read/write data **piece by piece (in chunks)**, keeping memory usage tiny and fast.

### 4 Types of Streams in Node.js
1. **Readable:** Source you read data from (e.g., `fs.createReadStream()`, `http` incoming `req`, `process.stdin`).
2. **Writable:** Destination you write data to (e.g., `fs.createWriteStream()`, `http` outgoing `res`, `process.stdout`).
3. **Duplex:** Both readable and writable (e.g., TCP sockets).
4. **Transform:** A duplex stream that modifies data as it passes through (e.g., `zlib.createGzip()` compression).

---

## 4. `fs.createReadStream()`
`fs.createReadStream()` returns a **Readable Stream**—which is itself an **`EventEmitter`**!

```js
const fs = require("fs");
const path = require("path");

const readStream = fs.createReadStream(path.join(__dirname, "bigfile.txt"), {
  encoding: "utf8",
  highWaterMark: 64 * 1024, // chunk size (default 64 KB)
});

// Fires each time a chunk is ready
readStream.on("data", (chunk) => {
  console.log("Received chunk of length:", chunk.length);
});

// Fires when the entire file has been read
readStream.on("end", () => {
  console.log("Finished reading file!");
});

// Fires if file doesn't exist or read fails
readStream.on("error", (err) => {
  console.error("Stream error:", err.message);
});
```

### Piping Streams (`.pipe()`)
You can connect a Readable stream directly to a Writable stream (e.g., streaming a file in an HTTP response):
```js
readStream.pipe(res); // Automatically handles chunks, backpressure, and end!
```

---

## Portal Questions to Practice (Units 1–3)

Open these on your Newton School portal to practice/verify your understanding:

### Unit 2 (Modules, `process`, `fs`)
- **AP - D (In Class):** `Build a Greeting Module`
- **AP - D (Post Class):** `Node.js module encapsulation`, `Todo Application - FS Module - Synchronous operations`
- **AP Lab 2 - D (In Class):** `Build Your Own REPL - I`, `Build Your Own REPL - II`

### Unit 3 (EventEmitter & Streams)
- **AP - D (Post Class):** `Building a Chat Room Alert System`, `Order Processing with Data Payloads`
- **AP - D:** `Order Processing System with Modules, Events and Streams`
- **AP Lab 2 - D (Post Class):** `Design a Custom Chat Room`
- **AP Lab 2 - D (In Class):** `The Chat Hub: Setup & The Listener`, `The Chat Hub: Wiring Input to the EventEmitter`

---

## Quick Practice Questions & Answers (Unit 3)

### Q1. What will this print?
```js
const EventEmitter = require("events");
const bus = new EventEmitter();

bus.once("ping", () => console.log("Once"));
bus.on("ping", () => console.log("Always"));

bus.emit("ping");
bus.emit("ping");
```
<details>
<summary>Show Answer</summary>

```text
Once
Always
Always
```
**Why:** Listeners run in registration order. On the first `emit`, both run and `.once` removes itself. On the second `emit`, only `.on` runs.
</details>

---

### Q2. Why is `fs.createReadStream()` preferred over `fs.readFile()` when serving large files in an HTTP server?
<details>
<summary>Show Answer</summary>

- `fs.readFile()` buffers the **entire file in memory** before sending the response, which can exhaust RAM when multiple users download large files simultaneously.
- `fs.createReadStream()` reads the file in small chunks (default 64 KB) and streams them immediately (e.g., via `.pipe(res)`), keeping memory usage constant and lowering time-to-first-byte.
</details>

---

### Q3. Write a custom `OrderProcessor` class that extends `EventEmitter`, emits `"order"` with `{ id, total }`, and logs `"Processed #<id>"` using `.on()`.
<details>
<summary>Show Answer</summary>

```js
const EventEmitter = require("events");

class OrderProcessor extends EventEmitter {
  placeOrder(id, total) {
    this.emit("order", { id, total });
  }
}

const processor = new OrderProcessor();
processor.on("order", ({ id, total }) => {
  console.log(`Processed #${id} (₹${total})`);
});

processor.placeOrder(1, 299);
```
</details>
