# Advanced Programming (AP) — Official End-Sem Syllabus & Study Plan

Based on `AP END SEM Syllabus.pdf`.

## Syllabus Checklist (14 Units)

1. **Backend & Node.js fundamentals**
   - Backend vs frontend
   - Client/server architecture
   - What a server actually is
   - Why backend is needed
   - Why Node.js
   - Node.js architecture
2. **Node.js modules, core APIs**
   - CommonJS: `require()`, `module.exports`
   - ES Modules
   - Built-in, custom, and third-party modules
   - `process`
   - `__dirname`, `__filename`
3. **Event emitter**
   - Observer pattern
   - `EventEmitter`: `on`, `once`, `emit`
   - Streams
   - `fs.createReadStream()`
4. **HTTP & web servers**
   - Why web servers exist
   - HTTP request/response
   - Headers, Status codes, HTTP methods
   - Content negotiation
   - Serialization/deserialization, JSON
   - Building a server with Node's `http` module
   - Ports and `listen()`
5. **Routing & HTTP concepts**
   - Routes, POST requests
   - Route parameters, Query parameters
   - URL
   - Idempotency
6. **Express.js**
   - Why Express, Creating an Express application
   - Static/dynamic routes, Route parameters, Query parameters
   - JSON responses, 404 handling
   - Middleware (Custom, Route-level/app-level, Error handling, `express.json()`, `express.urlencoded()`, Middleware chaining)
7. **REST API + application architecture**
   - Express Router
   - REST principles, Endpoint design, CRUD
   - Static files: `express.static()`, `sendFile()`
   - Express + filesystem
8. **MVC**
9. **Databases**
   - Why persistence is needed, Problems with filesystem storage, Race conditions, Searching large datasets
   - Relationships, Constraints/data rules, Database connections
   - PostgreSQL driver (`pg`), Single connection vs connection pool, Raw SQL
   - ORM, Driver vs ORM
   - Prisma: Models, Migrations, CRUD Operations, Prisma seeding, Relations in Prisma Schema
   - Prisma Query Operations: `where`, `some`, `every`, `none`, Comparison Operators, `include`, Pagination (`skip`, `take`), Sorting (`orderBy`)
10. **Authentication + Session Based Authentication**
    - What is Authentication? Why it exists, Factors of Authentication
    - Authentication Flow (Register, Login, Logout), HTTP is stateless
    - Sessions vs Tokens
    - Cookies (how they work, properties, setting & accessing)
    - Session-Based Authentication (what, session vs database, flow, expiry, hashing)
11. **Token Based Authentication**
    - `jwt`, Token-Based Authentication, Sessions vs Tokens
    - Password Hashing, Login & Registration Flow
    - JWT Deep Dive, Authentication Middleware, Common Pitfalls
    - Storing a token in cookies vs through headers, Expiry, refreshing token
12. **Authorization (RBAC)**
13. **OAuth2.0**
14. **Websockets: HTTP vs Polling, Socket API's**

---
*Tell me which unit you want to start with (e.g., **"Start Unit 1"**), and we will build clear notes + runnable examples inside `AP learn/`!*
