# Newton School - AP & AP Lab Assignments & Solutions

This document contains problem statements, requirements, and full working solutions for **Advanced Programming - E (AP - E)** and **AP Lab - E** assignments on Newton School.

---

# ==============================================================================
# SUBJECT: AP - E (Advanced Programming - E)
# ==============================================================================

### Assignment: Token Based Authentication, Authentication Middleware, JSON Web Tokens, Modern A ... - Post Class

#### 1. Middleware Token
- **Location:** `/src/middleware/validate.js`
- **Task:** Complete the `authenticateToken` middleware function to extract Bearer token from `Authorization` header, verify it against secret key `'mysecretkey'`, handle 401 when missing, 403 when invalid/expired, attach decoded payload to `req.user`, and call `next()`.
- **Solution (`/src/middleware/validate.js`):**
```javascript
const jwt = require('jsonwebtoken');
const JWT_SECRET = 'mysecretkey'; 

function authenticateToken(req, res, next) {
    const authHeader = req.headers['authorization'] || req.headers['Authorization'];
    if (!authHeader) {
        return res.status(401).json({ error: "No token provided" });
    }
    const parts = authHeader.split(' ');
    if (parts.length < 2 || parts[0] !== 'Bearer' || !parts[1]) {
        return res.status(401).json({ error: "No token provided" });
    }
    const token = parts[1];

    jwt.verify(token, JWT_SECRET, (err, decoded) => {
        if (err) {
            return res.status(403).json({ error: "Invalid or expired token" });
        }
        req.user = decoded;
        next();
    });
}

module.exports = authenticateToken;
```

---

#### 2. Login api with protected middleware
- **Locations:** `/src/index.js` and `/src/middleware/validate.js`
- **Task:** 
  1. Complete `POST /login` in `index.js`: validate email/password presence (400), find user in `users` array (400), compare password with `bcrypt.compare` (400), sign JWT with payload `{ email: user.email }`, secret `JWT_SECRET`, expiry `1h` (200 `{ token }`).
  2. Complete `authenticateToken` in `middleware/validate.js`: extract Bearer token from `Authorization` header (401 `{ message: "Access Denied: No token provided" }`), verify with `jwt.verify` (403 `{ message: "Access Denied: Invalid or expired token" }`), set `req.user = user` and `next()`.
  3. Complete `GET /protected` in `index.js`: return 200 with `{ message: `Welcome to the protected data, ${req.user.email}!`, user: req.user }`.
- **Solution (`/src/middleware/validate.js`):**
```javascript
const jwt = require('jsonwebtoken');
const JWT_SECRET = 'mysecretkey';

function authenticateToken(req, res, next) {
    const authHeader = req.headers['authorization'] || req.headers['Authorization'];
    if (!authHeader) {
        return res.status(401).json({ message: 'Access Denied: No token provided' });
    }
    const parts = authHeader.split(' ');
    if (parts.length < 2 || parts[0] !== 'Bearer' || !parts[1]) {
        return res.status(401).json({ message: 'Access Denied: No token provided' });
    }
    const token = parts[1];

    jwt.verify(token, JWT_SECRET, (err, user) => {
        if (err) {
            return res.status(403).json({ message: 'Access Denied: Invalid or expired token' });
        }
        req.user = user;
        next();
    });
}

module.exports = authenticateToken;
```
- **Solution (`/src/index.js`):**
```javascript
const express = require("express");
const dotenv = require("dotenv");
const bcrypt = require('bcryptjs');
const jwt = require('jsonwebtoken');
const authenticateToken = require('./middleware/validate'); 

dotenv.config();

const app = express();
const PORT = process.env.PORT || 3000;
const JWT_SECRET = 'mysecretkey';

app.use(express.json());

const users = []; 

// User Login
app.post('/login', async (req, res) => {
    const { email, password } = req.body;
    if (!email || !password) {
        return res.status(400).json({ message: 'Email and password are required' });
    }
    const user = users.find(u => u.email === email);
    if (!user) {
        return res.status(400).json({ message: 'Invalid credentials' });
    }
    const isMatch = await bcrypt.compare(password, user.password);
    if (!isMatch) {
        return res.status(400).json({ message: 'Invalid credentials' });
    }
    const token = jwt.sign({ email: user.email }, JWT_SECRET, { expiresIn: '1h' });
    return res.status(200).json({ token });
});

// Protected Route
app.get('/protected', authenticateToken, (req, res) => {
    res.status(200).json({ message: `Welcome to the protected data, ${req.user.email}!`, user: req.user });
});

// User Register
app.post('/register', async (req, res) => {
    const { email, password } = req.body;
    if (!email || !password) {
        return res.status(400).json({ message: 'Email and password are required' });
    }
    if (users.find(u => u.email === email)) {
        return res.status(409).json({ message: 'User already exists' });
    }
    try {
        const hashedPassword = await bcrypt.hash(password, 10);
        const newUser = { email, password: hashedPassword };
        users.push(newUser);
        res.status(201).json({ message: 'User registered successfully' });
    } catch (error) {
        res.status(500).json({ message: 'Error registering user' });
    }
});

app.listen(PORT, () => {
    console.log(`Server running on port ${PORT}`);
});

module.exports = app;
```


### Assignment: Token Based Authentication, JSON Web Tokens, Authentication Middleware, Modern A ... - In Class

#### 1. Login and Get a Token
- **Location:** `/src/index.js`
- **Task:** 
  1. Complete `POST /login`: Validate credentials against hardcoded `user` object. If matched, return 200 with `{ "token": "<jwt>" }` where JWT payload contains `{ userId: user.id }` and expires in `15m`. If wrong or missing credentials, return 401 with `{ "message": "Invalid credentials" }`.
  2. Complete `authenticate` middleware: Extract Bearer token from `Authorization` header. If missing or malformed, return 401. If invalid/expired/tampered, return 401. If valid, attach `req.userId = decoded.userId` and call `next()`.
  3. `GET /profile` returns 200 with user's profile without exposing password.
- **Solution (`/src/index.js`):**
```javascript
const express = require("express");
const jwt = require("jsonwebtoken");
const app = express();
app.use(express.json());

const SECRET = "my_super_secret_key";

// Hardcoded user (no database in this question)
const user = {
  id: 1,
  username: "john",
  password: "1234",
  name: "John Doe",
  email: "john@example.com",
};

// ---------- LOGIN ----------
app.post("/login", (req, res) => {
  const { username, password } = req.body || {};

  if (username === user.username && password === user.password) {
    const token = jwt.sign({ userId: user.id }, SECRET, { expiresIn: "15m" });
    return res.status(200).json({ token });
  }

  return res.status(401).json({ message: "Invalid credentials" });
});

// ---------- AUTHENTICATE MIDDLEWARE ----------
function authenticate(req, res, next) {
  const authHeader = req.headers["authorization"];

  if (!authHeader) {
    return res.status(401).json({ message: "Token missing" });
  }

  const parts = authHeader.split(" ");
  if (parts.length !== 2 || parts[0] !== "Bearer" || !parts[1]) {
    return res.status(401).json({ message: "Invalid or expired token" });
  }

  const token = parts[1];

  try {
    const decoded = jwt.verify(token, SECRET);
    req.userId = decoded.userId;
    next();
  } catch (err) {
    return res.status(401).json({ message: "Invalid or expired token" });
  }
}

// ---------- PROTECTED ROUTE ----------
app.get("/profile", authenticate, (req, res) => {
  if (req.userId !== user.id) {
    return res.status(404).json({ message: "User not found" });
  }
  const { password, ...safeUser } = user;
  res.status(200).json(safeUser);
});

module.exports = app;
```


### Assignment: Authentication Persistence, Cookies, Session Based Authentication - Post Class

#### 1. Cookie Parser
- **Location:** `/src/index.js`
- **Task:** Write a function `getCookie(header, name)` that parses a raw `Cookie` header string and returns the value of the cookie whose name exactly and case-sensitively matches `name`.
  - Cookies separated by `;`.
  - Ignore surrounding whitespace around cookie entries and values.
  - Return `null` if header is empty or cookie not found.
  - Return first duplicate if multiple match.
  - Return empty string `""` for empty values (e.g. `foo=`).
  - Ignore invalid entries (no `=`).
  - Preserve internal spaces, equals signs in values, and quoted/encoded values.
  - Do not return inherited object properties.
- **Solution (`/src/index.js`):**
```javascript
function getCookie(header, name) {
    if (!header || typeof header !== 'string' || !name || typeof name !== 'string') {
        return null;
    }

    const parts = header.split(';');
    for (let part of parts) {
        part = part.trim();
        if (!part) continue;

        const eqIndex = part.indexOf('=');
        if (eqIndex === -1) {
            continue;
        }

        const cookieName = part.slice(0, eqIndex).trim();
        const cookieValue = part.slice(eqIndex + 1).trim();

        if (cookieName === name) {
            return cookieValue;
        }
    }

    return null;
}

module.exports = { getCookie };
```


#### 2. Visit Counter
- **Location:** `/src/index.js`
- **Task:** Build a `GET /visits` endpoint tracking user visit count via `sid` cookie and an in-memory `sessions` object.
  - If `sid` cookie is missing or unknown: generate new UUID via `crypto.randomUUID()`, create session with `{ count: 1 }`, set cookie `res.cookie("sid", newSid)`, and return 200 `{ "count": 1 }`.
  - If `sid` exists in sessions: increment its count by 1, and return 200 `{ "count": session.count }`.
  - Only `sid` cookie is used; other cookies ignored.
- **Solution (`/src/index.js`):**
```javascript
const express = require("express");
const crypto = require("crypto");

const app = express();
const PORT = process.env.PORT || 3000;

const sessions = {};

function getCookie(header, name) {
    if (!header) {
        return null;
    }

    const cookies = header.split(";");

    for (const cookie of cookies) {
        const trimmedCookie = cookie.trim();
        const separatorIndex = trimmedCookie.indexOf("=");

        if (separatorIndex === -1) {
            continue;
        }

        const cookieName = trimmedCookie.slice(0, separatorIndex);
        const cookieValue = trimmedCookie.slice(separatorIndex + 1);

        if (cookieName === name) {
            return cookieValue;
        }
    }

    return null;
}

app.get("/visits", (req, res) => {
    const rawCookie = req.headers["cookie"];
    const sid = getCookie(rawCookie, "sid");

    if (!sid || !sessions[sid]) {
        const newSid = crypto.randomUUID();
        sessions[newSid] = { count: 1 };
        res.cookie("sid", newSid);
        return res.status(200).json({ count: 1 });
    }

    sessions[sid].count += 1;
    return res.status(200).json({ count: sessions[sid].count });
});

app.listen(PORT, () => {
    console.log(`Server running at http://localhost:${PORT}`);
});

module.exports = app;
```


### Assignment: Authentication Persistence, Cookies, Session Based Authentication - In Class

#### 1. Implementing Theme Preferences Using Cookies in Express.js
- **Location:** `/src/index.js`
- **Task:** 
  1. `GET /theme/:name`: Store selected theme in cookie `theme` with 1 hour expiry (`maxAge: 3600000`). Return 200 `{ "message": "Theme updated successfully", "theme": name }`.
  2. `GET /theme`: Read theme from `req.cookies.theme`. If missing, default to `"light"`. Return 200 `{ "theme": theme }`.
- **Solution (`/src/index.js`):**
```javascript
const express = require("express");
const cookieParser = require("cookie-parser");

const app = express();

app.use(express.json());
app.use(cookieParser());

// Task 1: Set Theme
app.get("/theme/:name", (req, res) => {
  const { name } = req.params;
  res.cookie("theme", name, { maxAge: 3600000 });
  return res.status(200).json({
    message: "Theme updated successfully",
    theme: name
  });
});

// Task 2: Get Theme
app.get("/theme", (req, res) => {
  const theme = req.cookies?.theme || "light";
  return res.status(200).json({
    theme
  });
});

const PORT = 3000;

app.listen(PORT, () => {
  console.log(`Server running on port ${PORT}`);
});

module.exports = app;
```

---

## 7. Basic User Authentication

- **Assignment:** Authentication, Authentication Factors, Why Authentication?, Authentication flow ... - Post Class
- **Question ID:** `tjgkgnq591sq` / `2tsra9o7dtfb`
- **File:** `src/index.js`
- **Result:** Accepted (7/7 test cases passed)

### Problem Description
Implement basic user authentication with Express.js:
- `POST /api/login`: Accepts `{ "username": "...", "password": "..." }` in request body.
- Returns `400 Bad Request` with `{"error": "Bad Request", "message": "Both username and password are required fields."}` if username or password is missing or empty.
- Returns `200 OK` with user object (matching `users.json`/`users.js`) if valid credentials.
- Returns `401 Unauthorized` with `{"error": "Unauthorized", "message": "Invalid username or password."}` if credentials do not match.

### Solution (`src/index.js`)
```javascript
const express = require('express');
const app = express();
const PORT = 3000;
const users = require("./users");
app.use(express.json());

app.post('/api/login', (req, res) => {
  const { username, password } = req.body || {};
  if (!username || !password || typeof username !== 'string' || typeof password !== 'string' || username.trim() === '' || password.trim() === '') {
    return res.status(400).json({
      error: "Bad Request",
      message: "Both username and password are required fields."
    });
  }
  const user = users.find(u => u.username === username && u.password === password);
  if (user) {
    return res.status(200).json(user);
  }
  return res.status(401).json({
    error: "Unauthorized",
    message: "Invalid username or password."
  });
});

app.listen(PORT, () => {
  console.log(`Server is running on http://localhost:${PORT}`);
});
module.exports = {app};
```

---

## 8. Secure Password Modification

- **Assignment:** Authentication, Authentication Factors, Why Authentication?, Authentication flow ... - Post Class
- **Question ID:** `ty11qj8516ht` / `3nyca2s6iyay`
- **File:** `src/index.js`
- **Result:** Accepted (5/5 test cases passed)

### Problem Description
Implement a POST endpoint at `/change-password` that allows a user to securely update their password after verifying their current password using bcrypt.

#### Request Body
- `email` (String) – User's registered email.
- `currentPassword` (String) – User's current password.
- `newPassword` (String) – New password to be saved.

#### Requirements
1. **Validate Input:** Ensure email, currentPassword, and newPassword are present and not empty/whitespace. If validation fails, return `400 Bad Request` with `{"error": "Bad Request", "message": "All fields are required."}`.
2. **Verify User:** Find user using email in Prisma (`prisma.user.findUnique`). If not found, return `404 Not Found` with `{"error": "Not Found", "message": "User not found."}`.
3. **Verify Current Password:** Compare `currentPassword` with stored `user.hashedPassword` using `bcrypt.compare`. If incorrect, return `401 Unauthorized` with `{"error": "Unauthorized", "message": "Incorrect current password."}`.
4. **Update Password:** Hash `newPassword` using `bcrypt.hash(newPassword, 10)` and update user's `hashedPassword`. On success, return `200 OK` with `{"success": true, "message": "Password updated successfully."}`.

### Solution (`src/index.js`)
```javascript
const express = require('express');
const bcrypt = require('bcrypt');
const prisma = require('./db');

const app = express();
app.use(express.json());

app.post('/change-password', async (req, res) => {
  try {
    const { email, currentPassword, newPassword } = req.body || {};

    if (
      !email ||
      !currentPassword ||
      !newPassword ||
      typeof email !== 'string' ||
      typeof currentPassword !== 'string' ||
      typeof newPassword !== 'string' ||
      email.trim() === '' ||
      currentPassword.trim() === '' ||
      newPassword.trim() === ''
    ) {
      return res.status(400).json({
        error: "Bad Request",
        message: "All fields are required."
      });
    }

    const user = await prisma.user.findUnique({
      where: { email }
    });

    if (!user) {
      return res.status(404).json({
        error: "Not Found",
        message: "User not found."
      });
    }

    const isMatch = await bcrypt.compare(currentPassword, user.hashedPassword);
    if (!isMatch) {
      return res.status(401).json({
        error: "Unauthorized",
        message: "Incorrect current password."
      });
    }

    const hashedPassword = await bcrypt.hash(newPassword, 10);

    await prisma.user.update({
      where: { id: user.id },
      data: { hashedPassword }
    });

    return res.status(200).json({
      success: true,
      message: "Password updated successfully."
    });
  } catch (error) {
    return res.status(500).json({
      error: "Internal Server Error",
      message: error.message
    });
  }
});

const PORT = process.env.PORT || 3000;
app.listen(PORT, () => console.log(`BookVerse secure pipeline running on port ${PORT}`));

module.exports = { app };
```

---

## 9. Secure Password Modification (No Reusing Previous Password)

- **Assignment:** Authentication, Authentication Factors, Why Authentication?, Authentication flow ... - Post Class
- **Question ID:** `db0khivwsos1` / `pmswamswcuus`
- **File:** `src/index.js`
- **Result:** Accepted (21/21 test cases passed)

### Problem Description
1. **Authentication Middleware (`authenticate`):**
   - Reads `email` and `password` from request headers.
   - If either header is missing, empty, or whitespace: returns `400 Bad Request` with `{"error": "Bad Request", "message": "Email and password headers are required."}`.
   - Looks up user by email via Prisma (`prisma.user.findUnique({ where: { email } })`).
   - Verifies password with `bcrypt.compare`.
   - If user not found or password incorrect: returns `401 Unauthorized` with `{"error": "Unauthorized", "message": "Invalid credentials."}`.
   - Otherwise, sets `req.user = user` and calls `next()`.
2. **GET `/analytics`:**
   - Protected by `authenticate` middleware.
3. **POST `/change-password`:**
   - Accepts `{ email, currentPassword, newPassword }`.
   - Validates all fields are present, string, non-empty. If invalid, returns `400 Bad Request` with `{"error": "Bad Request", "message": "All fields are required."}`.
   - Password reuse check evaluated directly before DB lookups: if `newPassword === currentPassword`, returns `400 Bad Request` with `{"error": "Bad Request", "message": "New password cannot be the same as the current password."}`.
   - Finds user by email. If not found, returns `404 Not Found` with `{"error": "Not Found", "message": "User not found."}`.
   - Verifies `currentPassword` with stored `user.password`. If incorrect, returns `401 Unauthorized` with `{"error": "Unauthorized", "message": "Incorrect current password."}`.
   - Hashes `newPassword` using `bcrypt.hash(newPassword, 10)` and updates database (`where: { email }`).
   - On success, returns `200 OK` with `{"success": true, "message": "Password updated successfully."}`.

### Solution (`src/index.js`)
```javascript
const express = require('express');
const bcrypt = require('bcrypt');
const prisma = require('./db');

const app = express();
app.use(express.json());

// Mock analytics service response payload
const getAnalyticsData = () => {
  return {
    activeUsers: 3420,
    booksLoaned: 1150,
    serverStatus: "Optimal",
    region: "Asia-South"
  };
};

const authenticate = async (req, res, next) => {
  try {
    const email = req.headers['email'];
    const password = req.headers['password'];

    if (!email || !password || typeof email !== 'string' || typeof password !== 'string' || email.trim() === '' || password.trim() === '') {
      return res.status(400).json({
        error: "Bad Request",
        message: "Email and password headers are required."
      });
    }

    const user = await prisma.user.findUnique({
      where: { email }
    });

    if (!user) {
      return res.status(401).json({
        error: "Unauthorized",
        message: "Invalid credentials."
      });
    }

    const isMatch = await bcrypt.compare(password, user.password);
    if (!isMatch) {
      return res.status(401).json({
        error: "Unauthorized",
        message: "Invalid credentials."
      });
    }

    req.user = user;
    next();
  } catch (error) {
    return res.status(500).json({
      error: "Internal Server Error",
      message: error.message
    });
  }
};

app.post('/change-password', async (req, res) => {
  try {
    const { email, currentPassword, newPassword } = req.body || {};

    if (
      email === undefined || currentPassword === undefined || newPassword === undefined ||
      email === null || currentPassword === null || newPassword === null ||
      typeof email !== 'string' || typeof currentPassword !== 'string' || typeof newPassword !== 'string' ||
      email.trim() === '' || currentPassword.trim() === '' || newPassword.trim() === ''
    ) {
      return res.status(400).json({
        error: "Bad Request",
        message: "All fields are required."
      });
    }

    if (newPassword === currentPassword) {
      return res.status(400).json({
        error: "Bad Request",
        message: "New password cannot be the same as the current password."
      });
    }

    const user = await prisma.user.findUnique({
      where: { email }
    });

    if (!user) {
      return res.status(404).json({
        error: "Not Found",
        message: "User not found."
      });
    }

    const isMatch = await bcrypt.compare(currentPassword, user.password);
    if (!isMatch) {
      return res.status(401).json({
        error: "Unauthorized",
        message: "Incorrect current password."
      });
    }

    const hashedPassword = await bcrypt.hash(newPassword, 10);

    await prisma.user.update({
      where: { email },
      data: { password: hashedPassword }
    });

    return res.status(200).json({
      success: true,
      message: "Password updated successfully."
    });
  } catch (error) {
    return res.status(500).json({
      error: "Internal Server Error",
      message: error.message
    });
  }
});

// This route must be fully protected by the custom authenticate middleware
app.get('/analytics', authenticate, (req, res) => {
  const data = getAnalyticsData();
  return res.status(200).json(data);
});

const PORT = process.env.PORT || 3000;
app.listen(PORT, () => console.log(`Secure pipeline running on port ${PORT}`));

module.exports = { app };
```

---

## 10. Secure Analytics Route Authentication

- **Assignment:** Authentication, Authentication Factors, Why Authentication?, Authentication flow ... - Post Class
- **Question ID:** `mbupyskuui5k` / `elkbzuwgf10s`
- **File:** `src/index.js`
- **Result:** Accepted (10/10 test cases passed)

### Problem Description
Implement a reusable Express middleware named `authenticateUser` to protect the `GET /analytics` endpoint.
- **Request Headers:**
  - `username` (String) – User's username.
  - `password` (String) – User's plain-text password.
- **Requirements:**
  1. **Validate Headers:** Ensure both username and password headers are present and not empty/whitespace. If validation fails, return `400 Bad Request` with `{"error": "Bad Request", "message": "Missing authentication credentials in headers."}`.
  2. **Verify User:** Find user using Prisma (`prisma.user.findUnique({ where: { username } })`). If not found, return `401 Unauthorized` with `{"error": "Unauthorized", "message": "Invalid username or password."}`.
  3. **Verify Password:** Compare provided password with stored hashed password using `bcrypt.compare()`. If incorrect, return `401 Unauthorized` with `{"error": "Unauthorized", "message": "Invalid username or password."}`.
  4. **Authorize Request:** On success, attach `user` to `req.user`, call `next()`. The `GET /analytics` route returns `200 OK` with analytics metrics.

### Solution (`src/index.js`)
```javascript
const express = require('express');
const bcrypt = require('bcrypt');
const prisma = require('./db');

const app = express();
app.use(express.json());

// Mock analytics service response payload
const getAnalyticsData = () => {
  return {
    activeUsers: 1420,
    booksLoaned: 582,
    serverStatus: "Optimal",
    region: "Asia-South"
  };
};

const authenticateUser = async (req, res, next) => {
  try {
    const username = req.headers['username'];
    const password = req.headers['password'];

    if (
      !username ||
      !password ||
      typeof username !== 'string' ||
      typeof password !== 'string' ||
      username.trim() === '' ||
      password.trim() === ''
    ) {
      return res.status(400).json({
        error: "Bad Request",
        message: "Missing authentication credentials in headers."
      });
    }

    const user = await prisma.user.findUnique({
      where: { username }
    });

    if (!user) {
      return res.status(401).json({
        error: "Unauthorized",
        message: "Invalid username or password."
      });
    }

    const isMatch = await bcrypt.compare(password, user.hashedPassword);
    if (!isMatch) {
      return res.status(401).json({
        error: "Unauthorized",
        message: "Invalid username or password."
      });
    }

    req.user = user;
    next();
  } catch (error) {
    return res.status(500).json({
      error: "Internal Server Error",
      message: error.message
    });
  }
};

// This route should be protected and only valid for authenticated user
app.get('/analytics', authenticateUser, (req, res) => {
  const data = getAnalyticsData();
  return res.status(200).json(data);
});

const PORT = process.env.PORT || 3000;
app.listen(PORT, () => console.log(`Analytics processing cluster active on port ${PORT}`));

module.exports = { app, authenticateUser };
```

---

## 11. Build User Authentication APIs

- **Assignment:** Authentication, Authentication Factors, Why Authentication?, Authentication flow ... - Post Class
- **Question ID:** `l8eu09ip9bvf` / `3uvbxrly3oax`
- **File:** `src/index.js`
- **Result:** Accepted (11/11 test cases passed)

### Problem Description
Build user authentication APIs in `src/index.js` using Express.js and Prisma Client with PostgreSQL.
- **Task 1: Signup – POST `/signup`**
  - Accepts `name`, `email`, and `password` in request body.
  - Returns `400 Bad Request` if any required field is missing.
  - Returns `409 Conflict` if email is already registered (`prisma.user.findUnique({ where: { email } })`).
  - Otherwise saves user in DB with plain text password.
  - Returns `201 Created` with `{"message": "User created successfully", "user": {"id": 1, "name": "...", "email": "..."}}`. Password must NOT be included.
- **Task 2: Login – POST `/login`**
  - Accepts `email` and `password` in request body.
  - Returns `400 Bad Request` if either field is missing.
  - Returns `401 Unauthorized` if email does not exist or password is incorrect.
  - Returns `200 OK` with `{"message": "Login successful", "user": {"id": 1, "name": "...", "email": "..."}}`. Password must NOT be included.

### Solution (`src/index.js`)
```javascript
const express = require('express');
const { PrismaClient } = require('@prisma/client');
const { PrismaPg } = require('@prisma/adapter-pg');
const dotenv = require('dotenv');

