# Unit 2: Node.js Modules & Core APIs

---

## 1. Why Modules?
Instead of putting your entire backend into one giant `index.js` file, **modules** let you split code into separate files (e.g., `routes/`, `controllers/`, `db/`) and share functions/objects between them. Each file in Node.js has its own private scope.

---

## 2. CommonJS (`require()` & `module.exports`)
**CommonJS (CJS)** is Node.js's traditional/default module system.

### Exporting (`math.js`)
```js
function add(a, b) {
  return a + b;
}

function subtract(a, b) {
  return a - b;
}

// Export an object with multiple items
module.exports = { add, subtract };

// OR export a single function/value (like Express app):
// module.exports = app;
```

### Importing (`index.js`)
```js
const { add, subtract } = require("./math"); // relative path for custom files
console.log(add(2, 3)); // 5
```

> **Exam Pitfall (`module.exports` vs `exports`):**
> `exports` is just a shorthand reference to `module.exports`.
> - `exports.add = add;` → **Works** (mutates the object).
> - `exports = add;` → **FAILS!** You broke the reference; Node only returns `module.exports`. Always use `module.exports = ...` when exporting a single item or replacing the whole export object.

---

## 3. ES Modules (`import` / `export`)
**ES Modules (ESM)** is the modern JavaScript standard (used in React and modern Node.js).

### How to enable ES Modules in Node.js:
1. Set `"type": "module"` in `package.json`, **OR**
2. Name your files with the `.mjs` extension.

### Exporting & Importing
```js
// math.mjs (or with "type": "module")
export const add = (a, b) => a + b;      // Named export
export default function greet() {        // Default export (max 1 per file)
  return "Hello";
}
```
```js
// index.mjs
import greet, { add } from "./math.mjs"; // Note: file extension is required in Node ESM!
```

### CommonJS vs ES Modules (Exam Comparison)

| Feature | CommonJS (CJS) | ES Modules (ESM) |
| :--- | :--- | :--- |
| **Syntax** | `require()` / `module.exports` | `import` / `export` |
| **Loading** | **Synchronous** (runtime) | **Asynchronous** (static, parsed before running) |
| **File extension** | Optional (`.js` assumed) | Required in Node (`./math.js`) |
| **Top-level `await`** | Not supported | Supported |
| **`__dirname`, `__filename`** | Available automatically | **Not available** directly (must use `import.meta.url`) |

---

## 4. Built-in, Custom, and Third-Party Modules

When you call `require("name")`, Node resolves it in 3 ways:

1. **Built-in (Core) Modules:** Come pre-installed with Node.js (no `npm install` needed).
   - Examples: `fs` (file system), `path` (file paths), `http` (web server), `os` (operating system), `events` (`EventEmitter`), `crypto`.
   ```js
   const fs = require("fs");
   const path = require("path");
   ```
2. **Custom (Local) Modules:** Files you wrote yourself. **Must** start with `./` or `../`.
   ```js
   const userRoutes = require("./routes/userRoutes");
   ```
3. **Third-Party Modules:** Installed via `npm install <pkg>` into `node_modules/` and listed in `package.json`.
   - Examples: `express`, `dotenv`, `jsonwebtoken`, `@prisma/client`.
   ```js
   const express = require("express");
   ```

---

## 5. The `process` Object
`process` is a **global object** in Node.js (no `require` needed) that gives you info and control over the currently running Node.js process.

**Most important `process` properties & methods:**
1. **`process.env`** — Access environment variables (e.g. `PORT`, `DATABASE_URL`, `JWT_SECRET`).
   - Usually loaded from a `.env` file using `require("dotenv").config()`.
   ```js
   const port = process.env.PORT || 3000;
   ```
2. **`process.argv`** — Array of command-line arguments passed when starting the script.
   - `process.argv[0]` = path to `node` executable
   - `process.argv[1]` = path to the `.js` file being run
   - `process.argv[2...]` = user arguments!
   ```bash
   node app.js hello world
   # process.argv[2] === "hello", process.argv[3] === "world"
   ```