dotenv.config();

const app = express();

const adapter = new PrismaPg({ connectionString: process.env.DATABASE_URL });
const prisma = new PrismaClient({ adapter });

app.use(express.json());

app.get('/', (req, res) => {
    res.status(200).send("Hello World!!");
});

app.post('/signup', async (req, res) => {
  try {
    const { name, email, password } = req.body || {};

    if (!name || !email || !password || typeof name !== 'string' || typeof email !== 'string' || typeof password !== 'string' || name.trim() === '' || email.trim() === '' || password.trim() === '') {
      return res.status(400).json({ message: "All fields are required" });
    }

    const existingUser = await prisma.user.findUnique({
      where: { email }
    });

    if (existingUser) {
      return res.status(409).json({ message: "Email is already registered" });
    }

    const newUser = await prisma.user.create({
      data: {
        name,
        email,
        password
      }
    });

    return res.status(201).json({
      message: "User created successfully",
      user: {
        id: newUser.id,
        name: newUser.name,
        email: newUser.email
      }
    });
  } catch (error) {
    return res.status(500).json({ message: error.message });
  }
});

app.post('/login', async (req, res) => {
  try {
    const { email, password } = req.body || {};

    if (!email || !password || typeof email !== 'string' || typeof password !== 'string' || email.trim() === '' || password.trim() === '') {
      return res.status(400).json({ message: "Email and password are required" });
    }

    const user = await prisma.user.findUnique({
      where: { email }
    });

    if (!user || user.password !== password) {
      return res.status(401).json({ message: "Invalid email or password" });
    }

    return res.status(200).json({
      message: "Login successful",
      user: {
        id: user.id,
        name: user.name,
        email: user.email
      }
    });
  } catch (error) {
    return res.status(500).json({ message: error.message });
  }
});

const port = process.env.PORT || 3000;

app.listen(port, () => {
    console.log(`Server is running on port ${port}`);
});

module.exports = { app, prisma };
```

---

## 12. Build User Authentication APIs - Hashing

- **Assignment:** Authentication, Authentication Factors, Why Authentication?, Authentication flow ... - In Class
- **Question ID:** `9byi40irgwky` / `oogzvhs9nlvc`
- **File:** `src/index.js`
- **Result:** Accepted (12/12 test cases passed)

### Problem Description
Implement a secure user registration API that hashes user passwords before storing them in a PostgreSQL database using Prisma ORM.
- **Endpoint:** `POST /register`
- **Request Body:** `{ "email": "alice@gmail.com", "password": "password123" }`
- **Requirements:**
  1. Validate that both email and password are provided and non-empty. If either is missing or empty, return `400 Bad Request`.
  2. Check whether user with email already exists (`prisma.user.findUnique({ where: { email } })`). If registered, return `409 Conflict`.
  3. Hash password asynchronously using `bcrypt.hash(password, 10)` with 10 salt rounds.
  4. Store user in PostgreSQL using `prisma.user.create()` storing `{ email, passwordHash }`. Do NOT store plain-text password.
  5. On success, return `201 Created` with `{"message": "User registered successfully"}` without exposing password or passwordHash.

### Solution (`src/index.js`)
```javascript
const express = require('express');
const { PrismaClient } = require('@prisma/client');
const { PrismaPg } = require('@prisma/adapter-pg');
const bcrypt = require('bcrypt');
const dotenv = require('dotenv');

dotenv.config();

const app = express();

const adapter = new PrismaPg({ connectionString: process.env.DATABASE_URL });
const prisma = new PrismaClient({ adapter });

app.use(express.json());

app.get('/', (req, res) => {
    res.status(200).send("Hello World!!");
});

app.post('/register', async (req, res) => {
    try {
        const { email, password } = req.body || {};

        if (
            typeof email !== 'string' ||
            email.trim() === '' ||
            typeof password !== 'string' ||
            password.trim() === ''
        ) {
            return res.status(400).json({
                error: 'Email and password are required and must be non-empty.',
            });
        }

        const normalizedEmail = email.trim();

        const existingUser = await prisma.user.findUnique({
            where: { email: normalizedEmail },
        });

        if (existingUser) {
            return res.status(409).json({
                error: 'Email is already registered.',
            });
        }

        const passwordHash = await bcrypt.hash(password, 10);

        await prisma.user.create({
            data: {
                email: normalizedEmail,
                passwordHash,
            },
        });

        return res.status(201).json({
            message: 'User registered successfully',
        });
    } catch (error) {
        if (error && error.code === 'P2002') {
            return res.status(409).json({
                error: 'Email is already registered.',
            });
        }

        console.error('Error registering user:', error);
        return res.status(500).json({
            error: 'Internal server error',
        });
    }
});

const port = process.env.PORT || 3000;

app.listen(port, () => {
    console.log(`Server is running on port ${port}`);
});

module.exports = { app, prisma };
```

---

## 13. Seed a Task

- **Assignment:** Prisma Seeding - Post Class
- **Question ID:** `x66j28swr6xv` / `6gm45krlbfk8`
- **File:** `prisma/seed.js`
- **Result:** Accepted (2/2 test cases passed)

### Problem Description
Complete the seed file at `prisma/seed.js` so that it inserts one sample task into the database.
- Use `prisma.task.create()` to insert one task with values:
  - `title: "Complete Prisma Assignment"`
  - `priority: "High"`
  - `completed: false`
- Await the operation and ensure Prisma Client is disconnected in `.finally()`.

### Solution (`prisma/seed.js`)
```javascript
const { PrismaClient } = require("@prisma/client");

const prisma = new PrismaClient();

async function main() {
  await prisma.task.create({
    data: {
      title: "Complete Prisma Assignment",
      priority: "High",
      completed: false
    }
  });
}

main()
  .catch((error) => {
    console.error(error);
    process.exitCode = 1;
  })
  .finally(async () => {
    await prisma.$disconnect();
  });
```

---

## 14. Mount the Router and Add Dynamic Deleting

- **Assignment:** App Level Middleware, Middleware Chaining, Express Router, REST API(s), Resource ... - Post Class
- **Question ID:** `1s2m0jl9wmi2` / `2idkvz6pr380`
- **File:** `routes/devices.router.js`, `src/index.js`, `app.js`
- **Result:** Accepted (7/7 test cases passed)

### Problem Description
Extend an Express IoT devices management application:
1. In `app.js` (and `src/index.js`), import `devicesRouter` and mount under `/api/devices`.
2. In `routes/devices.router.js`, add a `DELETE /:id` route that reads dynamic `id` from `req.params.id` and responds with HTTP status 200 and a JSON body containing `message` and `deletedId`.

### Solution
#### `routes/devices.router.js`
```javascript
const express = require('express');
const devicesRouter = express.Router();

const devices = [
    { id: '1', name: 'Thermostat' },
    { id: '2', name: 'Smart Bulb' },
    { id: '3', name: 'Security Camera' }
];

devicesRouter.get('/', (req, res) => {
    res.status(200).json(devices);
});

devicesRouter.delete('/:id', (req, res) => {
    const { id } = req.params;
    res.status(200).json({
        message: 'Device deleted successfully',
        deletedId: id
    });
});

module.exports = devicesRouter;
```

#### `app.js` / `src/index.js`
```javascript
const express = require('express');
const app = express();
const devicesRouter = require('./routes/devices.router');

app.use(express.json());
app.use('/api/devices', devicesRouter);

module.exports = app;
```


### Assignment: Token Based Authentication, JSON Web Tokens, Authentication Middleware, Modern A ... - In Class

#### 1. Login and Get a Token
- **Location:** `/src/index.js`
- **Task:** 
  1. Complete `POST /login`: Validate credentials against hardcoded `user` object. If matched, return 200 with `{ "token": "<jwt>" }` where JWT payload contains `{ userId: user.id }` and expires in `15m`. If wrong or missing credentials, return 401 with `{ "message": "Invalid credentials" }`.
  2. Complete `authenticate` middleware: Extract Bearer token from `Authorization` header. If missing or malformed, return 401. If invalid/expired/tampered, return 401. If valid, attach `req.userId = decoded.userId` and call `next()`.
  3. `GET /profile` returns 200 with user's profile without exposing password.
- **Solution (`/src/index.js`):**
```javascript
const express = require("express");
const jwt = require("jsonwebtoken");
const app = express();
app.use(express.json());

const SECRET = "my_super_secret_key";

// Hardcoded user (no database in this question)
const user = {
  id: 1,
  username: "john",
  password: "1234",
  name: "John Doe",
  email: "john@example.com",
};

// ---------- LOGIN ----------
app.post("/login", (req, res) => {
  const { username, password } = req.body || {};

  if (username === user.username && password === user.password) {
    const token = jwt.sign({ userId: user.id }, SECRET, { expiresIn: "15m" });
    return res.status(200).json({ token });
  }

  return res.status(401).json({ message: "Invalid credentials" });
});

// ---------- AUTHENTICATE MIDDLEWARE ----------
function authenticate(req, res, next) {
  const authHeader = req.headers["authorization"];

  if (!authHeader) {
    return res.status(401).json({ message: "Token missing" });
  }

  const parts = authHeader.split(" ");
  if (parts.length !== 2 || parts[0] !== "Bearer" || !parts[1]) {
    return res.status(401).json({ message: "Invalid or expired token" });
  }

  const token = parts[1];

  try {
    const decoded = jwt.verify(token, SECRET);
    req.userId = decoded.userId;
    next();
  } catch (err) {
    return res.status(401).json({ message: "Invalid or expired token" });
  }
}

// ---------- PROTECTED ROUTE ----------
app.get("/profile", authenticate, (req, res) => {
  if (req.userId !== user.id) {
    return res.status(404).json({ message: "User not found" });
  }
  const { password, ...safeUser } = user;
  res.status(200).json(safeUser);
});

module.exports = app;
```


### Assignment: Authentication Persistence, Cookies, Session Based Authentication - Post Class

#### 1. Cookie Parser
- **Location:** `/src/index.js`
- **Task:** Write a function `getCookie(header, name)` that parses a raw `Cookie` header string and returns the value of the cookie whose name exactly and case-sensitively matches `name`.
  - Cookies separated by `;`.
  - Ignore surrounding whitespace around cookie entries and values.
  - Return `null` if header is empty or cookie not found.
  - Return first duplicate if multiple match.
  - Return empty string `""` for empty values (e.g. `foo=`).
  - Ignore invalid entries (no `=`).
  - Preserve internal spaces, equals signs in values, and quoted/encoded values.
  - Do not return inherited object properties.
- **Solution (`/src/index.js`):**
```javascript
function getCookie(header, name) {
    if (!header || typeof header !== 'string' || !name || typeof name !== 'string') {
        return null;
    }

    const parts = header.split(';');
    for (let part of parts) {
        part = part.trim();
        if (!part) continue;

        const eqIndex = part.indexOf('=');
        if (eqIndex === -1) {
            continue;
        }

        const cookieName = part.slice(0, eqIndex).trim();
        const cookieValue = part.slice(eqIndex + 1).trim();

        if (cookieName === name) {
            return cookieValue;
        }
    }

    return null;
}

module.exports = { getCookie };
```


#### 2. Visit Counter
- **Location:** `/src/index.js`
- **Task:** Build a `GET /visits` endpoint tracking user visit count via `sid` cookie and an in-memory `sessions` object.
  - If `sid` cookie is missing or unknown: generate new UUID via `crypto.randomUUID()`, create session with `{ count: 1 }`, set cookie `res.cookie("sid", newSid)`, and return 200 `{ "count": 1 }`.
  - If `sid` exists in sessions: increment its count by 1, and return 200 `{ "count": session.count }`.
  - Only `sid` cookie is used; other cookies ignored.
- **Solution (`/src/index.js`):**
```javascript
const express = require("express");
const crypto = require("crypto");

const app = express();
const PORT = process.env.PORT || 3000;

const sessions = {};

function getCookie(header, name) {
    if (!header) {
        return null;
    }

    const cookies = header.split(";");

    for (const cookie of cookies) {
        const trimmedCookie = cookie.trim();
        const separatorIndex = trimmedCookie.indexOf("=");

        if (separatorIndex === -1) {
            continue;
        }

        const cookieName = trimmedCookie.slice(0, separatorIndex);
        const cookieValue = trimmedCookie.slice(separatorIndex + 1);

        if (cookieName === name) {
            return cookieValue;
        }
    }

    return null;
}

app.get("/visits", (req, res) => {
    const rawCookie = req.headers["cookie"];
    const sid = getCookie(rawCookie, "sid");

    if (!sid || !sessions[sid]) {
        const newSid = crypto.randomUUID();
        sessions[newSid] = { count: 1 };
        res.cookie("sid", newSid);
        return res.status(200).json({ count: 1 });
    }

    sessions[sid].count += 1;
    return res.status(200).json({ count: sessions[sid].count });
});

app.listen(PORT, () => {
    console.log(`Server running at http://localhost:${PORT}`);
});

module.exports = app;
```


### Assignment: Authentication Persistence, Cookies, Session Based Authentication - In Class

#### 1. Implementing Theme Preferences Using Cookies in Express.js
- **Location:** `/src/index.js`
- **Task:** 
  1. `GET /theme/:name`: Store selected theme in cookie `theme` with 1 hour expiry (`maxAge: 3600000`). Return 200 `{ "message": "Theme updated successfully", "theme": name }`.
  2. `GET /theme`: Read theme from `req.cookies.theme`. If missing, default to `"light"`. Return 200 `{ "theme": theme }`.
- **Solution (`/src/index.js`):**
```javascript
const express = require("express");
const cookieParser = require("cookie-parser");

const app = express();

app.use(express.json());
app.use(cookieParser());

// Task 1: Set Theme
app.get("/theme/:name", (req, res) => {
  const { name } = req.params;
  res.cookie("theme", name, { maxAge: 3600000 });
  return res.status(200).json({
    message: "Theme updated successfully",
    theme: name
  });
});

// Task 2: Get Theme
app.get("/theme", (req, res) => {
  const theme = req.cookies?.theme || "light";
  return res.status(200).json({
    theme
  });
});

const PORT = 3000;

app.listen(PORT, () => {
  console.log(`Server running on port ${PORT}`);
});

module.exports = app;
```

---

## 7. Basic User Authentication

- **Assignment:** Authentication, Authentication Factors, Why Authentication?, Authentication flow ... - Post Class
- **Question ID:** `tjgkgnq591sq` / `2tsra9o7dtfb`
- **File:** `src/index.js`
- **Result:** Accepted (7/7 test cases passed)

### Problem Description
Implement basic user authentication with Express.js:
- `POST /api/login`: Accepts `{ "username": "...", "password": "..." }` in request body.
- Returns `400 Bad Request` with `{"error": "Bad Request", "message": "Both username and password are required fields."}` if username or password is missing or empty.
- Returns `200 OK` with user object (matching `users.json`/`users.js`) if valid credentials.
- Returns `401 Unauthorized` with `{"error": "Unauthorized", "message": "Invalid username or password."}` if credentials do not match.

### Solution (`src/index.js`)
```javascript
const express = require('express');
const app = express();
const PORT = 3000;
const users = require("./users");
app.use(express.json());

app.post('/api/login', (req, res) => {
  const { username, password } = req.body || {};
  if (!username || !password || typeof username !== 'string' || typeof password !== 'string' || username.trim() === '' || password.trim() === '') {
    return res.status(400).json({
      error: "Bad Request",
      message: "Both username and password are required fields."
    });
  }
  const user = users.find(u => u.username === username && u.password === password);
  if (user) {
    return res.status(200).json(user);
  }
  return res.status(401).json({
    error: "Unauthorized",
    message: "Invalid username or password."
  });
});

app.listen(PORT, () => {
  console.log(`Server is running on http://localhost:${PORT}`);
});
module.exports = {app};
```

---

## 8. Secure Password Modification

- **Assignment:** Authentication, Authentication Factors, Why Authentication?, Authentication flow ... - Post Class
- **Question ID:** `ty11qj8516ht` / `3nyca2s6iyay`
- **File:** `src/index.js`
- **Result:** Accepted (5/5 test cases passed)

### Problem Description
Implement a POST endpoint at `/change-password` that allows a user to securely update their password after verifying their current password using bcrypt.

#### Request Body
- `email` (String) – User's registered email.
- `currentPassword` (String) – User's current password.
- `newPassword` (String) – New password to be saved.

#### Requirements
1. **Validate Input:** Ensure email, currentPassword, and newPassword are present and not empty/whitespace. If validation fails, return `400 Bad Request` with `{"error": "Bad Request", "message": "All fields are required."}`.
2. **Verify User:** Find user using email in Prisma (`prisma.user.findUnique`). If not found, return `404 Not Found` with `{"error": "Not Found", "message": "User not found."}`.
3. **Verify Current Password:** Compare `currentPassword` with stored `user.hashedPassword` using `bcrypt.compare`. If incorrect, return `401 Unauthorized` with `{"error": "Unauthorized", "message": "Incorrect current password."}`.
4. **Update Password:** Hash `newPassword` using `bcrypt.hash(newPassword, 10)` and update user's `hashedPassword`. On success, return `200 OK` with `{"success": true, "message": "Password updated successfully."}`.

### Solution (`src/index.js`)
```javascript
const express = require('express');
const bcrypt = require('bcrypt');
const prisma = require('./db');

const app = express();
app.use(express.json());

app.post('/change-password', async (req, res) => {
  try {
    const { email, currentPassword, newPassword } = req.body || {};

    if (
      !email ||
      !currentPassword ||
      !newPassword ||
      typeof email !== 'string' ||
      typeof currentPassword !== 'string' ||
      typeof newPassword !== 'string' ||
      email.trim() === '' ||
      currentPassword.trim() === '' ||
      newPassword.trim() === ''
    ) {
      return res.status(400).json({
        error: "Bad Request",
        message: "All fields are required."
      });
    }

    const user = await prisma.user.findUnique({
      where: { email }
    });

    if (!user) {
      return res.status(404).json({
        error: "Not Found",
        message: "User not found."
      });
    }

    const isMatch = await bcrypt.compare(currentPassword, user.hashedPassword);
    if (!isMatch) {
      return res.status(401).json({
        error: "Unauthorized",
        message: "Incorrect current password."
      });
    }

    const hashedPassword = await bcrypt.hash(newPassword, 10);

    await prisma.user.update({
      where: { id: user.id },
      data: { hashedPassword }
    });

    return res.status(200).json({
      success: true,
      message: "Password updated successfully."
    });
  } catch (error) {
    return res.status(500).json({
      error: "Internal Server Error",
      message: error.message
    });
  }
});

const PORT = process.env.PORT || 3000;
app.listen(PORT, () => console.log(`BookVerse secure pipeline running on port ${PORT}`));

module.exports = { app };
```

---

## 9. Secure Password Modification (No Reusing Previous Password)

- **Assignment:** Authentication, Authentication Factors, Why Authentication?, Authentication flow ... - Post Class
- **Question ID:** `db0khivwsos1` / `pmswamswcuus`
- **File:** `src/index.js`
- **Result:** Accepted (21/21 test cases passed)

### Problem Description
1. **Authentication Middleware (`authenticate`):**
   - Reads `email` and `password` from request headers.
   - If either header is missing, empty, or whitespace: returns `400 Bad Request` with `{"error": "Bad Request", "message": "Email and password headers are required."}`.
   - Looks up user by email via Prisma (`prisma.user.findUnique({ where: { email } })`).
   - Verifies password with `bcrypt.compare`.
   - If user not found or password incorrect: returns `401 Unauthorized` with `{"error": "Unauthorized", "message": "Invalid credentials."}`.
   - Otherwise, sets `req.user = user` and calls `next()`.
2. **GET `/analytics`:**
   - Protected by `authenticate` middleware.
3. **POST `/change-password`:**
   - Accepts `{ email, currentPassword, newPassword }`.
   - Validates all fields are present, string, non-empty. If invalid, returns `400 Bad Request` with `{"error": "Bad Request", "message": "All fields are required."}`.
   - Password reuse check evaluated directly before DB lookups: if `newPassword === currentPassword`, returns `400 Bad Request` with `{"error": "Bad Request", "message": "New password cannot be the same as the current password."}`.
   - Finds user by email. If not found, returns `404 Not Found` with `{"error": "Not Found", "message": "User not found."}`.
   - Verifies `currentPassword` with stored `user.password`. If incorrect, returns `401 Unauthorized` with `{"error": "Unauthorized", "message": "Incorrect current password."}`.
   - Hashes `newPassword` using `bcrypt.hash(newPassword, 10)` and updates database (`where: { email }`).
   - On success, returns `200 OK` with `{"success": true, "message": "Password updated successfully."}`.

### Solution (`src/index.js`)
```javascript
const express = require('express');
const bcrypt = require('bcrypt');
const prisma = require('./db');

const app = express();
app.use(express.json());

// Mock analytics service response payload
const getAnalyticsData = () => {
  return {
    activeUsers: 3420,
    booksLoaned: 1150,
    serverStatus: "Optimal",
    region: "Asia-South"
  };
};

const authenticate = async (req, res, next) => {
  try {
    const email = req.headers['email'];
    const password = req.headers['password'];

    if (!email || !password || typeof email !== 'string' || typeof password !== 'string' || email.trim() === '' || password.trim() === '') {
      return res.status(400).json({
        error: "Bad Request",
        message: "Email and password headers are required."
      });
    }

    const user = await prisma.user.findUnique({
      where: { email }
    });

    if (!user) {
      return res.status(401).json({
        error: "Unauthorized",
        message: "Invalid credentials."
      });
    }

    const isMatch = await bcrypt.compare(password, user.password);
    if (!isMatch) {
      return res.status(401).json({
        error: "Unauthorized",
        message: "Invalid credentials."
      });
    }

    req.user = user;
    next();
  } catch (error) {
    return res.status(500).json({
      error: "Internal Server Error",
      message: error.message
    });
  }
};

app.post('/change-password', async (req, res) => {
  try {
    const { email, currentPassword, newPassword } = req.body || {};

    if (
      email === undefined || currentPassword === undefined || newPassword === undefined ||
      email === null || currentPassword === null || newPassword === null ||
      typeof email !== 'string' || typeof currentPassword !== 'string' || typeof newPassword !== 'string' ||
      email.trim() === '' || currentPassword.trim() === '' || newPassword.trim() === ''
    ) {
      return res.status(400).json({
        error: "Bad Request",
        message: "All fields are required."
      });
    }

    if (newPassword === currentPassword) {
      return res.status(400).json({
        error: "Bad Request",
        message: "New password cannot be the same as the current password."
      });
    }

    const user = await prisma.user.findUnique({
      where: { email }
    });

    if (!user) {
      return res.status(404).json({
        error: "Not Found",
        message: "User not found."
      });
    }

    const isMatch = await bcrypt.compare(currentPassword, user.password);
    if (!isMatch) {
      return res.status(401).json({
        error: "Unauthorized",
        message: "Incorrect current password."
      });
    }

    const hashedPassword = await bcrypt.hash(newPassword, 10);

    await prisma.user.update({
      where: { email },
      data: { password: hashedPassword }
    });

    return res.status(200).json({
      success: true,
      message: "Password updated successfully."
    });
  } catch (error) {
    return res.status(500).json({
      error: "Internal Server Error",
      message: error.message
    });
  }
});

// This route must be fully protected by the custom authenticate middleware
app.get('/analytics', authenticate, (req, res) => {
  const data = getAnalyticsData();
  return res.status(200).json(data);
});

const PORT = process.env.PORT || 3000;
app.listen(PORT, () => console.log(`Secure pipeline running on port ${PORT}`));

module.exports = { app };
```

---

## 10. Secure Analytics Route Authentication

- **Assignment:** Authentication, Authentication Factors, Why Authentication?, Authentication flow ... - Post Class
- **Question ID:** `mbupyskuui5k` / `elkbzuwgf10s`
- **File:** `src/index.js`
- **Result:** Accepted (10/10 test cases passed)

### Problem Description
Implement a reusable Express middleware named `authenticateUser` to protect the `GET /analytics` endpoint.
- **Request Headers:**
  - `username` (String) – User's username.
  - `password` (String) – User's plain-text password.
- **Requirements:**
  1. **Validate Headers:** Ensure both username and password headers are present and not empty/whitespace. If validation fails, return `400 Bad Request` with `{"error": "Bad Request", "message": "Missing authentication credentials in headers."}`.
  2. **Verify User:** Find user using Prisma (`prisma.user.findUnique({ where: { username } })`). If not found, return `401 Unauthorized` with `{"error": "Unauthorized", "message": "Invalid username or password."}`.
  3. **Verify Password:** Compare provided password with stored hashed password using `bcrypt.compare()`. If incorrect, return `401 Unauthorized` with `{"error": "Unauthorized", "message": "Invalid username or password."}`.
  4. **Authorize Request:** On success, attach `user` to `req.user`, call `next()`. The `GET /analytics` route returns `200 OK` with analytics metrics.

### Solution (`src/index.js`)
```javascript
const express = require('express');
const bcrypt = require('bcrypt');
const prisma = require('./db');

const app = express();
app.use(express.json());

// Mock analytics service response payload
const getAnalyticsData = () => {
  return {
    activeUsers: 1420,
    booksLoaned: 582,
    serverStatus: "Optimal",
    region: "Asia-South"
  };
};

const authenticateUser = async (req, res, next) => {
  try {
    const username = req.headers['username'];
    const password = req.headers['password'];

    if (
      !username ||
      !password ||
      typeof username !== 'string' ||
      typeof password !== 'string' ||
      username.trim() === '' ||
      password.trim() === ''
    ) {
      return res.status(400).json({
        error: "Bad Request",
        message: "Missing authentication credentials in headers."
      });
    }

    const user = await prisma.user.findUnique({
      where: { username }
    });

    if (!user) {
      return res.status(401).json({
        error: "Unauthorized",
        message: "Invalid username or password."
      });
    }

    const isMatch = await bcrypt.compare(password, user.hashedPassword);
    if (!isMatch) {
      return res.status(401).json({
        error: "Unauthorized",
        message: "Invalid username or password."
      });
    }

    req.user = user;
    next();
  } catch (error) {
    return res.status(500).json({
      error: "Internal Server Error",
      message: error.message
    });
  }
};

// This route should be protected and only valid for authenticated user
app.get('/analytics', authenticateUser, (req, res) => {
  const data = getAnalyticsData();
  return res.status(200).json(data);
});

const PORT = process.env.PORT || 3000;
app.listen(PORT, () => console.log(`Analytics processing cluster active on port ${PORT}`));

module.exports = { app, authenticateUser };
```

---

## 11. Build User Authentication APIs

- **Assignment:** Authentication, Authentication Factors, Why Authentication?, Authentication flow ... - Post Class
- **Question ID:** `l8eu09ip9bvf` / `3uvbxrly3oax`
- **File:** `src/index.js`
- **Result:** Accepted (11/11 test cases passed)

### Problem Description
Build user authentication APIs in `src/index.js` using Express.js and Prisma Client with PostgreSQL.
- **Task 1: Signup – POST `/signup`**
  - Accepts `name`, `email`, and `password` in request body.
  - Returns `400 Bad Request` if any required field is missing.
  - Returns `409 Conflict` if email is already registered (`prisma.user.findUnique({ where: { email } })`).
  - Otherwise saves user in DB with plain text password.
  - Returns `201 Created` with `{"message": "User created successfully", "user": {"id": 1, "name": "...", "email": "..."}}`. Password must NOT be included.
- **Task 2: Login – POST `/login`**
  - Accepts `email` and `password` in request body.
  - Returns `400 Bad Request` if either field is missing.
  - Returns `401 Unauthorized` if email does not exist or password is incorrect.
  - Returns `200 OK` with `{"message": "Login successful", "user": {"id": 1, "name": "...", "email": "..."}}`. Password must NOT be included.

### Solution (`src/index.js`)
```javascript
const express = require('express');
const { PrismaClient } = require('@prisma/client');
const { PrismaPg } = require('@prisma/adapter-pg');
const dotenv = require('dotenv');

dotenv.config();

const app = express();

const adapter = new PrismaPg({ connectionString: process.env.DATABASE_URL });
const prisma = new PrismaClient({ adapter });

app.use(express.json());

app.get('/', (req, res) => {
    res.status(200).send("Hello World!!");
});

app.post('/signup', async (req, res) => {
  try {
    const { name, email, password } = req.body || {};

    if (!name || !email || !password || typeof name !== 'string' || typeof email !== 'string' || typeof password !== 'string' || name.trim() === '' || email.trim() === '' || password.trim() === '') {
      return res.status(400).json({ message: "All fields are required" });
    }

    const existingUser = await prisma.user.findUnique({
      where: { email }
    });

    if (existingUser) {
      return res.status(409).json({ message: "Email is already registered" });
    }

    const newUser = await prisma.user.create({
      data: {
        name,
        email,
        password
      }
    });

    return res.status(201).json({
      message: "User created successfully",
      user: {
        id: newUser.id,
        name: newUser.name,
        email: newUser.email
      }
    });
  } catch (error) {
    return res.status(500).json({ message: error.message });
  }
});

app.post('/login', async (req, res) => {
  try {
    const { email, password } = req.body || {};

    if (!email || !password || typeof email !== 'string' || typeof password !== 'string' || email.trim() === '' || password.trim() === '') {
      return res.status(400).json({ message: "Email and password are required" });
    }

    const user = await prisma.user.findUnique({
      where: { email }
    });

    if (!user || user.password !== password) {
      return res.status(401).json({ message: "Invalid email or password" });
    }

    return res.status(200).json({
      message: "Login successful",
      user: {
        id: user.id,
        name: user.name,
        email: user.email
      }
    });
  } catch (error) {
    return res.status(500).json({ message: error.message });
  }
});

const port = process.env.PORT || 3000;

app.listen(port, () => {
    console.log(`Server is running on port ${port}`);
});

module.exports = { app, prisma };
```

---

## 12. Build User Authentication APIs - Hashing

- **Assignment:** Authentication, Authentication Factors, Why Authentication?, Authentication flow ... - In Class
- **Question ID:** `9byi40irgwky` / `oogzvhs9nlvc`
- **File:** `src/index.js`
- **Result:** Accepted (12/12 test cases passed)

### Problem Description
Implement a secure user registration API that hashes user passwords before storing them in a PostgreSQL database using Prisma ORM.
- **Endpoint:** `POST /register`
- **Request Body:** `{ "email": "alice@gmail.com", "password": "password123" }`
- **Requirements:**
  1. Validate that both email and password are provided and non-empty. If either is missing or empty, return `400 Bad Request`.
  2. Check whether user with email already exists (`prisma.user.findUnique({ where: { email } })`). If registered, return `409 Conflict`.
  3. Hash password asynchronously using `bcrypt.hash(password, 10)` with 10 salt rounds.
  4. Store user in PostgreSQL using `prisma.user.create()` storing `{ email, passwordHash }`. Do NOT store plain-text password.
  5. On success, return `201 Created` with `{"message": "User registered successfully"}` without exposing password or passwordHash.

### Solution (`src/index.js`)
```javascript
const express = require('express');
const { PrismaClient } = require('@prisma/client');
const { PrismaPg } = require('@prisma/adapter-pg');
const bcrypt = require('bcrypt');
const dotenv = require('dotenv');

dotenv.config();

const app = express();

const adapter = new PrismaPg({ connectionString: process.env.DATABASE_URL });
const prisma = new PrismaClient({ adapter });

app.use(express.json());

app.get('/', (req, res) => {
    res.status(200).send("Hello World!!");
});

app.post('/register', async (req, res) => {
    try {
        const { email, password } = req.body || {};

        if (
            typeof email !== 'string' ||
            email.trim() === '' ||
            typeof password !== 'string' ||
            password.trim() === ''
        ) {
            return res.status(400).json({
                error: 'Email and password are required and must be non-empty.',
            });
        }

        const normalizedEmail = email.trim();

        const existingUser = await prisma.user.findUnique({
            where: { email: normalizedEmail },
        });

        if (existingUser) {
            return res.status(409).json({
                error: 'Email is already registered.',
            });
        }

        const passwordHash = await bcrypt.hash(password, 10);

        await prisma.user.create({
            data: {
                email: normalizedEmail,
                passwordHash,
            },
        });

        return res.status(201).json({
            message: 'User registered successfully',
        });
    } catch (error) {
        if (error && error.code === 'P2002') {
            return res.status(409).json({
                error: 'Email is already registered.',
            });
        }

        console.error('Error registering user:', error);
        return res.status(500).json({
            error: 'Internal server error',
        });
    }
});

const port = process.env.PORT || 3000;

app.listen(port, () => {
    console.log(`Server is running on port ${port}`);
});

module.exports = { app, prisma };
```

---

## 13. Seed a Task

- **Assignment:** Prisma Seeding - Post Class
- **Question ID:** `x66j28swr6xv` / `6gm45krlbfk8`
- **File:** `prisma/seed.js`
- **Result:** Accepted (2/2 test cases passed)

### Problem Description
Complete the seed file at `prisma/seed.js` so that it inserts one sample task into the database.
- Use `prisma.task.create()` to insert one task with values:
  - `title: "Complete Prisma Assignment"`
  - `priority: "High"`
  - `completed: false`
- Await the operation and ensure Prisma Client is disconnected in `.finally()`.

### Solution (`prisma/seed.js`)
```javascript
const { PrismaClient } = require("@prisma/client");

const prisma = new PrismaClient();

async function main() {
  await prisma.task.create({
    data: {
      title: "Complete Prisma Assignment",
      priority: "High",
      completed: false
    }
  });
}

main()
  .catch((error) => {
    console.error(error);
    process.exitCode = 1;
  })
  .finally(async () => {
    await prisma.$disconnect();
  });
```

---

## 14. Mount the Router and Add Dynamic Deleting

- **Assignment:** App Level Middleware, Middleware Chaining, Express Router, REST API(s), Resource ... - Post Class
- **Question ID:** `1s2m0jl9wmi2` / `2idkvz6pr380`
- **File:** `routes/devices.router.js`, `src/index.js`, `app.js`
- **Result:** Accepted (7/7 test cases passed)

### Problem Description
Extend an Express IoT devices management application:
1. In `app.js` (and `src/index.js`), import `devicesRouter` and mount under `/api/devices`.
2. In `routes/devices.router.js`, add a `DELETE /:id` route that reads dynamic `id` from `req.params.id` and responds with HTTP status 200 and a JSON body containing `message` and `deletedId`.

### Solution
#### `routes/devices.router.js`
```javascript
const express = require('express');
const devicesRouter = express.Router();

const devices = [
    { id: '1', name: 'Thermostat' },
    { id: '2', name: 'Smart Bulb' },
    { id: '3', name: 'Security Camera' }
];

devicesRouter.get('/', (req, res) => {
    res.status(200).json(devices);
});

devicesRouter.delete('/:id', (req, res) => {
    const { id } = req.params;
    res.status(200).json({
        message: 'Device deleted successfully',
        deletedId: id
    });
});

module.exports = devicesRouter;
```

#### `app.js` / `src/index.js`
```javascript
const express = require('express');
const app = express();
const devicesRouter = require('./routes/devices.router');

app.use(express.json());
app.use('/api/devices', devicesRouter);

module.exports = app;
```

---

## 15. Create the Devices Router

- **Assignment:** App Level Middleware, Middleware Chaining, Express Router, REST API(s), Resource ... - Post Class
- **Question ID:** `03y5z9viuyqp` / `ivy6clx8hvaw`
- **File:** `routes/devices.router.js`
- **Result:** Accepted (4/4 test cases passed)

### Problem Description
Inside `routes/devices.router.js`, set up an Express router that manages a mock in-memory collection of devices.
- `GET /`: Returns status 200 and a JSON array of device objects with shape `{ id, name, status }`. Pre-populated with at least one mock device.
- `POST /`: Reads `name` and `status` from `req.body`, creates a new device object with unique `id`, pushes it to the collection, and returns status 201 with the created device object.
- Exports router using `module.exports = devicesRouter`.

### Solution (`routes/devices.router.js`)
```javascript
const express = require('express');

const devicesRouter = express.Router();

devicesRouter.use(express.json());

const devices = [
    { id: 1, name: 'Smart Thermostat', status: 'active' }
];

devicesRouter.get('/', (req, res) => {
    res.status(200).json(devices);
});

devicesRouter.post('/', (req, res) => {
    const { name, status } = req.body || {};
    const newDevice = {
        id: devices.length + 1,
        name,
        status
    };
    devices.push(newDevice);
    res.status(201).json(newDevice);
});

module.exports = devicesRouter;
```

---

### Question: Write an Express.js code snippet
- **ID:** `9kezpo5knkkl`
- **Playground ID:** `jp5wotn2twqi`
- **Description:** Serve static files from the 'dist' directory located at the same level as the script file on the route '/assets'.
- **Test Cases:** 2/2 Passed (100%)

#### Solution
```javascript
// src/index.js (and index.js)
const express = require("express");
const path = require("path");

const app = express();

app.use('/assets', express.static(path.join(__dirname, 'dist')));

const PORT = process.env.PORT || 3000;
app.listen(PORT, () => {
    console.log(`Server is running on port ${PORT}`);
});

module.exports = app;
```

---

## 17. Create a separate router module

- **Assignment:** App Level Middleware, Middleware Chaining, Express Router, REST API(s), Resource ... - In Class
- **Question ID:** `tjljjvkh07i5`
- **Playground ID:** `lvpsgumqa3g8`
- **Files Modified:** `src/products.router.js`, `src/index.js`
- **Result:** Accepted (8/8 test cases passed - 100%)

### Problem Description
Move product-related routes from `index.js` into `products.router.js` and mount the router at `/products`.
- Inside `products.router.js`, create an Express router and placeholder handler functions for `GET /` and `POST /`.
- `GET /products` returns `[]`.
- `POST /products` returns `'Product added'`.
- Mount router at `/products` in `index.js`.
- Remove original routes from `index.js`.

### Solution

#### `src/products.router.js`
```javascript
const express = require("express");

// Create the router
const productsRouter = express.Router();

const getProducts = (req, res) => {
  res.json([]);
};

const addProduct = (req, res) => {
  res.send("Product added");
};

productsRouter.get("/", getProducts);
productsRouter.post("/", addProduct);

module.exports = productsRouter;
```

#### `src/index.js`
```javascript
const express = require("express");
const productsRouter = require("./products.router");

const app = express();

app.use("/products", productsRouter);

const PORT = process.env.PORT || 3000;

app.listen(PORT, () => {
  console.log(`Server is running on port ${PORT}`);
});

module.exports = app;
```

---

## 18. Fix the Frozen Middleware

- **Assignment:** Working with Query Parameters, Express.js Error Handling, Middlewares in Express ... - In Class
- **Question ID:** `evjra9rgec24`
- **Playground ID:** `e6bhvizxu5pz`
- **Files Modified:** `src/middleware.js`, `src/index.js`
- **Result:** Accepted (5/5 test cases passed - 100%)

### Problem Description
Fix the logging middleware in `src/middleware.js` so it logs `"A request hit the server!"` and calls `next()` to avoid freezing the request. Register the middleware in `src/index.js` before the `GET /` route.

### Solution

#### `src/middleware.js`
```javascript
function loggingMiddleware(req, res, next) {
  console.log("A request hit the server!");
  next();
}

module.exports = loggingMiddleware;
```

#### `src/index.js`
```javascript
const express = require('express');
const loggingMiddleware = require('./middleware');

const app = express();

app.use(loggingMiddleware);

app.get('/', (req, res) => {
  res.send('Hello World');
});

module.exports = app;
```

---

## 19. The Body Existence Guard

- **Assignment:** Working with Query Parameters, Express.js Error Handling, Middlewares in Express ... - In Class
- **Question ID:** `6zkz61vzdjbh`
- **Playground ID:** `aebma1vydxq3`
- **Files Modified:** `src/index.js`
- **Result:** Accepted (6/6 test cases passed - 100%)

### Problem Description
Fix the ordering in `src/index.js` so that `app.use(express.json())` executes before the `POST /submit` route handler, ensuring `req.body` is parsed properly.

### Solution

#### `src/index.js`
```javascript
const express = require('express');
const app = express();

app.use(express.json());

app.post('/submit', (req, res) => {
  res.json(req.body);
});

const PORT = 3000;
const server = app.listen(PORT);
module.exports = server;
```

---

## 20. Simple Blog Post Validator API

- **Assignment:** Idempotency, Express JS, Express.js Request, Express.js Response, Static Routes, ... - Post Class
- **Question ID:** `tozabh5g03jh`
- **Playground ID:** `ft5rofv1cwv3`
- **Files Modified:** `src/index.js`
- **Result:** Accepted (5/5 test cases passed - 100%)

### Problem Description
Implement a `GET /validatepost` endpoint that reads `title` and `content` from `req.query`.
- If either `title` or `content` is missing or empty string, return status 400 with `{ "error": "Both title and content are required and cannot be empty." }`.
- If valid, return status 200 with `{ "message": "Validation successful", "post": { "title": title, "content": content } }`.

### Solution

#### `src/index.js`
```javascript
const express = require('express');
const app = express();
const port = 3000;

app.get('/validatepost', (req, res) => {
  const { title, content } = req.query || {};
  if (!title || !content || String(title).trim() === '' || String(content).trim() === '') {
    return res.status(400).json({ error: "Both title and content are required and cannot be empty." });
  }
  return res.status(200).json({
    message: "Validation successful",
    post: {
      title,
      content
    }
  });
});

app.listen(port, () => {
  console.log(`App listening at http://localhost:${port}`);
});

module.exports = app;
module.exports.app = app;
```

---

## 21. Express Asynchronous Concurrent Operations

- **Assignment:** Idempotency, Express JS, Express.js Request, Express.js Response, Static Routes, ... - Post Class
- **Question ID:** `p4nzkszjw70h`
- **Playground ID:** `jqz46u3af4qa`
- **Files Modified:** `src/index.js`
- **Result:** Accepted (2/2 test cases passed - 100%)

### Problem Description
Implement an asynchronous GET route at `/api/dashboard/:userId`.
- Call `getProfile(userId)` and `getCreditScore(userId)` concurrently without `Promise.all()`.
- Await each promise individually and merge the results with `userId` in a single JSON response.
- Wrap in `try/catch`. On failure, respond with status 500 and `{ "error": "One or more external services failed." }`.

### Solution

#### `src/index.js`
```javascript
const express = require("express");
const app = express();
const PORT = 3000;

// Mock asynchronous functions 
const getProfile = (id) => new Promise((res, rej) => {
    if (id && id.includes("fail")) return setTimeout(() => rej(new Error("Profile service down")), 50);
    setTimeout(() => res({ name: "Alex" }), 50);
});

const getCreditScore = (id) => new Promise((res, rej) => {
    if (id && id.includes("fail")) return setTimeout(() => rej(new Error("Credit service down")), 50);
    setTimeout(() => res({ score: 740 }), 50);
});

// Create an async GET route for /api/dashboard/:userId
app.get('/api/dashboard/:userId', async (req, res) => {
  const { userId } = req.params;
  try {
    const profilePromise = getProfile(userId);
    const creditScorePromise = getCreditScore(userId);

    const profile = await profilePromise;
    const creditScore = await creditScorePromise;

    res.json({
      userId,
      ...profile,
      ...creditScore
    });
  } catch (err) {
    res.status(500).json({ error: "One or more external services failed." });
  }
});

app.listen(PORT, () => {
    console.log(`Server running on port ${PORT}`);
});

module.exports = { app, getProfile, getCreditScore };
```

---

## 22. Express Multi-Format Response

- **Assignment:** Idempotency, Express JS, Express.js Request, Express.js Response, Static Routes, ... - Post Class
- **Question ID:** `5nluy127lj0m`
- **Playground ID:** `2xk8gylmwwnq`
- **Files Modified:** `src/index.js`
- **Result:** Accepted (4/4 test cases passed - 100%)

### Problem Description
Implement four GET endpoints with corresponding content types and payload models:
- `GET /text`: `text/plain`, responds with `"This is plain text"`
- `GET /json`: `application/json`, responds with `{ "status": "success", "data": "JSON format" }`
- `GET /html`: `text/html`, responds with `"<h1>Welcome to HTML format</h1>"`
- `GET /csv`: `text/csv`, responds with `"id,name\n1,Rahul\n2,Priya"`

### Solution

#### `src/index.js`
```javascript
const express = require("express");
const app = express();
const PORT = 3000;

// GET /text
app.get('/text', (req, res) => {
    res.type('text/plain').status(200).send("This is plain text");
});

// GET /json
app.get('/json', (req, res) => {
    res.status(200).json({ status: "success", data: "JSON format" });
});

// GET /html
app.get('/html', (req, res) => {
    res.type('text/html').status(200).send("<h1>Welcome to HTML format</h1>");
});

// GET /csv
app.get('/csv', (req, res) => {
    res.type('text/csv').status(200).send("id,name\n1,Rahul\n2,Priya");
});

app.listen(PORT, () => {
    console.log(`Server running on port ${PORT}`);
});

module.exports = { app };
module.exports.app = app;
```

---

## 23. Create an express server

- **Assignment:** Idempotency, Express JS, Express.js Request, Express.js Response, Static Routes, ... - In Class
- **Question ID:** `kpra05lpl2ar`
- **Playground ID:** `gkwyf7axntml`
- **Files Modified:** `src/index.js`
- **Result:** Accepted (2/2 test cases passed - 100%)

### Problem Description
Create a Node.js Express server listening on port 3000 that responds to `GET /` with `"We are learning Express"`.

### Solution

#### `src/index.js`
```javascript
const express = require('express');
const app = express();
const port = 3000;

app.get('/', (req, res) => {
  res.send('We are learning Express');
});

const server = app.listen(port, () => {
  console.log(`Server running on port ${port}`);
});

module.exports = { app, server };
module.exports.app = app;
app.app = app;
```

---

## 24. Movie Details API Endpoint

- **Assignment:** Idempotency, Express JS, Express.js Request, Express.js Response, Static Routes, ... - In Class
- **Question ID:** `nsumss06qqou`
- **Playground ID:** `evm9v972l5k6`
- **Files Modified:** `src/index.js`
- **Result:** Accepted (2/2 test cases passed - 100%)

### Problem Description
Complete the `GET /movies/:id` endpoint in `src/index.js` to find a movie from `db.json`.
- If found: return status 200 with the movie object.
- If not found: return status 404 with `{ "message": "Movie not found" }`.

### Solution

#### `src/index.js`
```javascript
const express = require('express');
const fs = require('fs');
const path = require('path');
const app = express();
const port = 3000;

const moviesPath = path.join(__dirname, 'db.json');

app.get("/movies/:id", (req, res) => {
  const movies = JSON.parse(fs.readFileSync(moviesPath, 'utf8'));
  const id = req.params.id;
  const movie = movies.find(m => String(m.id) === String(id));
  if (movie) {
    return res.status(200).json(movie);
  }
  return res.status(404).json({ message: "Movie not found" });
});

app.listen(port, () => {
  console.log(`App listening at http://localhost:${port}`);
});

module.exports = { app };
module.exports.app = app;
app.app = app;
```

---

## 25. HTTP methods

- **Assignment:** Data Transformation, Serialization, Node.js HTTP Routing, HTTP Methods, URL Comp ... - Post Class
- **Question ID:** `l7kmyxrpkfc8`
- **Playground ID:** `w9nq60l9rmgj` (Subjective)
- **Result:** Accepted (Correctness: 5/5, Completeness: 5/5 - 100%)

### Problem Description
Define idempotency in the context of HTTP methods. Then, classify the following methods as Idempotent or Non-idempotent: GET, POST, PUT, and DELETE.

### Solution / Submitted Answer
```text
1. Definition of Idempotency:
In HTTP, an HTTP method is considered idempotent if making multiple identical requests has the same effect on the server state as making a single request. Regardless of how many times an idempotent request is executed, the side effect on the server/resource state remains identical to that of the first request.

2. Classification:
- GET: Idempotent. It retrieves resource representations without modifying server state (it is also a safe method).
- POST: Non-idempotent. Submitting multiple identical POST requests will create multiple distinct records or repeat operations, altering server state on each request.
- PUT: Idempotent. It updates or completely replaces the targeted resource with the given representation. Executing the same PUT request multiple times leaves the resource in the exact same state as the first execution.
- DELETE: Idempotent. It deletes the specified resource. Subsequent identical DELETE requests will find the resource already deleted, leaving the server state unchanged.
```

---

## 26. Content-Type headers

- **Assignment:** Data Transformation, Serialization, Node.js HTTP Routing, HTTP Methods, URL Comp ... - Post Class
- **Question ID:** `9j18zzjp2fh9`
- **Playground ID:** `r53ooa8cmyf7` (Subjective)
- **Result:** Accepted (Correctness: 5/5, Completeness: 5/5 - 100%)

### Problem Description
Identify the communication issue between the client and the server when requesting `/api/weather` with `Accept: text/html` resulting in `406 Not Acceptable`. Explain how Content Negotiation works using the `Accept` and `Content-Type` headers. Describe how the client should modify its request to receive JSON.

### Solution / Submitted Answer
```text
1. Communication Issue:
The communication issue is a media type mismatch caused by HTTP content negotiation. The client sent the request header "Accept: text/html", indicating that it only accepts the response formatted as HTML. However, the server's /api/weather endpoint only produces data formatted as "application/json". Since the server cannot provide the representation requested by the client, it returns HTTP status 406 Not Acceptable.

2. How Content Negotiation Works Using Accept and Content-Type Headers:
- Content Negotiation is the mechanism by which the client and server negotiate the best representation format for a resource.
- Accept Header (Request): Sent by the client to tell the server which MIME types it can process and prefers (e.g., application/json, text/html).
- Content-Type Header (Response & Request): Specifies the actual MIME type of the payload being sent in the body. In the HTTP response, the server sets "Content-Type: application/json" to inform the client how to parse and interpret the returned bytes.

3. Modification to Client Request:
The client must change its "Accept" header to request or accept JSON:
Set:
"Accept: application/json" (or "Accept: application/json, */*")

Example using fetch:
fetch('/api/weather', {
  method: 'GET',
  headers: {
    'Accept': 'application/json'
  }
});

With this header present, the server can fulfill the request, responding with status 200 OK and "Content-Type: application/json".
```

---

## 27. POST request

- **Assignment:** Data Transformation, Serialization, Node.js HTTP Routing, HTTP Methods, URL Comp ... - Post Class
- **Question ID:** `1zj8q08xo4en`
- **Playground ID:** `5kaen4jt5nnn` (Subjective)
- **Result:** Accepted (Correctness: 5/5, Completeness: 5/5 - 100%)

### Problem Description
List the four essential components of an HTTP request message. Then, identify which component contains the data (such as user registration details) sent in a POST request.

### Solution / Submitted Answer
```text
1. The Four Essential Components of an HTTP Request Message:
- Request Line (Start Line): Contains the HTTP request method (e.g., GET, POST, PUT), the request target or URI path (e.g., /register, /api/users), and the HTTP protocol version (e.g., HTTP/1.1).
- HTTP Request Headers: Key-value pairs containing metadata about the request, client environment, and payload characteristics (e.g., Host, Content-Type, Content-Length, Authorization, Accept).
- Empty Line: A required blank line (CRLF / \r\n) that acts as a delimiter separating the HTTP headers from the request body.
- Request Body (Message Body / Payload): The actual data payload transmitted with the request, commonly formatted as JSON, URL-encoded form data, or multipart data.