3. **`process.exit(code)`** — Immediately terminates the process (`0` = success, `1` = error/failure).
4. **`process.cwd()`** — Returns the **Current Working Directory** (where you ran the `node` command from).
5. **`process.nextTick(fn)`** — Schedules a callback in the microtask queue right after the current operation.

---

## 6. `__dirname` and `__filename`
In CommonJS, Node wraps every file in a module wrapper function that provides two special variables:

- **`__filename`**: Absolute path to the **current file** (including filename).
  - Example: `/Users/ansh/project/src/index.js`
- **`__dirname`**: Absolute path to the **directory containing the current file**.
  - Example: `/Users/ansh/project/src`

### Why `__dirname` vs `process.cwd()` matters in exams!
- `process.cwd()` changes depending on **where you run `node` from** (e.g., running `node src/index.js` from root gives `/project`).
- `__dirname` **always** points to the folder where *that specific JS file lives* (`/project/src`).
- That is why Express `res.sendFile()` requires `path.join(__dirname, "views", "landing.html")` instead of `'./views/landing.html'`!

---

## Practice Questions & Answers (Unit 2)

### Q1. Predict what happens when `index.js` runs this:
```js
// helper.js
exports = function sayHi() {
  console.log("Hi!");
};

// index.js
const sayHi = require("./helper");
sayHi();
```
<details>
<summary>Show Answer</summary>

**Error:** `TypeError: sayHi is not a function`  
**Why:** Reassigning `exports = ...` breaks the reference to `module.exports`. Since `require()` returns `module.exports` (which is still `{}`), `sayHi` is an empty object, not a function. Fix: `module.exports = function sayHi() { ... };`
</details>

---

### Q2. Write a small Node.js CLI script using `process.argv` that takes two numbers from the command line and prints their sum.
Example: `node sum.js 10 25` → prints `35`
<details>
<summary>Show Answer</summary>

```js
const a = Number(process.argv[2]);
const b = Number(process.argv[3]);

if (Number.isNaN(a) || Number.isNaN(b)) {
  console.error("Please provide two valid numbers.");
  process.exit(1);
}

console.log(a + b);
```
*(Remember: `process.argv` elements are always strings, so convert with `Number()`, and user args start at index `2`!)*
</details>

---

### Q3. Why do we use `path.join(__dirname, "views", "index.html")` instead of `"./views/index.html"` or string concatenation (`__dirname + "/views/index.html"`)?
<details>
<summary>Show Answer</summary>

1. **Relative paths (`./views/...`)** resolve relative to `process.cwd()` (where the terminal ran `node`), which breaks if you start the server from a different folder. `__dirname` is always relative to the file itself.
2. **`path.join()`** automatically handles OS-specific path separators (`/` on macOS/Linux vs `\` on Windows) and cleans up extra slashes or `..` segments safely.
</details>

---

### Q4. How does Node.js know the difference between a built-in module, a third-party module, and your own custom module when you call `require(...)`?
<details>
<summary>Show Answer</summary>

- If the string starts with `./`, `../`, or `/` → Node treats it as a **custom (local) file/folder**.
- Otherwise (no slash prefix):
  1. Node checks if it matches a **built-in core module** (`fs`, `http`, `path`, etc.).
  2. If not, Node searches inside **`node_modules/`** folders (walking up the directory tree) for a **third-party package** (`express`, `dotenv`, etc.).
</details>

---

### Q5. You have `"type": "module"` in `package.json`, and your code crashes with `ReferenceError: __dirname is not defined in ES module scope`. Why, and how do you fix it?
<details>
<summary>Show Answer</summary>

**Why:** `__dirname` and `__filename` are only injected by Node's CommonJS module wrapper—they do not exist in ES Modules.  
**Fix in ESM:**
```js
import path from "path";
import { fileURLToPath } from "url";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
```
</details>