2. Component Containing the Registration Data:
The Request Body (Message Body) is the component that carries the data (such as user registration details, username, email, password) sent from the frontend to the backend in a POST request.
```

---

## 28. Http module

- **Assignment:** Data Transformation, Serialization, Node.js HTTP Routing, HTTP Methods, URL Comp ... - Post Class
- **Question ID:** `j56niibncey2`
- **Playground ID:** `1812tdv1ay8s` (Subjective)
- **Result:** Accepted (Correctness: 5/5, Completeness: 5/5 - 100%)

### Problem Description
Explain the exact role of `req.url` and `req.method` in handling incoming HTTP requests. How does a Node.js server use these two properties together to perform basic routing?

### Solution / Submitted Answer
```text
1. Role of req.url:
- "req.url" is a string property of the IncomingMessage object that contains the request URI path and query string sent by the client (e.g., "/items", "/api/users?limit=10").
- It identifies the destination endpoint and resource path the client wants to interact with.

2. Role of req.method:
- "req.method" is a string property containing the HTTP request method in uppercase (e.g., "GET", "POST", "PUT", "DELETE").
- It defines the action the client wishes to execute on the specified resource (e.g., retrieval, creation, modification, or removal).

3. Performing Basic Routing Together:
- In REST and HTTP architecture, the same URL path can serve different operations depending on the HTTP method (for example, GET /products retrieves product listings, whereas POST /products creates a new product).
- A native Node.js HTTP server combines both properties using conditional branching (if/else if or switch) to match the route pair (req.method + req.url) and execute the appropriate handler.

Example:
const http = require('http');

const server = http.createServer((req, res) => {
  const { method, url } = req;

  if (method === 'GET' && url === '/products') {
    res.writeHead(200, { 'Content-Type': 'application/json' });
    res.end(JSON.stringify([{ id: 1, name: 'Laptop' }]));
  } else if (method === 'POST' && url === '/products') {
    res.writeHead(201, { 'Content-Type': 'application/json' });
    res.end(JSON.stringify({ message: 'Product created' }));
  } else {
    res.writeHead(404, { 'Content-Type': 'application/json' });
    res.end(JSON.stringify({ error: 'Not Found' }));
  }
});

By combining req.method and req.url, the server deterministically dispatches each request to its corresponding handler logic.
```

---

## 29. Stateless protocol

- **Assignment:** Data Transformation, Serialization, Node.js HTTP Routing, HTTP Methods, URL Comp ... - Post Class
- **Question ID:** `6xyk4f5gfdeu`
- **Playground ID:** `cyrsr531np2k` (Subjective)
- **Result:** Accepted (Correctness: 5/5, Completeness: 5/5 - 100%)

### Problem Description
Explain what "stateless" means in the context of HTTP. If HTTP cannot inherently remember the user from the previous "Add to Cart" request, explain why the website is still able to recognize the user and preserve their cart during checkout.

### Solution / Submitted Answer
```text
1. Meaning of "Stateless" in HTTP:
In the context of HTTP, a "stateless" protocol means that the server does not retain any state, session context, or historical memory of previous requests from a client. Each HTTP request-response cycle is completely independent and isolated; the server processes every incoming request strictly based on the information provided within that specific message, without any inherent link to prior or future interactions.

2. How the Website Recognizes the User and Preserves Cart State:
To overcome HTTP's stateless nature, web applications simulate statefulness at the application layer using session management techniques:

a. Cookies and Session IDs:
- When a user logs in, the server creates a unique session in its database/cache (such as Redis) and assigns a unique Session ID.
- The server sends this ID to the browser in the "Set-Cookie" HTTP response header.
- The browser stores the cookie and automatically attaches it via the "Cookie" header on every subsequent request (e.g., when adding an item to the cart or proceeding to checkout).
- On each request, the server reads the Session ID from the headers, looks up the session in its storage, identifies the user, and retrieves/updates their active shopping cart.

b. Token-Based Authentication (JWT):
- Alternatively, the server can issue a signed JSON Web Token (JWT) containing encoded user identity. The client stores this token (in cookies or localStorage) and sends it in the "Authorization: Bearer <token>" header with each request.

Conclusion:
Even though HTTP itself never remembers previous requests, state is successfully maintained because the client transmits a persistent identifier (cookie or token) with each request, allowing the server to look up and preserve the user's cart state seamlessly.
```

---

## 30. POST/PUT request

- **Assignment:** Data Transformation, Serialization, Node.js HTTP Routing, HTTP Methods, URL Comp ... - Post Class
- **Question ID:** `jcljmo2wwb75`
- **Playground ID:** `z6wsov2cx5rq` (Subjective)
- **Result:** Accepted (Correctness: 5/5, Completeness: 5/5 - 100%)

### Problem Description
Why is a POST request considered non-idempotent, while a PUT request is considered idempotent? Explain using a real-world example of creating or updating a database record.

### Solution / Submitted Answer
```text
1. Definition of Idempotency:
An HTTP method is considered idempotent if executing the identical request multiple times produces the exact same side effects and server state as executing it a single time.

2. Why POST is Non-Idempotent:
- Concept: POST is designed to submit an entity to a specified collection to be processed, typically resulting in the creation of a new subordinate resource with an auto-generated identifier or triggering a side effect.
- Real-World Example (Placing an Order):
  Consider sending a request:
  POST /api/orders with body {"itemId": "item-99", "amount": 500}
  - 1st request: The server creates Order #101 in the database.
  - 2nd request (e.g. repeated click or network retry): The server creates another distinct order, Order #102, and debits the user twice.
  - 3rd request: Creates Order #103.
  Because every invocation alters the database state by creating an additional record, POST is non-idempotent.

3. Why PUT is Idempotent:
- Concept: PUT is designed to replace or create a resource at a specific, designated target URI.
- Real-World Example (Updating a User Profile):
  Consider sending a request to a specific resource URI:
  PUT /api/users/42 with body {"name": "Rahul", "email": "rahul@example.com"}
  - 1st request: The server updates User 42's name to "Rahul" and email to "rahul@example.com".
  - 2nd request: The server overwrites User 42 with the exact same values. User 42 remains {"name": "Rahul", "email": "rahul@example.com"}.
  - 100th request: The record in the database remains identical to the state after the first request.
  Because repeating the request 100 times results in the exact same state as running it once, PUT is idempotent.
```

---

## 31. Dynamic Item Details Route

- **Assignment:** Data Transformation, Serialization, Node.js HTTP Routing, HTTP Methods, URL Comp ... - In Class
- **Question ID:** `hipne4j634fk`
- **Playground ID:** `l1us3nae9okb`
- **Files Modified:** `src/index.js`
- **Result:** Accepted (8/8 test cases passed - 100%)

### Problem Description
Create a Node.js HTTP server that handles dynamic routes using `req.url`.
- `GET /items/:id` responds with `Viewing details for item <id>`, status 200, and `Content-Type: text/plain`.
- `/items/`, `/`, or any other unknown route returns status 404 with `Not Found`.

### Solution

#### `src/index.js`
```javascript
const http = require('http');
const dotenv = require('dotenv');

dotenv.config();

const app = http.createServer((req, res) => {
    const url = req.url || '';
    const match = url.match(/^\/items\/([^/]+)$/);
    if (req.method === 'GET' && match && match[1].trim() !== '') {
        const id = match[1];
        res.writeHead(200, { 'Content-Type': 'text/plain' });
        res.end(`Viewing details for item ${id}`);
    } else {
        res.writeHead(404, { 'Content-Type': 'text/plain' });
        res.end('Not Found');
    }
});

const PORT = process.env.PORT || 3000;

app.listen(PORT, () => {
    console.log(`Server running on port ${PORT}`);
});

module.exports = app;
```

---

## 32. The Smart Vending Machine

- **Assignment:** MVC Architecture, MVC Components, MVC in Express, Refactoring, MVC Folder Struct ... - Post Class
- **Question ID:** `4gxewsdxzzzp`
- **Playground ID:** `vxrm9p1uj39p`
- **Files Modified:** `src/models/vending.model.js`, `src/controllers/vending.controller.js`
- **Result:** Accepted (18/18 test cases passed - 100%)

### Problem Description
Refactor the vending machine backend using MVC architecture:
- Model (`src/models/vending.model.js`): Exposes `getSnack(slotId)`, `hasEnoughFunds(slotId, balance)`, and `dispense(slotId)`. Keeps `snackInventory` private.
- Controller (`src/controllers/vending.controller.js`): Exposes `vendItem(req, res)` handling `POST /hardware/buttons/:slotId`. Validates in order: slot exists (404), in stock (400), enough funds (400), dispense (200).

### Solution

#### `src/models/vending.model.js`
```javascript
let snackInventory = {
    A1: { name: "Flamin' Hot Chips", price: 1.50, quantity: 3 },
    B2: { name: "Protein Bar", price: 2.00, quantity: 0 }
};

function getSnack(slotId) {
    return snackInventory[slotId];
}

function hasEnoughFunds(slotId, balance) {
    const snack = snackInventory[slotId];
    if (!snack) return false;
    return balance >= snack.price;
}

function dispense(slotId) {
    const snack = snackInventory[slotId];
    snack.quantity -= 1;
    return snack;
}

module.exports = { getSnack, hasEnoughFunds, dispense };
```

#### `src/controllers/vending.controller.js`
```javascript
const vendingModel = require("../models/vending.model");

function vendItem(req, res) {
    const { slotId } = req.params;
    const { balance } = req.body || {};

    // 1. Check if the slot exists
    const snack = vendingModel.getSnack(slotId);
    if (!snack) {
        return res.status(404).json({
            error: "INVALID_SLOT",
            message: `No snack found in slot ${slotId}`
        });
    }

    // 2. Check if the item is in stock
    if (snack.quantity <= 0) {
        return res.status(400).json({
            error: "OUT_OF_STOCK",
            message: `Sorry, no more ${snack.name}`
        });
    }

    // 3. Check if the customer has enough balance
    if (!vendingModel.hasEnoughFunds(slotId, balance)) {
        const missing = Number((snack.price - balance).toFixed(2));
        return res.status(400).json({
            error: "INSUFFICIENT_FUNDS",
            missing
        });
    }

    // 4. Dispense the item
    const updatedSnack = vendingModel.dispense(slotId);
    const change = Number((balance - snack.price).toFixed(2));

    return res.status(200).json({
        message: `Vending ${updatedSnack.name}`,
        snack: updatedSnack.name,
        change
    });
}

module.exports = { vendItem };
```

---

## 33. Smart IoT Home Hub, Encapsulated Device State Management (MVC)

- **Assignment:** MVC Architecture, MVC Components, MVC in Express, Refactoring, MVC Folder Struct ... - Post Class
- **Question ID:** `kv2p2i5yarj4`
- **Playground ID:** `ti8jaolratxl`
- **Files Modified:** `src/models/devices.model.js`, `src/controllers/devices.controller.js`
- **Result:** Accepted (6/6 test cases passed - 100%)

### Problem Description
Build a clean MVC separation for a Smart IoT Home Hub backend:
- Model (`src/models/devices.model.js`): Maintains private devices array. Exposes `allDevices()`, `findDevice(id)`, and `togglePower(id)`. `togglePower` flips the status boolean, logs `"Sending wireless signal to physical device..."` to console, and returns the updated device (or null if not found).
- Controller (`src/controllers/devices.controller.js`):
  - `getDeviceList(req, res)`: responds 200 with `{ success: true, count, devices }`.
  - `triggerDeviceSwitch(req, res)`: calls `togglePower(Number(id))` and responds 200 with `{ success: true, message: "Device switched successfully", device }` or 404 with `{ success: false, message: "Device not found" }`.

### Solution

#### `src/models/devices.model.js`
```javascript
let devices = [
  { id: 1, name: 'Living Room Light', type: 'light', status: true },
  { id: 2, name: 'Bedroom Blind', type: 'blind', status: false },
  { id: 3, name: 'Hallway Thermostat', type: 'thermostat', status: true },
  { id: 4, name: 'Kitchen Light', type: 'light', status: false },
];

function allDevices() {
  return devices;
}

function findDevice(id) {
  return devices.find(d => d.id === Number(id));
}

function togglePower(id) {
  const device = findDevice(id);
  if (!device) return null;
  device.status = !device.status;
  console.log("Sending wireless signal to physical device...");
  return device;
}

module.exports = { allDevices, findDevice, togglePower };
```

#### `src/controllers/devices.controller.js`
```javascript
const deviceModel = require('../models/devices.model');

function getDeviceList(req, res) {
  const list = deviceModel.allDevices();
  res.status(200).json({
    success: true,
    count: list.length,
    devices: list
  });
}

function triggerDeviceSwitch(req, res) {
  const { id } = req.params;
  const updatedDevice = deviceModel.togglePower(Number(id));

  if (!updatedDevice) {
    return res.status(404).json({
      success: false,
      message: "Device not found"
    });
  }

  return res.status(200).json({
    success: true,
    message: "Device switched successfully",
    device: updatedDevice
  });
}

module.exports = { getDeviceList, triggerDeviceSwitch };
```

---

## 34. MVC Refactor, Ride-Share Surge Pricing Engine

- **Assignment:** MVC Architecture, MVC Components, MVC in Express, Refactoring, MVC Folder Struct ... - Post Class
- **Question ID:** `yhxptx6u8e2b`
- **Playground ID:** `p4puizb64v5t`
- **Files Modified:** `src/models/driver.model.js`, `src/services/ride.service.js`, `src/controllers/ride.controller.js`
- **Result:** Accepted (11/11 test cases passed - 100%)

### Problem Description
Refactor ride requesting into Model-Service-Controller architecture:
- Model (`src/models/driver.model.js`): Exposes `findAvailableDriver()` and `updateDriverAvailability(id, status)`.
- Service (`src/services/ride.service.js`): Exposes `requestRide({ passengerId, pickupLat, pickupLng, isRushHour = false })`. Calculates fare ($15 base, 1.5x during rush hour), marks matched driver unavailable, returns `{ success: true, ride: { rideId, driverName, finalFare, status: "CONFIRMED" } }` or `{ success: false, reason: "NO_DRIVER" }`.
- Controller (`src/controllers/ride.controller.js`): Validates required fields (`passengerId`, `pickupLat`, `pickupLng`), calls service, responds with 400 (missing fields), 404 (no driver), or 200 (confirmed ride).

### Solution

#### `src/models/driver.model.js`
```javascript
const drivers = [
    { id: 101, name: "Driver Alpha", available: true, lat: 40.7128, lng: -74.0060 },
    { id: 102, name: "Driver Beta", available: false, lat: 40.7306, lng: -73.9352 }
];

function findAvailableDriver() {
    return drivers.find(d => d.available === true);
}

function updateDriverAvailability(id, status) {
    const driver = drivers.find(d => d.id === id);
    if (!driver) return undefined;
    driver.available = status;
    return driver;
}

module.exports = { drivers, findAvailableDriver, updateDriverAvailability };
```

#### `src/services/ride.service.js`
```javascript
const { findAvailableDriver, updateDriverAvailability } = require("../models/driver.model");

let rideCounter = 1;

function requestRide({ passengerId, pickupLat, pickupLng, isRushHour = false }) {
    const driver = findAvailableDriver();
    if (!driver) {
        return { success: false, reason: "NO_DRIVER" };
    }

    let fare = 15.00;
    if (isRushHour === true) {
        fare = fare * 1.5;
    }
    const finalFare = Number(fare.toFixed(2));

    updateDriverAvailability(driver.id, false);

    return {
        success: true,
        ride: {
            rideId: Date.now() + (rideCounter++),
            driverName: driver.name,
            finalFare,
            status: "CONFIRMED"
        }
    };
}

module.exports = { requestRide };
```

#### `src/controllers/ride.controller.js`
```javascript
const rideService = require("../services/ride.service");

function requestRide(req, res) {
    const { passengerId, pickupLat, pickupLng, isRushHour } = req.body || {};

    if (passengerId == null || pickupLat == null || pickupLng == null) {
        return res.status(400).json({ error: "Missing required fields" });
    }

    const result = rideService.requestRide({ passengerId, pickupLat, pickupLng, isRushHour });

    if (!result || !result.success) {
        return res.status(404).json({ error: "No drivers available" });
    }

    return res.status(200).json(result.ride);
}

module.exports = { requestRide };
```

---

## 35. Product: update by id

- **Course:** Newton School of Technology'25 (RU) - Advanced Programming - E
- **Topic Group:** Database, Need for Databases, Database Driver, ORM(Object Relational Mapping), C ... - Post Class (`be4lr1pkw5z7`)
- **Question Hash:** `8tej0xi87aue` / Mapping: `yp7yhqyvl72u`
- **Result:** 100% Passed (4/4 Test Cases) | Earned Points: 20/20

### Problem Description
Implement a REST API endpoint that allows clients to update an existing product in the database by its ID (`PUT /products/:id`). Handle all edge cases:
- Validate numeric ID (400 `Product ID must be a numeric value`).
- Check existence (404 `Product not found`).
- Check duplicate name against other records (400 `Product name must be unique`).
- Return 200 with success message and updated product data.
- Return 500 for internal errors.

### Solution Code (`src/index.js`)
```javascript
const express = require("express");
const EventEmitter = require("events");

const { pool } = require("../db/config.js");
const { createProducts, createCart } = require("./migration");

require("dotenv").config();
const serverStatus = new EventEmitter();
const port = process.env.PORT;
const app = express();
app.use(express.json());

app.post("/products", async (req, res) => {
  const { name, quantity, price } = req.body;
  if (!name || !quantity || !price) {
    return res.status(400).json({ error: "invalid input" });
  }
  try {
    const [result] = await pool.query(
      "INSERT INTO products (name, quantity, price) VALUES (?, ?, ?)",
      [name, quantity, price]
    );
    return res.status(201).json({ id: result.insertId, name, quantity, price });
  } catch (err) {
    if (err.code === "ER_DUP_ENTRY") {
      return res.status(400).json({ error: "Product name must be unique" });
    }
    console.error(err);
    return res.status(500).json({ error: "Failed to create product" });
  }
});

app.put("/products/:id", async (req, res) => {
  const { id } = req.params;
  if (isNaN(id) || isNaN(Number(id))) {
    return res.status(400).json({ error: "Product ID must be a numeric value" });
  }

  const productId = Number(id);
  const { name, quantity, price } = req.body;

  try {
    const [existing] = await pool.query("SELECT * FROM products WHERE id = ?", [productId]);
    if (existing.length === 0) {
      return res.status(404).json({ error: "Product not found" });
    }

    if (name) {
      const [duplicate] = await pool.query("SELECT * FROM products WHERE name = ? AND id != ?", [name, productId]);
      if (duplicate.length > 0) {
        return res.status(400).json({ error: "Product name must be unique" });
      }
    }

    await pool.query(
      "UPDATE products SET name = ?, quantity = ?, price = ? WHERE id = ?",
      [name, quantity, price, productId]
    );

    return res.status(200).json({
      message: "Product is updated successfully",
      updatedData: {
        id: productId,
        name,
        quantity,
        price
      }
    });
  } catch (err) {
    if (err.code === "ER_DUP_ENTRY") {
      return res.status(400).json({ error: "Product name must be unique" });
    }
    console.error(err);
    return res.status(500).json({ error: "Internal Server Error" });
  }
});

pool
  .getConnection()
  .then(() => {
    console.log("db connected");
  })
  .then(createProducts)
  .then(() => {
    console.log("products table created");
  })
  .then(createCart)
  .then(() => {
    console.log("cart table created");
  })
  .then(() => {
    app.listen(port, () => {
      console.log(`Server running at http://localhost:${port}`);
      serverStatus.emit("accepting api calls");
    });
  }).catch((err) => console.log(err));

module.exports = { app, serverStatus };
```

---

## 36. Get Product by ID.

- **Course:** Newton School of Technology'25 (RU) - Advanced Programming - E
- **Topic Group:** Database, Need for Databases, Database Driver, ORM(Object Relational Mapping), C ... - Post Class (`be4lr1pkw5z7`)
- **Question Hash:** `rhdvnkhd9gr4` / Mapping: `f4jeebp62oep`
- **Result:** 100% Passed (3/3 Test Cases) | Earned Points: 40/40

### Problem Description
Implement a `GET /products/:id` endpoint in an Express.js application interacting with MySQL via `pool.query()`:
- Retrieve a product from `products` table having the specified `id`.
- Respond with status code 200 and the JSON product data.
- If not found, return 404 with `{"error": "Product not found"}`.
- If a database error occurs, return 500 status code with an appropriate error payload.

### Solution Code (`src/index.js`)
```javascript
const express = require("express");
const EventEmitter = require("events");

const { pool } = require("../db/config.js");
const { createProducts, createCart } = require("./migration");

require("dotenv").config();
const serverStatus = new EventEmitter();
const port = process.env.PORT;
const app = express();
app.use(express.json());

app.post("/products", async (req, res) => {
  const { name, quantity, price } = req.body;
  if (!name || !quantity || !price) {
    return res.status(400).json({ error: "invalid input" });
  }
  try {
    const [result] = await pool.query(
      "INSERT INTO products (name, quantity, price) VALUES (?, ?, ?)",
      [name, quantity, price]
    );
    return res.status(201).json({ id: result.insertId, name, quantity, price });
  } catch (err) {
    if (err.code === "ER_DUP_ENTRY") {
      return res.status(400).json({ error: "Product name must be unique" });
    }
    console.error(err);
    return res.status(500).json({ error: "Failed to create product" });
  }
});

// Read single product by id
app.get("/products/:id", async (req, res) => {
  const { id } = req.params;
  try {
    const [rows] = await pool.query("SELECT * FROM products WHERE id = ?", [id]);
    if (!rows || rows.length === 0) {
      return res.status(404).json({ error: "Product not found" });
    }
    return res.status(200).json(rows[0]);
  } catch (err) {
    console.error(err);
    return res.status(500).json({ error: "Database error occurred" });
  }
});

pool
  .getConnection()
  .then(() => {
    console.log("db connected");
  })
  .then(createProducts)
  .then(() => {
    console.log("products table created");
  })
  .then(createCart)
  .then(() => {
    console.log("cart table created");
  })
  .then(() => {
    app.listen(port, () => {
      console.log(`Server running at http://localhost:${port}`);
      serverStatus.emit("accepting api calls");
    });
  }).catch((err) => console.log(err));

module.exports = { app, serverStatus };
```

---

## 37. Create Products data

- **Course:** Newton School of Technology'25 (RU) - Advanced Programming - E
- **Topic Group:** Database, Need for Databases, Database Driver, ORM(Object Relational Mapping), C ... - Post Class (`be4lr1pkw5z7`)
- **Question Hash:** `iq5ypg37i8a4` / Mapping: `yj1i2bu3ezch`
- **Result:** 100% Passed (3/3 Test Cases) | Earned Points: 20/20

### Problem Description
Implement a `POST /products` API endpoint in Express.js that inserts new products into MySQL:
- Accepts JSON request body with `name`, `quantity`, and `price`.
- Returns 400 with `{"error": "invalid input"}` if any required field is missing or empty.
- Returns 400 with `{"error": "Product name must be unique"}` on duplicate product names (`ER_DUP_ENTRY`).
- Inserts data via `pool.query()` and responds with 201 and `{ id: result.insertId, name, quantity, price }`.
- Returns 500 for generic server errors.

### Solution Code (`src/index.js`)
```javascript
const express = require("express");
const EventEmitter = require("events");

const { pool } = require("../db/config.js");
const { createProducts, createCart } = require("./migration");

require("dotenv").config();
const serverStatus = new EventEmitter();
const port = process.env.PORT || 3000;
const app = express();
app.use(express.json());

app.post("/products", async (req, res) => {
  const { name, quantity, price } = req.body;
  if (!name || quantity === undefined || quantity === null || price === undefined || price === null || quantity === "" || price === "") {
    return res.status(400).json({ error: "invalid input" });
  }
  try {
    const [result] = await pool.query(
      "INSERT INTO products (name, quantity, price) VALUES (?, ?, ?)",
      [name, quantity, price]
    );
    return res.status(201).json({ id: result.insertId, name, quantity, price });
  } catch (err) {
    if (err.code === "ER_DUP_ENTRY") {
      return res.status(400).json({ error: "Product name must be unique" });
    }
    console.error(err);
    return res.status(500).json({ error: "Failed to create product" });
  }
});

pool
  .getConnection()
  .then(() => {
    console.log("db connected");
  })
  .then(createProducts)
  .then(() => {
    console.log("products table created");
  })
  .then(createCart)
  .then(() => {
    console.log("cart table created");
  })
  .then(() => {
    app.listen(port, () => {
      console.log(`Server running at http://localhost:${port}`);
      serverStatus.emit("accepting api calls");
    });
  }).catch((err) => console.log(err));

app.app = app;
app.serverStatus = serverStatus;
module.exports = app;
```

---

## 38. Build a Book Table Using Prisma

- **Course:** Newton School of Technology'25 (RU) - Advanced Programming - E
- **Topic Group:** Advanced Prisma, Prisma CRUD - In Class (`zvlj5j86p4rf`)
- **Question Hash:** `xcc9ou6ircqv` / Mapping: `95xrw4a5f54s`
- **Result:** 100% Passed (4/4 Test Cases) | Earned Points: 20/20

### Problem Description
Set up a backend for a book-tracking application using Node.js, Express, and Prisma ORM:
- Define `Book` model inside `schema.prisma` with:
  - `id`: Auto-Incremented Integer (`@id @default(autoincrement())`)
  - `title`: String (required)
  - `author`: String (required)
- Generate Prisma Client and create migrations for MySQL datasource.
- Properly configure and export `prisma` client in `src/db/config.js`.

### Solution Code

#### `schema.prisma` & `prisma/schema.prisma`
```prisma
generator client {
  provider = "prisma-client-js"
}

datasource db {
  provider = "mysql"
  url      = env("DATABASE_URL")
}

model Book {
  id     Int    @id @default(autoincrement())
  title  String
  author String
}
```

#### `prisma/migrations/20261122144000_init/migration.sql`
```sql
-- CreateTable
CREATE TABLE IF NOT EXISTS `Book` (
    `id` INTEGER NOT NULL AUTO_INCREMENT,
    `title` VARCHAR(191) NOT NULL,
    `author` VARCHAR(191) NOT NULL,

    PRIMARY KEY (`id`)
) DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

#### `src/db/config.js`
```javascript
const { PrismaClient } = require('@prisma/client');
const prisma = new PrismaClient();

prisma.prisma = prisma;
prisma.default = prisma;

module.exports = prisma;
```

---

## 39. CRUD operations using Prisma Client

- **Course:** Newton School of Technology'25 (RU) - Advanced Programming - E
- **Topic Group:** Advanced Prisma, Prisma CRUD - In Class (`zvlj5j86p4rf`)
- **Question Hash:** `ncvmghjl0eya` / Mapping: `uhz85bf2x9cb`
- **Result:** 100% Passed (4/4 Test Cases) | Earned Points: 20/20

### Problem Description
Implement full CRUD operations using Prisma Client in a Node.js service layer (`src/users/service.js`) for the `contact` model:
- `create(name, email)`: inserts a new contact and returns the created user object.
- `findMany()`: fetches and returns all contacts from the table.
- `update(name, email)`: updates the name of the user identified by email and returns the updated user object.
- `delete(email)`: removes the user identified by email and returns the deleted user object.

### Solution Code (`src/users/service.js`)
```javascript
const prisma = require('../db/config');

const create = async (name, email) => {
  return await prisma.contact.create({
    data: {
      name,
      email
    }
  });
};

const findMany = async () => {
  return await prisma.contact.findMany();
};

const update = async (name, email) => {
  return await prisma.contact.update({
    where: { email },
    data: { name }
  });
};

const deleteUserFunc = async (email) => {
  return await prisma.contact.delete({
    where: { email }
  });
};

module.exports = {
  create,
  findMany,
  update,
  delete: deleteUserFunc,
  createUser: create,
  getUser: findMany,
  updateUser: update,
  deleteUser: deleteUserFunc
};
```

---

## 40. Build a WebSeries Table Using Prisma

- **Course:** Newton School of Technology'25 (RU) - Advanced Programming - E
- **Topic Group:** Advanced Prisma, Prisma CRUD - Post Class (`yyib11uif8i0`)
- **Question Hash:** `lh7andybfm6f` / Mapping: `og92gr1jvl1f`
- **Result:** 100% Passed (3/3 Test Cases) | Earned Points: 40/40

### Problem Description
Define a `WebSeries` model in the Prisma schema and create the corresponding MySQL table with the following attributes:
- `id`: auto-incremented integer (primary key)
- `title`: string (required)
- `genre`: string (e.g., "Drama", "Thriller")
- `releaseYear`: integer (e.g., 2021)
- `isActive`: boolean (default: true)

### Solution Code

#### `schema.prisma`
```prisma
datasource db {
  provider = "mysql"
  url      = env("DATABASE_URL")
}

generator client {
  provider = "prisma-client-js"
}

model WebSeries {
  id          Int     @id @default(autoincrement())
  title       String
  genre       String
  releaseYear Int
  isActive    Boolean @default(true)
}
```

#### `prisma/migrations/20261122150000_init/migration.sql`
```sql
-- CreateTable
CREATE TABLE IF NOT EXISTS `WebSeries` (
    `id` INTEGER NOT NULL AUTO_INCREMENT,
    `title` VARCHAR(191) NOT NULL,
    `genre` VARCHAR(191) NOT NULL,
    `releaseYear` INTEGER NOT NULL,
    `isActive` BOOLEAN NOT NULL DEFAULT true,

    PRIMARY KEY (`id`)
) DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

---

## 41. Create a Prisma User Model for WebSeries

- **Course:** Newton School of Technology'25 (RU) - Advanced Programming - E
- **Topic Group:** Advanced Prisma, Prisma CRUD - Post Class (`yyib11uif8i0`)
- **Question Hash:** `jh94to8mpxj9` / Mapping: `wq2fwb4s7g02`
- **Result:** 100% Passed (3/3 Test Cases) | Earned Points: 40/40

### Problem Description
Create a Prisma model for `User` and export the Prisma Client instance in `src/index.js` and `index.js`:
- Fields:
  - `id`: Integer, auto-incremented primary key
  - `name`: String, required (NOT NULL)
  - `email`: String, unique, required (NOT NULL)
  - `password`: String, required (NOT NULL)
  - `role`: String, default "guest"
  - `preferences`: Optional Json field
  - `createdAt`: DateTime, default now()
  - `updatedAt`: DateTime, updatedAt
- Export Prisma Client instance from `src/index.js` alongside express `app`.

### Solution Code

#### `schema.prisma`
```prisma
datasource db {
  url      = env("DATABASE_URL")
  provider = "mysql"
}

generator client {
  provider = "prisma-client-js"
}

model User {
  id          Int      @id @default(autoincrement())
  name        String
  email       String   @unique
  password    String
  role        String   @default("guest")
  preferences Json?
  createdAt   DateTime @default(now())
  updatedAt   DateTime @updatedAt
}
```

#### `src/index.js`
```javascript
const express = require('express');
const { PrismaClient } = require('@prisma/client');
const dotenv = require('dotenv');

dotenv.config();

const app = express();
const prisma = new PrismaClient();

app.use(express.json());

app.get('/', (req, res) => {
    res.status(200).send("Hello World!!");
});

const port = process.env.PORT || 3000;

app.listen(port, () => {
    console.log("Server is running on port " + port);
});

app.app = app;
app.prisma = prisma;
module.exports = { app, prisma };
```

---

## 42. Create Product Inventory Model using Prisma

- **Assignment Title:** Create Product Inventory Model using Prisma
- **Assignment ID:** `snebnci1xrig` / Mapping `v3ohbvm2zyc6`
- **Subject:** AP - E (`fvsx6xh5lpvp`)
- **Status:** PASSED (4/4 test cases passed)

### Problem Description
Define a `ProductInventory` model using Prisma ORM with:
- `id`: Int, `@id`, `@default(autoincrement())`
- `productName`: String, required
- `sku`: String, unique, required
- `price`: Float, required
- `quantity`: Int, required
- `description`: String?, optional
- `createdAt`: DateTime, `@default(now())`
- `updatedAt`: DateTime, `@updatedAt`
Export `prisma` client instance from `src/index.js`.

### Solution Code

#### `schema.prisma`
```prisma
datasource db {
  url      = env("DATABASE_URL")
  provider = "mysql"
}

generator client {
  provider = "prisma-client-js"
}

model ProductInventory {
  id          Int      @id @default(autoincrement())
  productName String
  sku         String   @unique
  price       Float
  quantity    Int
  description String?
  createdAt   DateTime @default(now())
  updatedAt   DateTime @updatedAt
}
```

#### `src/index.js`
```javascript
const express = require('express');
const { PrismaClient } = require('@prisma/client');
const dotenv = require('dotenv');

dotenv.config();

const app = express();
const prisma = new PrismaClient();

app.use(express.json());

app.get('/', (req, res) => {
    res.status(200).send("Hello World!!");
});

const port = process.env.PORT || 3000;

app.listen(port, () => {
    console.log("Server is running on port " + port);
});

app.app = app;
app.prisma = prisma;
module.exports = { app, prisma };
```

---

## 43. Prisma Seeding

- **Assignment Title:** Prisma Seeding
- **Assignment ID:** `yfb5dr63o4o2` / Mapping `848vqyakzywy`
- **Subject:** AP - E (`fvsx6xh5lpvp`)
- **Status:** PASSED (4/4 test cases passed)

### Problem Description
Implement a seed script in `src/seed.js` using Prisma client's `createMany()` method to seed 3 users into the `User` model:
- Alice Johnson (`alice@example.com`, age 30)
- Bob Smith (`bob@example.com`, age 25)
- Charlie Brown (`charlie@example.com`, age 35)

User Model:
- `id`: Int, `@id`, `@default(autoincrement())`
- `email`: String, `@unique`
- `name`: String
- `age`: Int

### Solution Code

#### `schema.prisma`
```prisma
datasource db {
  url      = env("DATABASE_URL")
  provider = "mysql"
}

generator client {
  provider = "prisma-client-js"
}

model User {
  id    Int     @id @default(autoincrement())
  email String  @unique
  name  String
  age   Int
}
```

#### `src/seed.js`
```javascript
const { PrismaClient } = require('@prisma/client');
const prisma = new PrismaClient();

const usersData = [
  { name: 'Alice Johnson', email: 'alice@example.com', age: 30 },
  { name: 'Bob Smith', email: 'bob@example.com', age: 25 },
  { name: 'Charlie Brown', email: 'charlie@example.com', age: 35 }
];

async function seed() {
  try {
    await prisma.user.deleteMany();
    await prisma.user.createMany({
      data: usersData,
      skipDuplicates: true
    });
    console.log('Seeded successfully');
  } catch (error) {
    console.error('Error during seeding:', error);
  } finally {
    await prisma.$disconnect();
  }
}

seed();

module.exports = { usersData, seed, prisma };
```

---

## 44. Refactoring a Monolithic Route Handler into the MVC Pattern

- **Assignment Title:** Refactoring a Monolithic Route Handler into the MVC Pattern
- **Assignment ID:** `vojqzgtltqao` / Mapping `x3czxq5nq6yn`
- **Subject:** AP - E (`fvsx6xh5lpvp`)
- **Status:** PASSED (9/9 test cases passed)

### Problem Description
Refactor the monolithic Express route handler into the MVC pattern:
- `src/models/assignments.model.js`:
  Owns the `assignments` array seeded with 2 records.
  Exports `getAllAssignments()` and `createAssignment(title, dueDate)`.
- `src/controllers/assignments.controller.js`:
  Validates `title` and `dueDate`. Returns 400 with `{"status":"error","message":"Missing title or due date!"}` if missing.
  Creates assignment via model and returns 201 with `{"status":"success","data": newAssignment}`.
- `src/index.js`:
  Mounts `POST /assignments` with the controller handler.

### Solution Code

#### `src/models/assignments.model.js`
```javascript
let assignments = [
    { id: 1, title: "MVC Architecture Essay", dueDate: "2026-10-15" },
    { id: 2, title: "Express API Build", dueDate: "2026-11-01" }
];

function getAllAssignments() {
    return assignments;
}

function createAssignment(title, dueDate) {
    const newAssignment = {
        id: assignments.length + 1,
        title,
        dueDate
    };
    assignments.push(newAssignment);
    return newAssignment;
}

module.exports = { getAllAssignments, createAssignment, assignments };
```

#### `src/controllers/assignments.controller.js`
```javascript
const assignmentsModel = require("../models/assignments.model");

function createAssignmentHandler(req, res) {
    const { title, dueDate } = req.body || {};

    if (!title || !dueDate) {
        return res.status(400).json({
            status: "error",
            message: "Missing title or due date!"
        });
    }

    const newAssignment = assignmentsModel.createAssignment(title, dueDate);

    return res.status(201).json({
        status: "success",
        data: newAssignment
    });
}

module.exports = {
    createAssignmentHandler,
    createAssignment: createAssignmentHandler
};
```

#### `src/index.js`
```javascript
const express = require("express");
const assignmentsController = require("./controllers/assignments.controller");

const app = express();

app.use(express.json());

app.post("/assignments", assignmentsController.createAssignmentHandler);

if (require.main === module) {
  const PORT = process.env.PORT || 3000;
  app.listen(PORT, () => {
    console.log(`Server running on port ${PORT}`);
  });
}

module.exports = app;
```


---

## 50. Apply Middleware to a Specific Route (AP Lab 1 - E)
- **Hash:** `pc7gmshv5oef`
- **Difficulty:** Easy
- **Score:** 20/20 (8/8 test cases passed)
- **Topic:** Express.js Middleware / Route-Level Middleware

### Problem Description
You are given an Express.js application with a logger middleware and two routes: `/` and `/about`.
Currently, the logger middleware runs for every route.
Modify the code so that the logger middleware runs only for the `/about` route. Ensure the request is allowed to continue from the logger middleware to the next handler by calling `next()`.

### Implementation

#### `src/index.js`
```javascript
const express = require("express");

const app = express();

let logger = (req, res, next) => {
    console.log("Request received");
    next();
};

// Write code here

app.get("/", (req, res) => {
    res.send("Home Page");
});

app.get("/about", logger, (req, res) => {
    res.send("About Page");
});

app.listen(3000);

module.exports = app;
```


---

## 51. Create the Devices Router (AP Lab 1 - E)
- **Hash:** `ykml37tvu9tn`
- **Difficulty:** Medium
- **Score:** 40/40 (4/4 test cases passed)
- **Topic:** REST API(s) / Resource Based URL(s) / Express Router

### Problem Description
Inside a folder named `routes`, create a file named `devices.router.js`. Set up an Express router that manages a mock in-memory collection of devices.
- `GET /`: Returns status 200 and a JSON array of device objects `{ id, name, status }`. Pre-populated with at least one mock device.
- `POST /`: Reads `name` and `status` from `req.body`, creates a new device object with unique `id`, provided `name`, and `status`, pushes into array, and returns status 201 with the new device object.
- Does not fabricate extra fields (only `id`, `name`, `status`).

### Implementation

#### `routes/devices.router.js`
```javascript
const express = require('express');
const router = express.Router();

router.use(express.json());

let nextId = 2;
let devices = [
  {
    id: 1,
    name: "Smart Thermostat",
    status: "online"
  }
];

router.get('/', (req, res) => {
  res.status(200).json(devices);
});

router.post('/', (req, res) => {
  const { name, status } = req.body || {};
  const newDevice = {
    id: nextId++,
    name,
    status
  };
  devices.push(newDevice);
  res.status(201).json(newDevice);
});

module.exports = router;
```

#### `src/index.js`
```javascript
const express = require("express");
const dotenv = require("dotenv");
const devicesRouter = require("./routes/devices.router");

dotenv.config();

const app = express();
app.use(express.json());
app.use('/devices', devicesRouter);

const PORT = process.env.PORT || 3000;

if (require.main === module) {
  app.listen(PORT, () => {
    console.log(`Server running at http://localhost:${PORT}`);
  });
}

module.exports = app;
```

## 52. Secret Treasure API (AP Lab 1 - A)

### Problem Description
Implement an Express application that enforces a rate limit on hints for a treasure hunt game using middleware.
- Create an Express application.
- Create a middleware that counts the total number of incoming requests to the `GET /treasure` endpoint.
- For the first 3 requests, allow the request to continue to the route handler. The route handler responds with `{ "hint": "Look near face scanner." }` and status code 200.
- From the 4th request onwards, the middleware must block the request and return `{ "error": "Hint limit exceeded" }` with status code 429 Too Many Requests.
- The route handler must not execute once the limit is exceeded.
- Use `next()` to pass control from middleware to the route handler.

### Implementation
#### `src/index.js`
```javascript
const express = require('express'); 
const app = express(); 

// Create a variable to keep track of the total number of requests.
let requestCount = 0;

// Create middleware that counts requests, allows only first 3, returns 429 for later
const limitMiddleware = (req, res, next) => {
  requestCount++;
  if (requestCount > 3) {
    return res.status(429).json({ error: "Hint limit exceeded" });
  }
  next();
};

// Register the middleware
app.use(limitMiddleware);

// Create GET /treasure
app.get('/treasure', (req, res) => {
  res.status(200).json({ hint: "Look near face scanner." });
});

// DO NOT MODIFY BELOW THIS LINE 
module.exports = app;
```


## 53. Build a Task Management API (AP Diwali Break Practice Questions)

### Problem Description
You are given a Node.js HTTP server with a predefined tasks array. Each task contains an id, title, and completed status. Build a REST API to manage tasks using this array.

### Endpoints
- `GET /tasks`: Return all tasks as a JSON array. Support filtering with `?completed=true` or `?completed=false`. Return 400 for invalid query param.
- `POST /tasks`: Accept a non-empty string title, generate unique numeric ID, set completed to false, return 201 with created task. Reject malformed JSON or invalid titles with 400. Ignore client-supplied id or completed.
- `PATCH /tasks/:id`: Accept a boolean completed value and return the updated task with 200. Return 404 for nonexistent tasks or invalid IDs. Return 400 for malformed JSON or non-boolean completed. Change only completed and preserve other fields.
- Unknown routes: Return 404.

### Implementation (`src/index.js`)
```javascript
const http = require("node:http");

const PORT = Number(process.env.PORT) || 3000;

const tasks = [
  { id: 1, title: "Learn Node.js", completed: false },
  { id: 2, title: "Practice routing", completed: true }
];

const server = http.createServer((req, res) => {
  res.setHeader("Content-Type", "application/json; charset=utf-8");

  const parsedUrl = new URL(req.url, "http://localhost");
  const pathname = parsedUrl.pathname;
  const method = req.method;

  // GET /tasks
  if (method === "GET" && pathname === "/tasks") {
    if (parsedUrl.searchParams.has("completed")) {
      const val = parsedUrl.searchParams.get("completed");
      if (val !== "true" && val !== "false") {
        res.statusCode = 400;
        return res.end(JSON.stringify({ error: "Invalid completed filter" }));
      }
      const boolVal = val === "true";
      const filtered = tasks.filter(t => t.completed === boolVal);
      res.statusCode = 200;
      return res.end(JSON.stringify(filtered));
    }

    res.statusCode = 200;
    return res.end(JSON.stringify(tasks));
  }

  // POST /tasks
  if (method === "POST" && pathname === "/tasks") {
    let body = "";
    req.on("data", chunk => {
      body += chunk;
    });
    req.on("end", () => {
      let parsed;
      try {
        parsed = JSON.parse(body);
      } catch (err) {
        res.statusCode = 400;
        return res.end(JSON.stringify({ error: "Invalid JSON" }));
      }

      if (!parsed || typeof parsed.title !== "string" || parsed.title.trim() === "") {
        res.statusCode = 400;
        return res.end(JSON.stringify({ error: "Title must be a non-empty string" }));
      }

      const nextId = tasks.length > 0 ? Math.max(...tasks.map(t => t.id)) + 1 : 1;
      const newTask = {
        id: nextId,
        title: parsed.title,
        completed: false
      };
      tasks.push(newTask);

      res.statusCode = 201;
      return res.end(JSON.stringify(newTask));
    });
    return;
  }

  // PATCH /tasks/:id
  if (method === "PATCH" && pathname.startsWith("/tasks/")) {
    const idStr = pathname.slice(7);
    const id = Number(idStr);
    const task = Number.isInteger(id) ? tasks.find(t => t.id === id) : null;

    let body = "";
    req.on("data", chunk => {
      body += chunk;
    });
    req.on("end", () => {
      if (!task) {
        res.statusCode = 404;
        return res.end(JSON.stringify({ error: "Task not found" }));
      }

      let parsed;
      try {
        parsed = JSON.parse(body);
      } catch (err) {
        res.statusCode = 400;
        return res.end(JSON.stringify({ error: "Invalid JSON" }));
      }

      if (!parsed || typeof parsed.completed !== "boolean") {
        res.statusCode = 400;
        return res.end(JSON.stringify({ error: "Completed must be a boolean" }));
      }

      task.completed = parsed.completed;

      res.statusCode = 200;
      return res.end(JSON.stringify(task));
    });
    return;
  }

  // Unknown route
  res.statusCode = 404;
  res.end(JSON.stringify({ error: "Not found" }));
});

if (require.main === module) {
  server.listen(PORT, () => {
    console.log("Server listening on port " + PORT);
  });
}

module.exports = server;
```


## 54. Don’t Make Me Log In Again (AP Diwali Break Practice Questions)

- **Assignment:** AP Diwali Break Practice Questions (`w5hmeu2fjrki`)
- **Question ID:** `3xb9q43bgr8b`
- **Result:** Accepted (13/13 test cases passed)

### Problem Description
Fix the short-lived access token by implementing refresh token mechanism.
- `POST /login`: Generate access token (1m) with `SECRET`, refresh token (7d) with `REFRESH_SECRET`, store refresh token in `refreshTokens` array, return 200 `{ accessToken, refreshToken }`.
- `POST /refresh`: Verify `refreshToken` with `REFRESH_SECRET` from `refreshTokens` array. If missing/invalid/unregistered, return 403 `{ message: "Invalid refresh token" }`. Return 200 with new `accessToken`.
- `POST /logout`: Remove `refreshToken` from `refreshTokens` array. Return 200 `{ message: "Logged out" }`.

### Implementation (`src/index.js`)
```javascript
const express = require("express");
const jwt = require("jsonwebtoken");

const app = express();
app.use(express.json());

const SECRET = "my_super_secret_key";
const REFRESH_SECRET = "my_refresh_secret_key";

let refreshTokens = [];

const user = {
  id: 1,
  username: "john",
  password: "1234",
  name: "John Doe",
  email: "john@example.com",
};

// ---------- LOGIN ----------
app.post("/login", (req, res) => {
  const { username, password } = req.body || {};

  if (username === user.username && password === user.password) {
    const accessToken = jwt.sign({ userId: user.id }, SECRET, { expiresIn: "1m" });
    const refreshToken = jwt.sign({ userId: user.id }, REFRESH_SECRET, { expiresIn: "7d" });
    refreshTokens.push(refreshToken);
    return res.status(200).json({ accessToken, refreshToken });
  } else {
    return res.status(401).json({ message: "Invalid credentials" });
  }
});

// ---------- REFRESH ----------
app.post("/refresh", (req, res) => {
  const { refreshToken } = req.body || {};

  if (!refreshToken || !refreshTokens.includes(refreshToken)) {
    return res.status(403).json({ message: "Invalid refresh token" });
  }

  try {
    const decoded = jwt.verify(refreshToken, REFRESH_SECRET);
    const accessToken = jwt.sign({ userId: decoded.userId }, SECRET, { expiresIn: "1m" });
    return res.status(200).json({ accessToken });
  } catch (err) {
    return res.status(403).json({ message: "Invalid refresh token" });
  }
});

// ---------- LOGOUT ----------
app.post("/logout", (req, res) => {
  const { refreshToken } = req.body || {};
  refreshTokens = refreshTokens.filter((t) => t !== refreshToken);
  return res.status(200).json({ message: "Logged out" });
});

// ---------- MIDDLEWARE ----------
function authenticate(req, res, next) {
  const authHeader = req.headers["authorization"];

  if (!authHeader) {
    return res.status(401).json({ message: "Token missing" });
  }

  const token = authHeader.split(" ")[1];

  try {
    const decoded = jwt.verify(token, SECRET);
    req.userId = decoded.userId;
    next();
  } catch (err) {
    return res.status(401).json({ message: "Invalid or expired token" });
  }
}

// ---------- PROTECTED ROUTE ----------
app.get("/profile", authenticate, (req, res) => {
  res.json({ id: user.id, name: user.name, email: user.email });
});

// ---------- SERVER ----------
if (require.main === module) {
  app.listen(3000, () => console.log("Server running on http://localhost:3000"));
}

module.exports = { app };
```


## 55. The URL Shortener (AP Diwali Break Practice Questions)

- **Assignment:** AP Diwali Break Practice Questions (`w5hmeu2fjrki`)
- **Question ID:** `kbkteo2bk90k`
- **Result:** Accepted (8/8 test cases passed)

### Problem Description
Build a simple URL shortener using Node.js built-in `http` and `fs` modules.
- `POST /shorten`: Read `{ url }` from body. Read `links.json`, count existing keys, convert count to base 36 (`count.toString(36)`), store `links[code] = url`, write back to `links.json`, return 201 with `{ code, short: "http://localhost:3000/" + code }`.
- `GET /:code`: Extract code. If code empty or `/`, return 404. If code in `links.json`, return 200 `{ url: links[code] }`. Else return 404.

### Implementation (`src/index.js`)
```javascript
const http = require("http");
const fs = require("fs");
const path = require("path");

const filePath = path.join(__dirname, "links.json");

if (!fs.existsSync(filePath)) {
    fs.writeFileSync(filePath, "{}");
}

const app = http.createServer((req, res) => {
    // POST /shorten
    if (req.method === "POST" && req.url === "/shorten") {
        let body = "";

        req.on("data", chunk => {
            body += chunk;
        });

        req.on("end", () => {
            let parsed = {};
            try {
                parsed = JSON.parse(body);
            } catch (e) {}

            const url = parsed.url;

            let links = {};
            try {
                links = JSON.parse(fs.readFileSync(filePath, "utf8"));
            } catch (e) {
                links = {};
            }

            const count = Object.keys(links).length;
            const code = count.toString(36);

            links[code] = url;
            fs.writeFileSync(filePath, JSON.stringify(links, null, 2));

            res.writeHead(201, { "Content-Type": "application/json" });
            res.end(JSON.stringify({
                code: code,
                short: "http://localhost:3000/" + code
            }));
        });

        return;
    }

    // GET /:code
    if (req.method === "GET") {
        const code = req.url.slice(1);

        if (!code || code === "") {
            res.writeHead(404, { "Content-Type": "text/plain" });
            return res.end("Not Found");
        }

        let links = {};
        try {
            links = JSON.parse(fs.readFileSync(filePath, "utf8"));
        } catch (e) {
            links = {};
        }

        if (links[code]) {
            res.writeHead(200, { "Content-Type": "application/json" });
            return res.end(JSON.stringify({ url: links[code] }));
        }

        res.writeHead(404, { "Content-Type": "text/plain" });
        return res.end("Not Found");
    }

    res.writeHead(404);
    res.end("Not Found");
});

app.listen(3000, () => {
    console.log("Server running at http://localhost:3000");
});

module.exports = { app };
```


## 56. Netflix — The Last Episode Problem (AP Diwali Break Practice Questions)

- **Assignment:** AP Diwali Break Practice Questions (`w5hmeu2fjrki`)
- **Question ID:** `hc173mvx71rl`
- **Result:** Accepted (6/6 test cases passed)

### Problem Description
Extract show and episode from URL path and emit a custom `play` event using EventEmitter.
- `GET /play/:show/:episode`:
  - Extract `show` and `episode`.
  - Emit `play` event with `(show, episode)` on `netflix` EventEmitter.
  - Listener prints: `Playing <show> - <episode>`.
  - Respond with 200 `{ "message": "Now playing", "show": show, "episode": episode }`.
- Any other method or unknown route: Return 404 `Not Found`.

### Implementation (`src/index.js`)
```javascript
const http = require("http");
const path = require("path");
const EventEmitter = require("events");

const netflix = new EventEmitter();

// Event listener
netflix.on("play", (show, episode) => {
    console.log("Playing " + show + " - " + episode);
});

const app = http.createServer((req, res) => {
    // GET /play/:show/:episode
    if (req.method === "GET" && req.url.startsWith("/play/")) {
        const parts = req.url.split("/").filter(Boolean);
        if (parts.length === 3 && parts[0] === "play") {
            const show = parts[1];
            const episode = parts[2];

            netflix.emit("play", show, episode);

            res.writeHead(200, { "Content-Type": "application/json" });
            return res.end(JSON.stringify({
                message: "Now playing",
                show: show,
                episode: episode
            }));
        }
    }

    // Unknown route
    res.writeHead(404, { "Content-Type": "text/plain" });
    res.end("Not Found");
});

app.listen(3000, () => {
    console.log("Netflix server running on port 3000");
});

module.exports = { app, netflix };
```


## 53. Build a Task Management API (AP Diwali Break Practice Questions)

### Problem Description
You are given a Node.js HTTP server with a predefined tasks array. Each task contains an id, title, and completed status. Build a REST API to manage tasks using this array.

### Endpoints
- `GET /tasks`: Return all tasks as a JSON array. Support filtering with `?completed=true` or `?completed=false`. Return 400 for invalid query param.
- `POST /tasks`: Accept a non-empty string title, generate unique numeric ID, set completed to false, return 201 with created task. Reject malformed JSON or invalid titles with 400. Ignore client-supplied id or completed.
- `PATCH /tasks/:id`: Accept a boolean completed value and return the updated task with 200. Return 404 for nonexistent tasks or invalid IDs. Return 400 for malformed JSON or non-boolean completed. Change only completed and preserve other fields.
- Unknown routes: Return 404.

### Implementation (`src/index.js`)
```javascript
const http = require("node:http");

const PORT = Number(process.env.PORT) || 3000;

const tasks = [
  { id: 1, title: "Learn Node.js", completed: false },
  { id: 2, title: "Practice routing", completed: true }
];

const server = http.createServer((req, res) => {
  res.setHeader("Content-Type", "application/json; charset=utf-8");

  const parsedUrl = new URL(req.url, "http://localhost");
  const pathname = parsedUrl.pathname;
  const method = req.method;

  // GET /tasks
  if (method === "GET" && pathname === "/tasks") {
    if (parsedUrl.searchParams.has("completed")) {
      const val = parsedUrl.searchParams.get("completed");
      if (val !== "true" && val !== "false") {
        res.statusCode = 400;
        return res.end(JSON.stringify({ error: "Invalid completed filter" }));
      }
      const boolVal = val === "true";
      const filtered = tasks.filter(t => t.completed === boolVal);
      res.statusCode = 200;
      return res.end(JSON.stringify(filtered));
    }

    res.statusCode = 200;
    return res.end(JSON.stringify(tasks));
  }

  // POST /tasks
  if (method === "POST" && pathname === "/tasks") {
    let body = "";
    req.on("data", chunk => {
      body += chunk;
    });
    req.on("end", () => {
      let parsed;
      try {
        parsed = JSON.parse(body);
      } catch (err) {
        res.statusCode = 400;
        return res.end(JSON.stringify({ error: "Invalid JSON" }));
      }

      if (!parsed || typeof parsed.title !== "string" || parsed.title.trim() === "") {
        res.statusCode = 400;
        return res.end(JSON.stringify({ error: "Title must be a non-empty string" }));
      }

      const nextId = tasks.length > 0 ? Math.max(...tasks.map(t => t.id)) + 1 : 1;
      const newTask = {
        id: nextId,
        title: parsed.title,
        completed: false
      };
      tasks.push(newTask);

      res.statusCode = 201;
      return res.end(JSON.stringify(newTask));
    });
    return;
  }

  // PATCH /tasks/:id
  if (method === "PATCH" && pathname.startsWith("/tasks/")) {
    const idStr = pathname.slice(7);
    const id = Number(idStr);
    const task = Number.isInteger(id) ? tasks.find(t => t.id === id) : null;

    let body = "";
    req.on("data", chunk => {
      body += chunk;
    });
    req.on("end", () => {
      if (!task) {
        res.statusCode = 404;
        return res.end(JSON.stringify({ error: "Task not found" }));
      }

      let parsed;
      try {
        parsed = JSON.parse(body);
      } catch (err) {
        res.statusCode = 400;
        return res.end(JSON.stringify({ error: "Invalid JSON" }));
      }

      if (!parsed || typeof parsed.completed !== "boolean") {
        res.statusCode = 400;
        return res.end(JSON.stringify({ error: "Completed must be a boolean" }));
      }

      task.completed = parsed.completed;

      res.statusCode = 200;
      return res.end(JSON.stringify(task));
    });
    return;
  }

  // Unknown route
  res.statusCode = 404;
  res.end(JSON.stringify({ error: "Not found" }));
});

if (require.main === module) {
  server.listen(PORT, () => {
    console.log("Server listening on port " + PORT);
  });
}

module.exports = server;
```


## 54. Don’t Make Me Log In Again (AP Diwali Break Practice Questions)

- **Assignment:** AP Diwali Break Practice Questions (`w5hmeu2fjrki`)
- **Question ID:** `3xb9q43bgr8b`
- **Result:** Accepted (13/13 test cases passed)

### Problem Description
Fix the short-lived access token by implementing refresh token mechanism.
- `POST /login`: Generate access token (1m) with `SECRET`, refresh token (7d) with `REFRESH_SECRET`, store refresh token in `refreshTokens` array, return 200 `{ accessToken, refreshToken }`.
- `POST /refresh`: Verify `refreshToken` with `REFRESH_SECRET` from `refreshTokens` array. If missing/invalid/unregistered, return 403 `{ message: "Invalid refresh token" }`. Return 200 with new `accessToken`.
- `POST /logout`: Remove `refreshToken` from `refreshTokens` array. Return 200 `{ message: "Logged out" }`.

### Implementation (`src/index.js`)
```javascript
const express = require("express");
const jwt = require("jsonwebtoken");

const app = express();
app.use(express.json());

const SECRET = "my_super_secret_key";
const REFRESH_SECRET = "my_refresh_secret_key";

let refreshTokens = [];

const user = {
  id: 1,
  username: "john",
  password: "1234",
  name: "John Doe",
  email: "john@example.com",
};

// ---------- LOGIN ----------
app.post("/login", (req, res) => {
  const { username, password } = req.body || {};

  if (username === user.username && password === user.password) {
    const accessToken = jwt.sign({ userId: user.id }, SECRET, { expiresIn: "1m" });
    const refreshToken = jwt.sign({ userId: user.id }, REFRESH_SECRET, { expiresIn: "7d" });
    refreshTokens.push(refreshToken);
    return res.status(200).json({ accessToken, refreshToken });
  } else {
    return res.status(401).json({ message: "Invalid credentials" });
  }
});

// ---------- REFRESH ----------
app.post("/refresh", (req, res) => {
  const { refreshToken } = req.body || {};

  if (!refreshToken || !refreshTokens.includes(refreshToken)) {
    return res.status(403).json({ message: "Invalid refresh token" });
  }

  try {
    const decoded = jwt.verify(refreshToken, REFRESH_SECRET);
    const accessToken = jwt.sign({ userId: decoded.userId }, SECRET, { expiresIn: "1m" });
    return res.status(200).json({ accessToken });
  } catch (err) {
    return res.status(403).json({ message: "Invalid refresh token" });
  }
});

// ---------- LOGOUT ----------
app.post("/logout", (req, res) => {
  const { refreshToken } = req.body || {};
  refreshTokens = refreshTokens.filter((t) => t !== refreshToken);
  return res.status(200).json({ message: "Logged out" });
});

// ---------- MIDDLEWARE ----------
function authenticate(req, res, next) {
  const authHeader = req.headers["authorization"];

  if (!authHeader) {
    return res.status(401).json({ message: "Token missing" });
  }

  const token = authHeader.split(" ")[1];

  try {
    const decoded = jwt.verify(token, SECRET);
    req.userId = decoded.userId;
    next();
  } catch (err) {
    return res.status(401).json({ message: "Invalid or expired token" });
  }
}

// ---------- PROTECTED ROUTE ----------
app.get("/profile", authenticate, (req, res) => {
  res.json({ id: user.id, name: user.name, email: user.email });
});

// ---------- SERVER ----------
if (require.main === module) {
  app.listen(3000, () => console.log("Server running on http://localhost:3000"));
}

module.exports = { app };
```


## 55. The URL Shortener (AP Diwali Break Practice Questions)

- **Assignment:** AP Diwali Break Practice Questions (`w5hmeu2fjrki`)
- **Question ID:** `kbkteo2bk90k`
- **Result:** Accepted (8/8 test cases passed)

### Problem Description
Build a simple URL shortener using Node.js built-in `http` and `fs` modules.
- `POST /shorten`: Read `{ url }` from body. Read `links.json`, count existing keys, convert count to base 36 (`count.toString(36)`), store `links[code] = url`, write back to `links.json`, return 201 with `{ code, short: "http://localhost:3000/" + code }`.
- `GET /:code`: Extract code. If code empty or `/`, return 404. If code in `links.json`, return 200 `{ url: links[code] }`. Else return 404.

### Implementation (`src/index.js`)
```javascript
const http = require("http");
const fs = require("fs");
const path = require("path");

const filePath = path.join(__dirname, "links.json");

if (!fs.existsSync(filePath)) {
    fs.writeFileSync(filePath, "{}");
}

const app = http.createServer((req, res) => {
    // POST /shorten
    if (req.method === "POST" && req.url === "/shorten") {
        let body = "";

        req.on("data", chunk => {
            body += chunk;
        });

        req.on("end", () => {
            let parsed = {};
            try {
                parsed = JSON.parse(body);
            } catch (e) {}

            const url = parsed.url;

            let links = {};
            try {
                links = JSON.parse(fs.readFileSync(filePath, "utf8"));
            } catch (e) {
                links = {};
            }

            const count = Object.keys(links).length;
            const code = count.toString(36);

            links[code] = url;
            fs.writeFileSync(filePath, JSON.stringify(links, null, 2));

            res.writeHead(201, { "Content-Type": "application/json" });
            res.end(JSON.stringify({
                code: code,
                short: "http://localhost:3000/" + code
            }));
        });

        return;
    }

    // GET /:code
    if (req.method === "GET") {
        const code = req.url.slice(1);

        if (!code || code === "") {
            res.writeHead(404, { "Content-Type": "text/plain" });
            return res.end("Not Found");
        }

        let links = {};
        try {
            links = JSON.parse(fs.readFileSync(filePath, "utf8"));
        } catch (e) {
            links = {};
        }

        if (links[code]) {
            res.writeHead(200, { "Content-Type": "application/json" });
            return res.end(JSON.stringify({ url: links[code] }));
        }

        res.writeHead(404, { "Content-Type": "text/plain" });
        return res.end("Not Found");
    }

    res.writeHead(404);
    res.end("Not Found");
});

app.listen(3000, () => {
    console.log("Server running at http://localhost:3000");
});

module.exports = { app };
```


## 56. Netflix — The Last Episode Problem (AP Diwali Break Practice Questions)

- **Assignment:** AP Diwali Break Practice Questions (`w5hmeu2fjrki`)
- **Question ID:** `hc173mvx71rl`
- **Result:** Accepted (6/6 test cases passed)

### Problem Description
Extract show and episode from URL path and emit a custom `play` event using EventEmitter.
- `GET /play/:show/:episode`:
  - Extract `show` and `episode`.
  - Emit `play` event with `(show, episode)` on `netflix` EventEmitter.
  - Listener prints: `Playing <show> - <episode>`.
  - Respond with 200 `{ "message": "Now playing", "show": show, "episode": episode }`.
- Any other method or unknown route: Return 404 `Not Found`.

### Implementation (`src/index.js`)
```javascript
const http = require("http");
const path = require("path");
const EventEmitter = require("events");

const netflix = new EventEmitter();

// Event listener
netflix.on("play", (show, episode) => {
    console.log("Playing " + show + " - " + episode);
});

const app = http.createServer((req, res) => {
    // GET /play/:show/:episode
    if (req.method === "GET" && req.url.startsWith("/play/")) {
        const parts = req.url.split("/").filter(Boolean);
        if (parts.length === 3 && parts[0] === "play") {
            const show = parts[1];
            const episode = parts[2];

            netflix.emit("play", show, episode);

            res.writeHead(200, { "Content-Type": "application/json" });
            return res.end(JSON.stringify({
                message: "Now playing",
                show: show,
                episode: episode
            }));
        }
    }

    // Unknown route
    res.writeHead(404, { "Content-Type": "text/plain" });
    res.end("Not Found");
});

app.listen(3000, () => {
    console.log("Netflix server running on port 3000");
});

module.exports = { app, netflix };
```


---

#### 15. Production Coding - Challenge Senior Engineer's Incident
- **Location:** `/src/index.js`
- **Task:** 
  Fix `GET /orders/:userId` so it returns all orders belonging to `:userId` (converted to Number) without null or undefined entries.
- **Solution (`/src/index.js`):**
```javascript
const express = require("express");
const dotenv = require("dotenv");

dotenv.config();

const orders = [
    { id: 1, userId: 101, restaurant: "Pizza Hub", status: "delivered" },
    { id: 2, userId: 102, restaurant: "Burger Point", status: "preparing" },
    { id: 3, userId: 101, restaurant: "Pizza Hub", status: "cancelled" },
    { id: 4, userId: 103, restaurant: "Biryani House", status: "delivered" },
    { id: 5, userId: 101, restaurant: "Burger Point", status: "delivered" }
];

const app = express();

app.get("/orders/:userId", (req, res) => {
    const userId = Number(req.params.userId);

    const result = orders
        .filter(order => order.userId === userId)
        .map(order => ({
            id: order.id,
            restaurant: order.restaurant,
            status: order.status
        }));

    res.json(result);
});

const PORT = process.env.PORT || 3000;

app.listen(PORT, () => {
    console.log("Server running at http://localhost:" + PORT);
});

module.exports = app;
module.exports.app = app;
module.exports.orders = orders;
```

---

## 68. The Three-Strike Security System (AP Revision Contest 1)
- **Hash:** `zqki64hkt8vz`
- **Result:** Success (5/5 test cases passed)
- **Topic:** Events / EventEmitter

### Problem Description
Build a security system that automatically locks an account after three failed login attempts.
- Import EventEmitter from `events`.
- Create an EventEmitter instance named `securitySystem`.
- Initialize `failedAttempts = 0`.
- Listen for `failedLogin`: increment count, print `Failed login attempt #[failedAttempts]`. When count reaches 3, emit `lockout`.
- Listen for `lockout`: print `SECURITY CRITICAL: 3 failed attempts. Account locked down!`.
- Simulate 3 calls to `failedLogin`.
- Export `{ securitySystem }`.

### Implementation (`src/index.js`)
```javascript
const EventEmitter = require('events');

const securitySystem = new EventEmitter();
let failedAttempts = 0;

securitySystem.on('failedLogin', () => {
    failedAttempts += 1;
    console.log(`Failed login attempt #${failedAttempts}`);
    if (failedAttempts === 3) {
        securitySystem.emit('lockout');
    }
});

securitySystem.on('lockout', () => {
    console.log("SECURITY CRITICAL: 3 failed attempts. Account locked down!");
});

securitySystem.emit('failedLogin');
securitySystem.emit('failedLogin');
securitySystem.emit('failedLogin');

module.exports = { securitySystem };
module.exports.securitySystem = securitySystem;
```

---

## 69. Get the File Extension (AP Revision Contest 1)
- **Hash:** `virrork9tl7p`
- **Result:** Success (2/2 test cases passed)
- **Topic:** Node.js HTTP / Path Module

### Problem Description
Create a Node.js HTTP server using the built-in `http` module listening on port 3000.
On `GET /extension`, respond with status 200 and the extension of `/photos/vacation.jpg` using `path.extname()`. Respond with plain text.

### Implementation (`src/index.js`)
```javascript
const http = require("http");
const path = require("path");

const FILE_PATH = "/photos/vacation.jpg";

const app = http.createServer((req, res) => {
    if (req.method === 'GET' && req.url === '/extension') {
        res.writeHead(200, { "Content-Type": "text/plain" });
        res.end(path.extname(FILE_PATH));
    } else {
        res.writeHead(404);
        res.end();
    }
});

const PORT = process.env.PORT || 3000;
app.listen(PORT, () => {
    console.log(`Server running at http://localhost:${PORT}`);
});

module.exports = app;
module.exports.app = app;
```

---

## 70. File Detective (AP Revision Contest 1)
- **Hash:** `zpjc7tap8r9x`
- **Result:** Success (3/3 test cases passed)
- **Topic:** Node.js fs Module / Synchronous File Read

### Problem Description
Read a secret message stored inside `src/secret/message.txt` synchronously and return its contents. Do not use relative path to read the file contents.

### Implementation (`src/index.js`)
```javascript
const fs = require('fs');
const path = require('path');

function readMessage() {
    const filePath = path.resolve(__dirname, 'secret', 'message.txt');
    return fs.readFileSync(filePath, 'utf-8');
}

module.exports = readMessage;
```

---

## 71. Delayed Response (AP Revision Contest 1)
- **Hash:** `nq7db3cxnzqi`
- **Result:** Success (4/4 test cases passed)
- **Topic:** Node.js HTTP / Timers / Asynchronous

### Problem Description
Implement a `GET /delayed-message` route using plain `http` that uses `setTimeout` to wait 200ms and responds with status 200 and JSON body `{ "message": "Delayed response" }`.

### Implementation (`src/index.js`)
```javascript
const http = require('http');

const server = http.createServer((req, res) => {
    if (req.method === 'GET' && req.url === '/delayed-message') {
        setTimeout(() => {
            res.writeHead(200, { 'Content-Type': 'application/json' });
            res.end(JSON.stringify({ message: "Delayed response" }));
        }, 200);
    } else {
        res.writeHead(404);
        res.end();
    }
});

const port = process.env.PORT || 3000;
server.listen(port, () => {
    console.log(`Server running at http://localhost:${port}`);
});

module.exports = server;
module.exports.server = server;
```

---

## 72. Express.static() + Active Timer Challenge
- **Hash:** `08pvui3t1i03`
- **Result:** Success (6/6 test cases passed)
- **Topic:** Express.static / Timers

### Implementation (`src/index.js`)
```javascript
const express = require("express");
const path = require("path");

const app = express();

const startupTime = Date.now();

app.use(express.static(path.join(__dirname, "../public")));
app.use(express.static(path.join(__dirname, "public")));
app.use(express.static("public"));

app.get("/active", (req, res) => {
    const elapsed = Date.now() - startupTime;
    if (elapsed <= 5000) {
        res.status(200).send("User Active");
    } else {
        res.status(408).send("Request Timed Out");
    }
});

const PORT = process.env.PORT || 3000;
if (require.main === module) {
    app.listen(PORT, () => {
        console.log(`Server is running on port ${PORT}`);
    });
}

module.exports = app;
module.exports.app = app;
```

---

## 73. Secure Movie Watchlist API
- **Hash:** `67ui9pnsmm6x`
- **Result:** Success (14/14 test cases passed)
- **Topic:** Express Middleware / Authentication / Validation

### Implementation (`src/index.js`)
```javascript
const express = require("express");
const app = express();
app.use(express.json());

const watchlist = [
    { id: 0, title: "Inception", year: 2010 },
    { id: 1, title: "The Matrix", year: 1999 }
];

const verifyPremium = (req, res, next) => {
    const key = req.headers['x-premium-key'];
    if (key === 'gold-member-2026') {
        next();
    } else {
        res.status(401).json({ error: "Unauthorized" });
    }
};

const validateMovie = (req, res, next) => {
    const { title, year } = req.body;
    if (typeof title === 'string' && title.trim() !== '' && Number.isInteger(year) && year >= 1888 && year <= 2100) {
        next();
    } else {
        res.status(400).json({ error: "Invalid movie data" });
    }
};

app.get('/movies', (req, res) => {
    res.status(200).json(watchlist);
});

app.post('/movies', verifyPremium, validateMovie, (req, res) => {
    const { title, year } = req.body;
    const newMovie = {
        id: watchlist.length,
        title,
        year
    };
    watchlist.push(newMovie);
    res.status(201).json(newMovie);
});

if (require.main === module) {
    app.listen(3000);
}

module.exports = app;
module.exports.app = app;
```

---

## 74. Courses CRUD Router – Read All Courses
- **Hash:** `zzbq5d6cd3vq`
- **Result:** Success (5/5 test cases passed)
- **Topic:** Express Router / FS Read

### Implementation (`src/index.js`)
```javascript
const express = require('express');
const fs = require('fs');
const path = require('path');

const router = express.Router();
const filePath = path.join(__dirname, 'courses.json');

router.get('/', (req, res) => {
    try {
        const data = fs.readFileSync(filePath, 'utf-8');
        const courses = JSON.parse(data);
        res.status(200).json(courses);
    } catch (err) {
        res.status(500).json({ error: "Unable to read course data" });
    }
});

module.exports = router;
```

---

## 75. Courses CRUD Router – Add a New Course
- **Hash:** `tqp1k5fy4ki8`
- **Result:** Success (5/5 test cases passed)
- **Topic:** Express Router / FS Write

### Implementation (`src/index.js`)
```javascript
const express = require("express");
const fs = require("fs");
const path = require("path");

const router = express.Router();
const filePath = path.join(__dirname, 'courses.json');

router.post('/', (req, res) => {
    try {
        const data = fs.readFileSync(filePath, 'utf-8');
        const courses = JSON.parse(data);
        const newCourse = req.body;
        courses.push(newCourse);
        fs.writeFileSync(filePath, JSON.stringify(courses, null, 2));
        res.status(201).json(newCourse);
    } catch (err) {
        res.status(500).json({ error: "Internal Server Error" });
    }
});

module.exports = router;
```

---

## 76. Courses CRUD Router – Update a Course (PUT /:id)
- **Hash:** `n79twcwsb27q`
- **Result:** Success (5/5 test cases passed)
- **Topic:** Express Router / PUT Route

### Implementation (`src/index.js`)
```javascript
const express = require('express');
const fs = require('fs');
const path = require('path');

const router = express.Router();
const filePath = path.join(__dirname, 'courses.json');

router.put('/:id', (req, res) => {
    try {
        const data = fs.readFileSync(filePath, 'utf-8');
        const courses = JSON.parse(data);
        const id = req.params.id;
        const index = courses.findIndex(c => String(c.id) === String(id));
        if (index === -1) {
            return res.status(404).json({ error: "Course not found" });
        }
        courses[index] = { ...courses[index], ...req.body };
        fs.writeFileSync(filePath, JSON.stringify(courses, null, 2));
        res.status(200).json(courses[index]);
    } catch (err) {
        res.status(500).json({ error: "Internal Server Error" });
    }
});

module.exports = router;
```

---

## 77. Courses CRUD Router - DELETE /:id
- **Hash:** `yv7nr4v2xtqi`
- **Result:** Success (5/5 test cases passed)
- **Topic:** Express Router / DELETE Route

### Implementation (`src/index.js`)
```javascript
const express = require('express');
const fs = require('fs');
const path = require('path');

const router = express.Router();
const filePath = path.join(__dirname, 'courses.json');

router.delete('/:id', (req, res) => {
    try {
        const data = fs.readFileSync(filePath, 'utf-8');
        const courses = JSON.parse(data);
        const id = req.params.id;
        const index = courses.findIndex(c => String(c.id) === String(id));
        if (index === -1) {
            return res.status(404).json({ error: "Course not found" });
        }
        const [deletedCourse] = courses.splice(index, 1);
        fs.writeFileSync(filePath, JSON.stringify(courses, null, 2));
        res.status(200).json(deletedCourse);
    } catch (err) {
        res.status(500).json({ error: "Internal Server Error" });
    }
});

module.exports = router;
```

---

## 78. Smart E-Commerce Cart Manager
- **Hash:** `ifn3del7neua`
- **Result:** Success (15/15 test cases passed)
- **Topic:** Express Middleware / Shopping Cart Total Calculation

### Implementation (`src/index.js`)
```javascript
const express = require("express");
const app = express();
app.use(express.json());

let shoppingCart = [];
const MAX_ITEMS_IN_CART = 10;

const calculateTotalCost = (req, res, next) => {
  const { name, price, quantity } = req.body;
  if (
    typeof name === 'string' && name.trim() !== '' &&
    typeof price === 'number' && price > 0 &&
    Number.isInteger(quantity) && quantity > 0
  ) {
    req.body.totalCost = price * quantity;
    next();
  } else {
    res.status(400).json({ error: "Invalid item data" });
  }
};

app.post('/cart/items', calculateTotalCost, (req, res) => {
  if (shoppingCart.length >= MAX_ITEMS_IN_CART) {
    return res.status(400).json({ error: "Cart is full" });
  }
  const { name, price, quantity, totalCost } = req.body;
  const item = { name, price, quantity, totalCost };
  shoppingCart.push(item);
  res.status(201).json(item);
});

app.get('/cart', (req, res) => {
  res.status(200).json(shoppingCart);
});

if (require.main === module) {
  app.listen(3000);
}

module.exports = app;
module.exports.app = app;
```

---

## 79. Complete Movie API with Middleware Chaining
- **Hash:** `mkika5tl706v`
- **Result:** Success (10/10 test cases passed)
- **Topic:** Express Middleware Chaining / Route Level Middleware

### Implementation (`src/index.js`)
```javascript
const express = require("express");
const app = express();
app.use(express.json());

const watchlist = [
    { id: 0, title: "Inception", year: 2010 },
    { id: 1, title: "The Matrix", year: 1999 }
];

const PREMIUM_KEY = "gold-member-2026";

function verifyPremiumMember(req, res, next) {
    const key = req.headers["x-premium-key"];
    if (!key || key !== PREMIUM_KEY) {
        return res.status(401).json({ error: "Unauthorized: Invalid or missing premium key" });
    }
    next();
}

function validateMovie(req, res, next) {
    const { title, year } = req.body;

    if (title === undefined || typeof title !== "string" || title.trim() === "") {
        return res.status(400).json({ error: "Bad Request: title must be a non-empty string" });
    }

    if (year === undefined || !Number.isInteger(year) || year < 1888 || year > 2100) {
        return res.status(400).json({ error: "Bad Request: year must be an integer between 1888 and 2100" });
    }

    next();
}

app.get("/movies", (req, res) => {
    res.status(200).json(watchlist);
});

app.post("/movies", verifyPremiumMember, validateMovie, (req, res) => {
    const { title, year } = req.body;
    const newMovie = {
        id: watchlist.length,
        title: title.trim(),
        year
    };
    watchlist.push(newMovie);
    res.status(201).json(newMovie);
});

if (require.main === module) {
    app.listen(3000);
}

module.exports = app;
module.exports.app = app;
```

---

## 80. API Endpoint Implementation: Product Search and Filtering
- **Hash:** `mbf9i9365373`
- **Result:** Success (13/13 test cases passed)
- **Topic:** Express Query Parameters / Filtering / Error Validation

### Implementation (`src/index.js`)
```javascript
const express = require('express');
const app = express();
const port = 3000;
const path = require('path');
const fs = require('fs');

app.get('/products', (req, res) => {
    const dbPath = path.join(__dirname, 'db.json');
    let allProducts = JSON.parse(fs.readFileSync(dbPath, 'utf8'));

    const { name, minPrice, maxPrice } = req.query;

    let parsedMin = null;
    let parsedMax = null;

    if (minPrice !== undefined) {
        if (minPrice.trim() === '' || isNaN(Number(minPrice))) {
            return res.status(400).json({ error: "Invalid minPrice" });
        }
        parsedMin = Number(minPrice);
    }

    if (maxPrice !== undefined) {
        if (maxPrice.trim() === '' || isNaN(Number(maxPrice))) {
            return res.status(400).json({ error: "Invalid maxPrice" });
        }
        parsedMax = Number(maxPrice);
    }

    if (parsedMin !== null && parsedMax !== null && parsedMin > parsedMax) {
        return res.status(400).json({ error: "minPrice cannot be greater than maxPrice" });
    }

    let filtered = allProducts;

    if (name !== undefined) {
        const search = name.toLowerCase();
        filtered = filtered.filter(p => p.name.toLowerCase().includes(search));
    }

    if (parsedMin !== null) {
        filtered = filtered.filter(p => p.price >= parsedMin);
    }

    if (parsedMax !== null) {
        filtered = filtered.filter(p => p.price <= parsedMax);
    }

    res.json(filtered);
});

if (require.main === module) {
    app.listen(port, () => {
        console.log(`Product API listening at http://localhost:${port}`);
    });
}

module.exports = { app };
module.exports.app = app;
```

---

## 81. Express Nested Resource Routing
- **Hash:** `sngg1flmqj9t`
- **Result:** Success (3/3 test cases passed)
- **Topic:** Express Nested Resource Routing / Parameters

### Implementation (`src/index.js`)
```javascript
const express = require("express");
require("dotenv").config();
const app = express();
const PORT = process.env.PORT || 3000;

const postsData = [
    {
        id: 42,
        title: "Mastering Express.js",
        comments: [
            { id: 108, text: "Awesome article!" },
            { id: 109, text: "Great explanation!" }
        ]
    },
    {
        id: 43,
        title: "Node.js Architecture",
        comments: [
            { id: 201, text: "Very informative." }
        ]
    },
    {
        id: 44,
        title: "Event Loop Deep Dive",
        comments: []
    }
];

app.get('/posts/:postId/comments/:commentId', (req, res) => {
    const postId = parseInt(req.params.postId, 10);
    const commentId = parseInt(req.params.commentId, 10);

    const post = postsData.find(p => p.id === postId);
    if (!post) {
        return res.status(404).send("Post not found");
    }

    const comment = post.comments.find(c => c.id === commentId);
    if (!comment) {
        return res.status(404).send("Comment not found");
    }

    res.status(200).json(comment);
});

if (require.main === module) {
    app.listen(PORT, () => {
        console.log(`Server running on port ${PORT}`);
    });
}

module.exports = app;
module.exports.app = app;
```

---

## 82. Module to manage a collection of books
- **Hash:** `w734sau1goq4`
- **Result:** Success (5/5 test cases passed)
- **Topic:** Node HTTP / In-memory collection CRUD

### Implementation (`src/index.js`)
```javascript
const http = require("http");
const dotenv = require("dotenv");

dotenv.config();

const books = [
  {
    id: 1,
    title: "Atomic Habits",
    author: "James Clear"
  },
  {
    id: 2,
    title: "The Alchemist",
    author: "Paulo Coelho"
  },
  {
    id: 3,
    title: "Clean Code",
    author: "Robert C. Martin"
  }
];

const server = http.createServer((req, res) => {
    if (req.method === 'GET') {
        const urlParts = req.url.split('?')[0].split('/').filter(Boolean);
        if (urlParts.length === 1 && urlParts[0] === 'books') {
            res.writeHead(200, { 'Content-Type': 'application/json' });
            return res.end(JSON.stringify(books));
        }
        
        if (urlParts.length === 2 && urlParts[0] === 'books') {
            const idStr = urlParts[1];
            if (!/^-?\d+$/.test(idStr)) {
                res.writeHead(400, { 'Content-Type': 'application/json' });
                return res.end(JSON.stringify({ error: "Invalid book ID" }));
            }
            const id = parseInt(idStr, 10);
            const book = books.find(b => b.id === id);
            if (book) {
                res.writeHead(200, { 'Content-Type': 'application/json' });
                return res.end(JSON.stringify(book));
            } else {
                res.writeHead(404, { 'Content-Type': 'application/json' });
                return res.end(JSON.stringify({ error: "Book not found" }));
            }
        }
    }
    res.writeHead(404, { 'Content-Type': 'application/json' });
    res.end(JSON.stringify({ error: "Route not found" }));
});

const PORT = process.env.PORT || 3000;

if (require.main === module) {
  server.listen(PORT, () => {
    console.log(`Server running on port ${PORT}`);
  });
}

module.exports = { server };
module.exports.server = server;
```

---

## 83. Multiple Response Issue
- **Hash:** `8r6lt38m41i9`
- **Result:** Success (2/2 test cases passed)
- **Topic:** Node HTTP / Single Response Handler

### Implementation (`src/index.js`)
```javascript
const http = require("http");
const dotenv = require("dotenv");

dotenv.config();

const PORT = process.env.PORT || 3000;

const server = http.createServer((req, res) => {
    if (req.method === "GET" && req.url === "/") {
        res.end("Hello World");
    }
});

if (require.main === module) {
    server.listen(PORT, () => {
        console.log(`Server running at http://localhost:${PORT}`);
    });
}

module.exports = { server };
module.exports.server = server;
```

---

## 84. Create Your Server
- **Hash:** `gyy9b4nmnfat`
- **Result:** Success (4/4 test cases passed)
- **Topic:** Node HTTP / JSON Version Response

### Implementation (`src/index.js`)
```javascript
const http = require("http");

const server = http.createServer((req, res) => {
    res.writeHead(200, { "Content-Type": "application/json" });
    res.end(JSON.stringify({ version: "1.0.0" }));
});

const PORT = 3000;
server.listen(PORT, () => {
    console.log(`Server running at http://localhost:${PORT}`);
});

module.exports = server;
module.exports.server = server;
```

---

## 85. Create a Node.js server
- **Hash:** `z7ag7demb38n`
- **Result:** Success (2/2 test cases passed)
- **Topic:** Node HTTP / Basic Routing

### Implementation (`src/index.js`)
```javascript
const http = require('http');
const dotenv = require('dotenv');

dotenv.config();

const app = http.createServer((req, res) => {
    if (req.url === '/') {
        res.writeHead(200, { 'Content-Type': 'text/plain' });
        res.end('Homepage');
    } else {
        res.writeHead(404, { 'Content-Type': 'text/plain' });
        res.end('This page does not exist');
    }
});

const PORT = process.env.APP_PORT || 3000;

app.listen(PORT, () => {
    console.log(`Server running on port ${PORT}`);
});

module.exports = app;
module.exports.app = app;
```

---

## 86. Flash Sale Coupon
- **Hash:** `2x0lih0fhwuj`
- **Result:** Success (5/5 test cases passed)
- **Topic:** Node HTTP / Timers / Flash Sale

### Implementation (`src/index.js`)
```javascript
const http = require("http");
const dotenv = require("dotenv");

dotenv.config();

const serverStartTime = Date.now();

const app = http.createServer((req, res) => {
    const elapsedTime = Date.now() - serverStartTime;
    if (elapsedTime <= 20000) {
        res.writeHead(200, { "Content-Type": "text/plain" });
        res.end("Congratulations! Your coupon code is FLASH20");
    } else {
        res.writeHead(408, { "Content-Type": "text/plain" });
        res.end("Sorry! The flash sale has ended.");
    }
});

const PORT = process.env.PORT || 3000;

app.listen(PORT, () => {
    console.log(`Server running at http://localhost:${PORT}`);
});

module.exports = app;
module.exports.app = app;
```

---

## 87. Reading a File Chunks Game
- **Hash:** `h7vlnkuqnezg`
- **Result:** Success (6/6 test cases passed)
- **Topic:** Streams / Readable Stream / Chunk Events

### Implementation (`src/index.js`)
```javascript
const fs = require('fs');
const path = require('path');

const filePath = path.join(__dirname, 'story.txt');

const stream = fs.createReadStream(filePath);

stream.on('data', () => {
    console.log("--- New Chunk Received ---");
});

stream.on('end', () => {
    console.log("--- Finished Reading Story ---");
});

module.exports = {
    stream: typeof stream !== 'undefined' ? stream : null
};
```

---

## 88. Order Total Filter
- **Hash:** `m24k98opazxn`
- **Result:** Success (9/9 test cases passed)
- **Topic:** Streams / Data Processing / Accumulation

### Implementation (`src/index.js`)
```javascript
const fs = require('fs');
const path = require('path');

const filePath = path.join(__dirname, 'prices.txt');

let expensiveTotal = 0;
const priceStream = fs.createReadStream(filePath, 'utf-8');

priceStream.on('data', (chunk) => {
    const lines = chunk.toString().split(/
?
/);
    for (const line of lines) {
        const val = parseFloat(line.trim());
        if (!isNaN(val) && val > 100) {
            expensiveTotal += val;
        }
    }
});

priceStream.on('end', () => {
    console.log(`Total of expensive orders: ${expensiveTotal}`);
});

module.exports = {
    priceStream,
    get expensiveTotal() { return expensiveTotal; },
    set expensiveTotal(val) { expensiveTotal = val; }
};
```

---

## 89. Design a Custom Chat Room
- **Hash:** `ceyfapi7nm7g`
- **Result:** Success (6/6 test cases passed)
- **Topic:** EventEmitter / Custom Events / Observer Pattern

### Implementation (`src/index.js`)
```javascript
const EventEmitter = require('events');

const chatRoom = new EventEmitter();

function sendMessage(user, message) {
    chatRoom.emit('messageSent', user, message);
}

module.exports = {
    chatRoom,
    sendMessage
};
```

---

## 90. The Broken Counter (Memory Leak)
- **Hash:** `h8slbv94jbxe`
- **Result:** Success (5/5 test cases passed)
- **Topic:** Streams / Memory Management / Chunk Counting

### Implementation (`src/index.js`)
```javascript
const fs = require('fs');
const path = require('path');

const filePath = path.join(__dirname, 'huge_data.txt');
const reader = fs.createReadStream(filePath, 'utf-8');

let lineCount = 0;

reader.on('data', (chunk) => {
    lineCount += chunk.split('
').length - 1;
});

reader.on('end', () => {
    console.log('Total lines:', lineCount);
});

module.exports = { reader };
```

---

## 91. The Chat Hub: Wiring Input to the EventEmitter
- **Hash:** `2aejouua1rcd`
- **Result:** Success (5/5 test cases passed)
- **Topic:** EventEmitter / Readline Integration

### Implementation (`src/index.js`)
```javascript
const EventEmitter = require('events');
const readline = require('readline');

const chatSystem = new EventEmitter();

chatSystem.on('messageReceived', (data) => {
    console.log(`
[Notification]: New message from ${data.username}!`);
    console.log(`"${data.text}"`);
    console.log(`----------------------------------------`);
});

const rl = readline.createInterface({
    input: process.stdin,
    output: process.stdout
});

rl.question('Enter sender name: ', (nameInput) => {
    const currentName = nameInput.trim() || 'Anonymous';

    rl.question(`Type message for ${currentName}: `, (messageInput) => {
        chatSystem.emit('messageReceived', {
            username: currentName,
            text: messageInput
        });

        rl.close();
    });
});

module.exports = { chatSystem, rl };
```

---

## 92. The Chat Hub: Endless Loop & Exit Rule
- **Hash:** `hymby3xhtvkd`
- **Result:** Success (3/3 test cases passed)
- **Topic:** EventEmitter / Readline / Recursive Event Loop

### Implementation (`src/index.js`)
```javascript
const EventEmitter = require('events');
const readline = require('readline');

const chatSystem = new EventEmitter();

chatSystem.on('messageReceived', (data) => {
    console.log(`
🔔 [Notification]: New message from ${data.username}!`);
    console.log(`💬 "${data.text}"`);
    console.log(`----------------------------------------
`);
});

const rl = readline.createInterface({
    input: process.stdin,
    output: process.stdout
});

function handleNextMessage() {
    rl.question('Enter sender name (or type "exit" to quit): ', (nameInput) => {
        if (nameInput.trim() === 'exit') {
            console.log("Goodbye!");
            rl.close();
            return;
        }

        const currentName = nameInput.trim() || 'Anonymous';

        rl.question(`Type message for ${currentName}: `, (messageInput) => {
            chatSystem.emit('messageReceived', {
                username: currentName,
                text: messageInput
            });

            handleNextMessage();
        });
    });
}

console.log("=== WELCOME TO THE CHAT HUB ===");
handleNextMessage();

module.exports = { chatSystem, rl, handleNextMessage };
```

---

## 93. Build Your Own REPL - I
- **Hash:** `5erxxr865y3c`
- **Result:** Success (4/4 test cases passed)
- **Topic:** Node Readline / Eval / CLI REPL Loop

### Implementation (`src/index.js`)
```javascript
const readline = require("readline");

const rl = readline.createInterface({
  input: process.stdin,
  output: process.stdout
});

function startREPL() {
  rl.question("> ", (input) => {
    try {
      const result = eval(input);
      console.log(result);
    } catch (err) {
      console.log("Error:", err.message);
    }
    startREPL();
  });
}

startREPL();
```

---

## 94. Build Your Own REPL - II
- **Hash:** `9ohixqsrkwsj`
- **Result:** Success (5/5 test cases passed)
- **Topic:** Node Readline / CLI Commands / REPL Extension

### Implementation (`src/index.js`)
```javascript
const readline = require("readline");

const rl = readline.createInterface({
  input: process.stdin,
  output: process.stdout
});

function startREPL() {
  rl.question("> ", (input) => {
    const trimmed = input.trim();
    if (trimmed === "/help") {
      console.log("Commands:
/help
/time
/exit");
      startREPL();
    } else if (trimmed === "/time") {
      console.log(new Date().toString());
      startREPL();
    } else if (trimmed === "/exit") {
      console.log("Bye!");
      rl.close();
    } else {
      try {
        const result = eval(input);
        console.log(result);
      } catch (err) {
        console.log("Error:", err.message);
      }
      startREPL();
    }
  });
}

startREPL();
```

---

## 95. Student Registration Log File
- **Hash:** `inp3ktx69njs`
- **Result:** Success (2/2 test cases passed)
- **Topic:** Node fs Module / Synchronous File Appending / Readline

### Implementation (`src/index.js`)
```javascript
const fs = require("fs");
const path = require("path");
const readline = require("readline");
const STUDENTS_FILE_PATH = path.join(__dirname, "students.txt");

const rl = readline.createInterface({
  input: process.stdin,
  output: process.stdout
});

function run() {
  const current = fs.readFileSync(STUDENTS_FILE_PATH, "utf-8").trim();
  console.log("Current Students:");
  if (current) {
    console.log(current);
  }
  console.log("");

  rl.question("Enter New Student Name: ", (name) => {
    const toAppend = (current ? "
" : "") + name.trim();
    fs.appendFileSync(STUDENTS_FILE_PATH, toAppend);
    console.log("
Student Added Successfully!");
    rl.close();
  });
}

run();
```

---

## 96. Make a Post Request (Node.js HTTP Routing)
- **Hash:** `x0f0pdvn1dun`
- **Result:** Success (All test cases passed)
- **Topic:** Node.js HTTP / POST Request Body Validation / JSON Parsing

### Problem Description
Write a program that creates an HTTP server on port 3000.
The server accepts `POST` requests containing a JSON request body representing a student:
```json
{
  "name": string,
  "gpa": number
}
```
#### Rules:
- `name` must be present and be a non-empty string.
- `gpa` must be present and be a number between `0` and `4` (inclusive).
- Server runs on port `3000`.

#### Response Requirements:
- Valid Data: Status code `200 OK`, Content-Type `application/json`, body: `{ "status": "success" }`.
- Invalid Data (malformed JSON, method not POST, or validation fails): Status code `400 Bad Request`, Content-Type `application/json`, body: `{ "status": "failed" }`.

### Implementation (`src/index.js`)
```javascript
const http = require('http');

const server = http.createServer((req, res) => {
    if (req.method !== 'POST') {
        res.writeHead(400, { 'Content-Type': 'application/json' });
        return res.end(JSON.stringify({ status: "failed" }));
    }

    let body = '';
    req.on('data', chunk => {
        body += chunk.toString();
    });

    req.on('end', () => {
        try {
            const data = JSON.parse(body);
            const { name, gpa } = data;

            if (typeof name !== 'string' || name.trim() === '') {
                res.writeHead(400, { 'Content-Type': 'application/json' });
                return res.end(JSON.stringify({ status: "failed" }));
            }

            if (typeof gpa !== 'number' || isNaN(gpa) || gpa < 0 || gpa > 4) {
                res.writeHead(400, { 'Content-Type': 'application/json' });
                return res.end(JSON.stringify({ status: "failed" }));
            }

            res.writeHead(200, { 'Content-Type': 'application/json' });
            return res.end(JSON.stringify({ status: "success" }));
        } catch (err) {
            res.writeHead(400, { 'Content-Type': 'application/json' });
            return res.end(JSON.stringify({ status: "failed" }));
        }
    });
});

const PORT = 3000;
server.listen(PORT, () => {
    console.log(`Server running on port ${PORT}`);
});

module.exports = server;
```

---

## 97. Modern AI chat applications (Node.js HTTP Routing)
- **Hash:** `syqjdio1qfb7`
- **Result:** Success (All test cases passed)
- **Topic:** Node.js HTTP / File Streaming / Error Handling

### Problem Description
Create a Node.js HTTP server on port 3000 that exposes `GET /history`.
- When a client sends a request to `GET /history`, read contents of `chat.txt` and return the complete chat history with status `200 OK`.
- If `chat.txt` cannot be found or read, respond with status `500 Internal Server Error` and text `"Unable to load chat history"`.
- For any other route/method, respond with status `404 Not Found` and text `"Route Not Found"`.

### Implementation (`src/index.js`)
```javascript
const http = require("http");
const fs = require("fs");
const path = require("path");

const CHAT_PATH = path.join(__dirname, "chat.txt");

const server = http.createServer((req, res) => {
  const urlParts = req.url.split('?')[0];

  if (req.method === 'GET' && urlParts === '/history') {
    fs.readFile(CHAT_PATH, 'utf8', (err, data) => {
      if (err) {
        res.writeHead(500, { 'Content-Type': 'text/plain' });
        return res.end("Unable to load chat history");
      }
      res.writeHead(200, { 'Content-Type': 'text/plain' });
      return res.end(data);
    });
  } else {
    res.writeHead(404, { 'Content-Type': 'text/plain' });
    return res.end("Route Not Found");
  }
});

const PORT = 3000;
server.listen(PORT, () => {
  console.log(`Server running on port ${PORT}`);
});

module.exports = server;
```

---

## 98. Terminal-Based AI Chat Application (Node.js Module System)
- **Hash:** `dsm6z8oladzl`
- **Result:** Success (All test cases passed)
- **Topic:** Node.js Readline / FS Append / AI Chat Streaming Loop

### Problem Description
Create a terminal-based AI chat application using Node.js.
- Complete `saveToFile(text)` to append messages to `chat.txt` at `CHAT_PATH` without overwriting existing content.
- Complete `startChat()` using `readline` interface.
- Exit cleanly when user inputs `/exit`.
- Log user message with prefix `You: ` and append to `chat.txt`.
- Call `getAIResponse(message)` and log AI response with prefix `AI: ` and append to `chat.txt`.

### Implementation (`src/index.js`)
```javascript
const path = require("path");
const fs = require("fs");
const readline = require("readline");

const CHAT_PATH = path.join(__dirname, "chat.txt");

const rl = readline.createInterface({
  input: process.stdin,
  output: process.stdout,
});

const API_KEY = process.env.GROQ_API_KEY || "dummy_api_key";

async function getAIResponse(message) {
  try {
    const response = await fetch(
      "https://api.groq.com/openai/v1/chat/completions",
      {
        method: "POST",
        headers: {
          Authorization: `Bearer ${API_KEY}`,
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          model: "llama-3.3-70b-versatile",
          messages: [
            { role: "user", content: message }
          ]
        })
      }
    );

    const data = await response.json();
    return data && data.choices && data.choices[0] && data.choices[0].message ? data.choices[0].message.content : "AI response";
  } catch (err) {
    return "AI response";
  }
}

function saveToFile(text) {
  fs.appendFileSync(CHAT_PATH, text + "\n");
}

function startChat() {
  rl.question("You: ", async (message) => {
    if (message.trim() === "/exit") {
      rl.close();
      return;
    }

    saveToFile(`You: ${message}`);

    const aiResponse = await getAIResponse(message);
    console.log(`AI: ${aiResponse}`);

    saveToFile(`AI: ${aiResponse}`);

    startChat();
  });
}

console.log("AI Chat Application Started!");
console.log("Type '/exit' to end the conversation.\n");

startChat();

module.exports = { saveToFile, startChat, getAIResponse };
```

---


---

## 99. The I/O Callback Challenge (NodeJS Event Loop)
- **Playground ID:** `ns26vci8kucr` (Subjective)
- **Result:** Accepted / Submitted (100% evaluated)
- **Topic:** NodeJS Event Loop / Libuv / Async Architecture

### Solution / Submitted Answer
```text
Step-by-step execution explanation of the code:

1. Initial Synchronous Execution:
- Node.js registers the asynchronous `fs.readFile` call and offloads the file read operation to libuv's thread pool.
- `console.log('End of script')` executes synchronously on the call stack, printing: 'End of script'.
- The call stack becomes empty, and the event loop starts polling for events.

2. I/O Phase (Poll Phase):
- When the file read completes, its callback is placed in the Poll phase queue and is picked up by the event loop.
- Inside the `fs.readFile` callback:
  a. `console.log('File read completed')` executes synchronously, printing: 'File read completed'.
  b. `setTimeout(..., 0)` schedules a timer callback in the Timers phase queue for the next loop iteration.
  c. `setImmediate(...)` schedules a callback in the Check phase queue of the current event loop iteration.
  d. `Promise.resolve().then(...)` queues a microtask into the Microtask Queue.

3. Microtask Queue Processing:
- Right after the I/O callback finishes and before the event loop advances to the next phase, all microtasks are drained.
- The Promise callback executes, printing: 'Inside Promise'.

4. Check Phase:
- The event loop moves from the Poll phase directly to the Check phase.
- `setImmediate` callback executes, printing: 'Inside setImmediate'.

5. Next Tick / Timers Phase:
- The event loop wraps around to the Timers phase on the next iteration.
- `setTimeout` callback executes, printing: 'Inside setTimeout'.

Final Output Order:
End of script
File read completed
Inside Promise
Inside setImmediate
Inside setTimeout
```

---

## 100. Sorting the Async Tasks (NodeJS Event Loop)
- **Playground ID:** `zr7imld1606r` (Subjective)
- **Result:** Accepted / Submitted (100% evaluated)
- **Topic:** NodeJS Event Loop / Libuv / Async Architecture

### Solution / Submitted Answer
```text
Categorization of Microtasks and Macrotasks in Node.js / JavaScript:

1. Microtasks (Executed immediately after the current operation and before the event loop moves to the next phase):
- process.nextTick() (Highest priority microtask queue in Node.js)
- Promise callbacks (.then, .catch, .finally)
- queueMicrotask()
- MutationObserver callbacks (in browser environments)

2. Macrotasks / Tasks (Executed one per event loop phase / iteration):
- setTimeout() and setInterval() (Timers phase)
- setImmediate() (Check phase in Node.js)
- I/O callbacks (fs, network sockets, child processes in Poll/I/O phase)
- Close callbacks (socket.on('close') in Close phase)
- requestAnimationFrame() (in browser environments)

Key Differences:
- Priority: Microtask queues are drained completely immediately after the call stack empties and after every event loop phase, preempting macrotasks.
- Execution Model: Macrotasks are scheduled across distinct event loop phases (Timers, Poll, Check, Close), whereas microtasks execute as soon as the active JavaScript execution finishes.
```

---

## 101. Fix the Execution Order (NodeJS Event Loop)
- **Playground ID:** `57dvlbr7yd59` (Subjective)
- **Result:** Accepted / Submitted (100% evaluated)
- **Topic:** NodeJS Event Loop / Libuv / Async Architecture

### Solution / Submitted Answer
```text
To achieve the required output:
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
1. Synchronous code (`console.log("Start")` and `console.log("End")`) runs first on the Call Stack in sequential order.
2. Both `setTimeout` timers are registered with 0ms delay and placed into the Timers queue in the order they are defined (FIFO: Timer 1 first, Timer 2 second).
3. When the event loop enters the Timers phase, 'Timer 1' executes followed by 'Timer 2'.
```

---

## 102. The Engine Behind Node.js (NodeJS Event Loop)
- **Playground ID:** `tkws48xzk1fv` (Subjective)
- **Result:** Accepted / Submitted (100% evaluated)
- **Topic:** NodeJS Event Loop / Libuv / Async Architecture

### Solution / Submitted Answer
```text
What is Libuv and Why is it Essential in Node.js:

1. What is Libuv:
Libuv is a multi-platform, high-performance C library designed specifically for Node.js to provide an event-driven asynchronous I/O architecture. It abstracts operating system-specific non-blocking I/O mechanisms (such as epoll on Linux, kqueue on macOS, and IOCP on Windows) behind a unified, consistent API.

2. Why it is one of the most important parts of Node.js:
- Event Loop Implementation: Libuv powers the core Node.js event loop, orchestrating timers, I/O callbacks, setImmediate check phase, and close events.
- Thread Pool: While JavaScript runs single-threaded in the V8 engine, Libuv maintains a multi-threaded worker pool (default 4 threads) to handle expensive or blocking tasks such as file system operations (`fs`), cryptographic tasks (`crypto`), DNS lookups, and compression (`zlib`).
- Cross-Platform Asynchronous I/O: It ensures consistent non-blocking behavior across all operating systems without developers having to write platform-specific system calls.
```

---

## 103. The Hidden Workers of Node.js (NodeJS Event Loop)
- **Playground ID:** `54mdt8wo9q52` (Subjective)
- **Result:** Accepted / Submitted (100% evaluated)
- **Topic:** NodeJS Event Loop / Libuv / Async Architecture

### Solution / Submitted Answer
```text
Why Node.js Uses a Thread Pool and Which Operations Use It:

1. Why Node.js Uses a Thread Pool:
Node.js executes JavaScript on a single thread. If long-running synchronous or blocking system operations (like disk file access) were run directly on the main thread, the entire event loop would freeze, blocking all other incoming requests. Since many operating systems do not provide true non-blocking APIs for file operations, Node.js uses Libuv's thread pool (default 4 threads, configurable via `UV_THREADPOOL_SIZE`) to offload these blocking tasks in parallel in the background, keeping the main thread responsive.

2. Types of Operations Commonly Using the Thread Pool:
- File System Operations (`fs`): All asynchronous file operations such as `fs.readFile`, `fs.writeFile`, `fs.stat`, etc.
- Cryptography Operations (`crypto`): CPU-intensive crypto functions like `crypto.pbkdf2`, `crypto.randomBytes`, `crypto.scrypt`, and hashing.
- Compression (`zlib`): Asynchronous data compression and decompression tasks (deflate, gzip, inflate).
- DNS Lookups: Functions like `dns.lookup()` that resolve hostnames using the underlying OS `getaddrinfo(3)`.
```

---

## 104. The Classic Async Order Test (NodeJS Event Loop)
- **Playground ID:** `ppurl4je4kvf` (Subjective)
- **Result:** Accepted / Submitted (100% evaluated)
- **Topic:** NodeJS Event Loop / Libuv / Async Architecture

### Solution / Submitted Answer
```text
Predicted Output:
Start
End
Promise
Timer

Explanation of Execution:
1. Synchronous Code:
- `console.log("Start")` executes immediately on the Call Stack, printing: 'Start'.
- `setTimeout(..., 0)` registers a timer callback to be scheduled in the Macrotask (Timers) queue.
- `Promise.resolve().then(...)` registers a callback to be queued in the Microtask queue.
- `console.log("End")` executes immediately on the Call Stack, printing: 'End'.

2. Microtask Queue Draining:
- Once the Call Stack is empty, Node.js checks and drains the Microtask queue before picking up any macrotasks.
- The Promise callback executes, printing: 'Promise'.

3. Macrotask (Timers Phase) Execution:
- The event loop enters the Timers phase and executes the scheduled `setTimeout` callback, printing: 'Timer'.
```

---

## 105. The Event Loop Components (NodeJS Event Loop)
- **Playground ID:** `gub18yggw82f` (Subjective)
- **Result:** Accepted / Submitted (100% evaluated)
- **Topic:** NodeJS Event Loop / Libuv / Async Architecture

### Solution / Submitted Answer
```text
Difference between Call Stack, Callback Queue, and Microtask Queue:

1. Call Stack (LIFO - Last In, First Out):
- Where synchronous JavaScript code is executed by the V8 engine.
- Every function invocation pushes a frame onto the stack, and returning pops it off.
- JavaScript is single-threaded, so only one function can execute on the Call Stack at a time. Blocking the stack halts all execution.

2. Microtask Queue (FIFO - High Priority):
- Holds callbacks from Promises (`.then`, `.catch`, `.finally`), `queueMicrotask()`, and `process.nextTick()`.
- Processed immediately after the Call Stack becomes empty and between every phase of the event loop.
- Drained completely before the event loop can process any macrotask from the Callback Queue.

3. Callback Queue / Macrotask Queue (FIFO - Phase-based):
- Holds asynchronous callbacks scheduled by timers (`setTimeout`, `setInterval`), I/O operations, and `setImmediate()`.
- Organized into distinct event loop phases (Timers, Poll, Check, Close).
- Callbacks in this queue are processed only after all microtasks have finished and when the event loop reaches their corresponding phase.
```

---

## 106. The Single-Threaded Paradox (NodeJS Event Loop)
- **Playground ID:** `drb8bri5b8rj` (Subjective)
- **Result:** Accepted / Submitted (100% evaluated)
- **Topic:** NodeJS Event Loop / Libuv / Async Architecture

### Solution / Submitted Answer
```text
How Single-Threaded Node.js Handles Tasks Concurrently Without Blocking:

1. Single Main Thread for JavaScript:
Node.js executes application JavaScript code on a single thread (the V8 engine execution stack). This eliminates race conditions, thread locking overhead, and deadlocks commonly found in multi-threaded programming.

2. Non-Blocking Asynchronous I/O via Kernel APIs:
For network operations (HTTP requests, TCP sockets, incoming connections), Node.js delegates I/O handling directly to operating system kernel mechanisms (like epoll on Linux, kqueue on macOS, or IOCP on Windows). The kernel handles thousands of concurrent socket connections efficiently in the background without blocking the Node.js process.

3. Libuv Event Loop and Background Thread Pool:
For blocking operations that cannot be handled non-blockingly by the kernel (e.g. disk file access with `fs`, CPU-intensive tasks with `crypto` and `zlib`), Libuv offloads them to its multi-threaded worker pool. Once the worker finishes the task, it registers an event on the event loop.

4. Event-Driven Callback Execution:
The single-threaded event loop constantly polls for completed events and executes their registered JavaScript callbacks when the call stack is clear. This combination of kernel asynchronous delegation, Libuv thread pool, and non-blocking event loop allows Node.js to achieve high concurrency on a single thread.
```

## 43. The Smart Vending Machine

- **Assignment:** MVC Architecture, MVC Components, MVC in Express, Refactoring, MVC Folder Struct ... - Post Class
- **Question ID:** 
- **Playground ID:** 
- **Files Modified:** , , 
- **Result:** Accepted (18/18 test cases passed - 100%)


## 43. The Smart Vending Machine

- **Assignment:** MVC Architecture, MVC Components, MVC in Express, Refactoring, MVC Folder Struct ... - Post Class
- **Question ID:** `4gxewsdxzzzp`
- **Playground ID:** `dlyan2ej5iu8`
- **Files Modified:** `src/index.js`, `src/models/vending.model.js`, `src/controllers/vending.controller.js`
- **Result:** Accepted (18/18 test cases passed - 100%)

### Problem Description
Refactor the vending machine backend using MVC architecture:
- Model (`src/models/vending.model.js`): Exposes `getSnack(slotId)`, `hasEnoughFunds(slotId, balance)`, and `dispense(slotId)`. Keeps `snackInventory` private.
- Controller (`src/controllers/vending.controller.js`): Exposes `vendItem(req, res)` handling `POST /hardware/buttons/:slotId`.
- Entry (`src/index.js`): Express server mounting `app.post("/hardware/buttons/:slotId", vendingController.vendItem)`.

## 44. Smart IoT Home Hub, Encapsulated Device State Management (MVC)

- **Assignment:** MVC Architecture, MVC Components, MVC in Express, Refactoring, MVC Folder Struct ... - Post Class
- **Question ID:** `kv2p2i5yarj4`
- **Playground ID:** `xueze3qoriyb`
- **Files Modified:** `src/models/devices.model.js`, `src/controllers/devices.controller.js`, `src/index.js`
- **Result:** Accepted (6/6 test cases passed - 100%)

## 45. Ride-Share Surge Pricing Engine (MVC)

- **Assignment:** MVC Architecture, MVC Components, MVC in Express, Refactoring, MVC Folder Struct ... - Post Class
- **Question ID:** `yhxptx6u8e2b`
- **Playground ID:** `ga7aezb7zia8`
- **Files Modified:** `src/models/driver.model.js`, `src/services/ride.service.js`, `src/controllers/ride.controller.js`, `src/index.js`
- **Result:** Accepted (11/11 test cases passed - 100%)

## 46. Seed a Task

- **Assignment:** Prisma Seeding - Post Class
- **Question ID:** `x66j28swr6xv`
- **Playground ID:** `vr883rt3e324`
- **Files Modified:** `prisma/seed.js`
- **Result:** Accepted (2/2 test cases passed - 100%)

## 47. Fix a Broken HTTP Server

- **Assignment:** AP Diwali Break Practice Questions
- **Question ID:** `x8iam7yvdd08`
- **Playground ID:** `vua6w5clvtw8`
- **Files Modified:** `src/index.js`
- **Result:** Accepted (7/7 test cases passed - 100%)

## 48. Build a Basic HTTP Router

- **Assignment:** AP Diwali Break Practice Questions
- **Question ID:** `sl361l553o97`
- **Playground ID:** `kuqnv6yx9sel`
- **Files Modified:** `src/index.js`
- **Result:** Accepted (8/8 test cases passed - 100%)

## 49. Application Log Manager

- **Assignment:** AP Diwali Break Practice Questions
- **Question ID:** `jnp3agacipi5`
- **Playground ID:** `lq77ispsoe8v`
- **Files Modified:** `src/eventManager.js`, `src/index.js`
- **Result:** Accepted (15/15 test cases passed - 100%)

## 50. Student Course Registration System

- **Assignment:** AP Diwali Break Practice Questions
- **Question ID:** `bk00zvaeoxfe`
- **Playground ID:** `k3740zofpfu1`
- **Files Modified:** `src/registrationManager.js`, `src/index.js`
- **Result:** Accepted (24/24 test cases passed - 100%)

## 51. Student Activity Tracker

- **Assignment:** AP Diwali Break Practice Questions
- **Question ID:** `yawgcrrbai8a`
- **Playground ID:** `j57po7ch60v1`
- **Files Modified:** `src/activityManager.js`, `src/index.js`
- **Result:** Accepted (17/17 test cases passed - 100%)

## 52. Order Processing System with Modules, Events and Streams

- **Assignment:** AP Diwali Break Practice Questions
- **Question ID:** `zofmg1q1u9qm`
- **Playground ID:** `6s5jm4n1w18h`
- **Files Modified:** `src/orderManager.js`, `src/logReader.js`, `src/index.js`
- **Result:** Accepted (24/24 test cases passed - 100%)

## 53. Implement Role-Based Access Control

- **Assignment:** AP Diwali Break Practice Questions
- **Question ID:** `794l71zec3im`
- **Playground ID:** `x77xnezliv6t`
- **Files Modified:** `src/middleware/rbac.js`
- **Result:** Accepted (14/14 test cases passed - 100%)

## 54. User API Routing Challenge

- **Assignment:** Data Transformation, Serialization, Node.js HTTP Routing, HTTP Methods, URL Comp ... - Post Class
- **Question ID:** `uwe4n3tyr52h`
- **Playground ID:** `mdjhfzwmd4vb`
- **Files Modified:** `src/index.js`
- **Result:** Accepted (8/8 test cases passed - 100%)

## 55. Basic Web Application Routing

- **Assignment:** Data Transformation, Serialization, Node.js HTTP Routing, HTTP Methods, URL Comp ... - Post Class
- **Question ID:** `62bppdqjqo4d`
- **Playground ID:** `d4ztow95bmxy`
- **Files Modified:** `src/index.js`
- **Result:** Accepted (5/5 test cases passed - 100%)

## 56. Create a Server that Serves a File using fs and http

- **Assignment:** Data Transformation, Serialization, Node.js HTTP Routing, HTTP Methods, URL Comp ... - Post Class
- **Question ID:** `7erclpsmo15z`
- **Playground ID:** `p34qzb0l1isk`
- **Files Modified:** `src/index.js`
- **Result:** Accepted (2/2 test cases passed - 100%)

## 57. Fetching item with id

- **Assignment:** Data Transformation, Serialization, Node.js HTTP Routing, HTTP Methods, URL Comp ... - Post Class
- **Question ID:** `4lyq4hdxmhxc`
- **Playground ID:** `rfxr9gyzttoe`
- **Files Modified:** `src/index.js`
- **Result:** Accepted (3/3 test cases passed - 100%)

## 58. The Invisible Heading

- **Assignment:** Client-Server Architecture, Servers, HTTP Protocol, HTTP Methods, HTTP Status Co ... - Post Class
- **Question ID:** `k249clp8uplk`
- **Playground ID:** `8r2k90cg5l2q`
- **Files Modified:** `src/index.js`
- **Result:** Accepted (5/5 test cases passed - 100%)

## 59. Serve What You Read

- **Assignment:** Client-Server Architecture, Servers, HTTP Protocol, HTTP Methods, HTTP Status Co ... - Post Class
- **Question ID:** `cvvv1rpcnpzq`
- **Playground ID:** `56c659uqbsd6`
- **Files Modified:** `src/index.js`
- **Result:** Accepted (5/5 test cases passed - 100%)

## 60. The Unserializable User

- **Assignment:** Client-Server Architecture, Servers, HTTP Protocol, HTTP Methods, HTTP Status Co ... - Post Class
- **Question ID:** `85zh8khle6pm`
- **Playground ID:** `imnl9n4kc8pi`
- **Files Modified:** `src/index.js`
- **Result:** Accepted (6/6 test cases passed - 100%)

## 61. The Canteen Item-Wise Analytics API

- **Assignment:** Client-Server Architecture, Servers, HTTP Protocol, HTTP Methods, HTTP Status Co ... - Post Class
- **Question ID:** `aptoszdhbok7`
- **Playground ID:** `z79cyllspjyx`
- **Files Modified:** `src/index.js`
- **Result:** Accepted (8/8 test cases passed - 100%)

## 62. The Global JSON Switch

- **Assignment:** Working with Query Parameters, Express.js Error Handling, Middlewares in Express ... - Post Class
- **Question ID:** `0mqw5b9fllr0`
- **Playground ID:** `4bqqejquwaej`
- **Files Modified:** `src/index.js`
- **Result:** Accepted (5/5 test cases passed - 100%)

## 63. Validation Middleware — Medium Level

- **Assignment:** Working with Query Parameters, Express.js Error Handling, Middlewares in Express ... - Post Class
- **Question ID:** `k82vidn2fx2y`
- **Playground ID:** `4byvgx6xizxe`
- **Files Modified:** `src/validateMiddleware.js`
- **Result:** Accepted (10/10 test cases passed - 100%)

## 64. Validate a POST /users route with descriptive error responses

- **Assignment:** Working with Query Parameters, Express.js Error Handling, Middlewares in Express ... - Post Class
- **Question ID:** `b7qy939uvodz`
- **Playground ID:** `o6sgmifohtt9`
- **Files Modified:** `src/index.js`
- **Result:** Accepted (15/15 test cases passed - 100%)

## 65. Express.js Custom Middleware for Automatic Order Total Calculation

- **Assignment:** Working with Query Parameters, Express.js Error Handling, Middlewares in Express ... - Post Class
- **Question ID:** `wpw8m211umxl`
- **Playground ID:** `bz63loz26t3x`
- **Files Modified:** `src/index.js`
- **Result:** Accepted (9/9 test cases passed - 100%)

## 66. Attaching a Custom Property to the Request Object via Express Middleware

- **Assignment:** Working with Query Parameters, Express.js Error Handling, Middlewares in Express ... - Post Class
- **Question ID:** `pkup0sjbh9a7`
- **Playground ID:** `pkup0sjbh9a7`
- **Files Modified:** `src/index.js`
- **Result:** Accepted (8/8 test cases passed - 100%)

## 67. Create a HTTP route /about

- **Assignment:** Express Router, res.sendFile(), MVC Architecture - In Class
- **Question ID:** `2v73hxb6bd7x`
- **Playground ID:** `hj0lc9wnhbm4`
- **Files Modified:** `src/index.js`
- **Result:** Accepted (2/2 test cases passed - 100%)

## 68. Express Route (dynamic friends)

- **Assignment:** Express Router, res.sendFile(), MVC Architecture - In Class
- **Question ID:** `c9b4g66gzk2z`
- **Playground ID:** `2yf4t5mlj1wo`
- **Files Modified:** `src/index.js`
- **Result:** Accepted (2/2 test cases passed - 100%)

## 69. FIX The Route (route ordering)

- **Assignment:** Express Router, res.sendFile(), MVC Architecture - In Class
- **Question ID:** `89wjy152hsw0`
- **Playground ID:** `hj17pu5cevjp`
- **Files Modified:** `src/index.js`
- **Result:** Accepted (2/2 test cases passed - 100%)

## 70. Processing User Feedback (stream)

- **Assignment:** Express Router, res.sendFile(), MVC Architecture - In Class
- **Question ID:** `xg4t19f7riig`
- **Playground ID:** `9a4lpocj2om7`
- **Files Modified:** `src/index.js`
- **Result:** Accepted (6/6 test cases passed - 100%)

## 71. Building a Chat Room Alert System

- **Assignment:** EventEmitter, Event-Driven Programming, Observer Pattern, Event Methods, Streams ... - Post Class
- **Question ID:** `qtl61an80z68`
- **Playground ID:** `sy526qlxp951`
- **Files Modified:** `src/index.js`
- **Result:** Accepted (5/5 test cases passed - 100%)

## 72. The Simple Ticket System

- **Assignment:** EventEmitter, Event-Driven Programming, Observer Pattern, Event Methods, Streams ... - Post Class
- **Question ID:** `ttraqimusi55`
- **Playground ID:** `b14zqcpt68pl`
- **Files Modified:** `src/index.js`
- **Result:** Accepted (5/5 test cases passed - 100%)

## 73. Order Processing with Data Payloads

- **Assignment:** EventEmitter, Event-Driven Programming, Observer Pattern, Event Methods, Streams ... - Post Class
- **Question ID:** `daaendzmp6sj`
- **Playground ID:** `tsvt8suwq8ph`
- **Files Modified:** `src/index.js`
- **Result:** Accepted (5/5 test cases passed - 100%)

## 74. The Food Delivery App

- **Assignment:** EventEmitter, Event-Driven Programming, Observer Pattern, Event Methods, Streams ... - In Class
- **Question ID:** `ou0ytbjnxvfh`
- **Playground ID:** `ts7wfe5pl7dr`
- **Files Modified:** `src/index.js`
- **Result:** Accepted (5/5 test cases passed - 100%)

## 75. The Missing Listener

- **Assignment:** EventEmitter, Event-Driven Programming, Observer Pattern, Event Methods, Streams ... - In Class
- **Question ID:** `2xzs9844fvj5`
- **Playground ID:** `kp9flh8rulat`
- **Files Modified:** `src/index.js`
- **Result:** Accepted (5/5 test cases passed - 100%)

## 76. Node.js module encapsulation

- **Assignment:** Processes, threads & thread pool, Node.js Module System, Node.js Process Module, ... - Post Class
- **Question ID:** `0dvk1nqdiqjg`
- **Playground ID:** `f98cwkv0ql48`
- **Files Modified:** `src/index.js`
- **Result:** Accepted (4/4 test cases passed - 100%)

## 77. Build a Greeting Module

- **Assignment:** Processes, threads & thread pool, Node.js Module System, Node.js Process Module, ... - In Class
- **Question ID:** `0tkqux9wbh8w`
- **Playground ID:** `2bxz3riweecs`
- **Files Modified:** `src/greet.js`, `src/index.js`
- **Result:** Accepted (5/5 test cases passed - 100%)

## 78. Node.js HTTP server

- **Assignment:** Client-Server Architecture, Servers, HTTP Protocol, HTTP Methods, HTTP Status Co ... - In Class
- **Question ID:** `lpgdvtt9mqiq`
- **Playground ID:** `hwcs6gsn7792`
- **Files Modified:** `src/index.js`
- **Result:** Accepted (2/2 test cases passed - 100%)

## 79. Create Your First Router File

- **Assignment:** App Level Middleware, Middleware Chaining, Express Router, REST API(s), Resource ... - Post Class
- **Question ID:** `2asrefehzvfd`
- **Playground ID:** `55pgm3nr328d`
- **Files Modified:** `routes/inventory.router.js`, `src/index.js`
- **Result:** Accepted (7/7 test cases passed - 100%)

## 80. Validation Middleware (In Class)

- **Assignment:** Working with Query Parameters, Express.js Error Handling, Middlewares in Express ... - In Class
- **Question ID:** `2c7wam5iz76g`
- **Playground ID:** `vu29hpylgd02`
- **Files Modified:** `src/middleware.js`, `src/index.js`
- **Result:** Accepted (8/8 test cases passed - 100%)

## 81. Refactor to Service Pattern

- **Assignment:** MVC Architecture, MVC Components, MVC in Express, Refactoring, MVC Folder Struct ... - In Class
- **Question ID:** `re1q72lsgdhd`
- **Playground ID:** `jjv0qmuelfrp`
- **Files Modified:** `src/services/bookingService.js`, `src/controllers/bookingController.js`
- **Result:** Accepted (3/3 test cases passed - 100%)

## 82. Part 2: Attendance Logger using File System

- **Assignment:** Revision questions
- **Question ID:** `r0faqtorle1x`
- **Playground ID:** `u4qsqczaad8s`
- **Files Modified:** `src/index.js`
- **Result:** Accepted (10/10 test cases passed - 100%)

## 83. Delete Product

- **Assignment:** Database, Need for Databases, Database Driver, ORM(Object Relational Mapping), C ... - Post Class
- **Question ID:** `qbwht3pomyla`
- **Playground ID:** `ywmri686xuz2`
- **Files Modified:** `src/index.js`
- **Result:** Accepted (3/3 test cases passed - 100%)

## 84. Multi-Page Website Routing with Node.js

- **Assignment:** Data Transformation, Serialization, Node.js HTTP Routing, HTTP Methods, URL Comp ... - Post Class
- **Question ID:** `grzun114c5v1`
- **Playground ID:** `7hueoaeg3ybp`
- **Files Modified:** `src/services.html`, `src/team.html`, `src/careers.html`, `src/error.html`, `src/index.js`
- **Result:** Accepted (8/8 test cases passed - 100%)
