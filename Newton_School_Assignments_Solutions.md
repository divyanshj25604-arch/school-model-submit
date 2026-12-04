# Newton School MongoDB Assignment Solutions & Questions Guide

Complete solution guide for **Newton School** assignments in **Data Engineering (MongoDB)**:
- **Subject 1:** Data Engineering Lab 1 - E (`1wqneet9et8v`) — **76/76 Solved (100% Completed)**
- **Subject 2:** Data Engineering - E (`b2dw0kdg00ss`) — **63/64 Solved (98.4%)**

---

## Table of Contents
1. [Subject: Data Engineering Lab 1 - E (`1wqneet9et8v`)](#1-subject-data-engineering-lab-1---e)
   - [Assignment 1: $lookup, MongoDB Aggregation Pipeline](#assignment-1-lookup-mongodb-aggregation-pipeline)
   - [Assignment 2: Referencing Documents & Aggregation](#assignment-2-referencing-documents--aggregation)
   - [Assignment 3: Embedded Documents & Array Queries](#assignment-3-embedded-documents--array-queries)
   - [Assignment 4: MongoDB CRUD Operations & Query Operators](#assignment-4-mongodb-crud-operations--query-operators)
   - [Assignment 5: Execution Plan, Find & Updates](#assignment-5-execution-plan-find--updates)
2. [Subject: Data Engineering - E (`b2dw0kdg00ss`)](#2-subject-data-engineering---e)

---

## 1. Subject: Data Engineering Lab 1 - E

### Assignment 1: $lookup, MongoDB Aggregation Pipeline

#### 1. Movies Rating Sorting Mongo DB
- **Task:** Filter movies belonging to genre `"Sci-Fi"`, sort primarily by `rating` in descending order, and secondarily by `release_year` in descending order. Exclude `_id` and project `title`, `rating`, `release_year`.
- **Solution:**
```javascript
db.movies.aggregate([
  {
    $match: {
      genre: "Sci-Fi"
    }
  },
  {
    $sort: {
      rating: -1,
      release_year: -1
    }
  },
  {
    $project: {
      _id: 0,
      title: 1,
      rating: 1,
      release_year: 1
    }
  }
]);
```

---

#### 2. Mongo DB Business sorting
- **Task:** Sort books collection by `copies_sold` in descending order, and secondarily by `title` in ascending order. Display `title`, `author`, `copies_sold`, hiding `_id`.
- **Solution:**
```javascript
db.books.aggregate([
  {
    $sort: {
      copies_sold: -1,
      title: 1
    }
  },
  {
    $project: {
      _id: 0,
      title: 1,
      author: 1,
      copies_sold: 1
    }
  }
]);
```

---

#### 3. Total revenue for category
- **Task:** Group products by `category`, calculate `totalRevenue` as sum of `quantity * price`, output `category` and `totalRevenue` (hide `_id`), and sort by `category` ascending.
- **Solution:**
```javascript
db.products.aggregate([
  {
    $group: {
      _id: "$category",
      totalRevenue: {
        $sum: { $multiply: ["$quantity", "$price"] }
      }
    }
  },
  {
    $project: {
      _id: 0,
      category: "$_id",
      totalRevenue: 1
    }
  },
  {
    $sort: {
      category: 1
    }
  }
]);
```

---

#### 4. Customers and their Orders
- **Task:** From orders collection, match only orders with `status: "Delivered"`, join with `customers` collection on customer ID, group by customer's `city`, calculate total delivered amount, and sort descending.
- **Solution:**
```javascript
db.orders.aggregate([
  {
    $match: {
      status: "Delivered"
    }
  },
  {
    $lookup: {
      from: "customers",
      localField: "customer_id",
      foreignField: "_id",
      as: "customer"
    }
  },
  {
    $unwind: "$customer"
  },
  {
    $group: {
      _id: "$customer.city",
      totalDeliveredAmount: { $sum: "$amount" }
    }
  },
  {
    $project: {
      _id: 0,
      city: "$_id",
      totalDeliveredAmount: 1
    }
  },
  {
    $sort: {
      totalDeliveredAmount: -1
    }
  }
]);
```

---

#### 5. University Student Grouping Mongo DB
- **Task:** Join `courses` with `students` where `student_id` matches `_id`. Output `course_name`, `student_name`, `email` without `_id`.
- **Solution:**
```javascript
db.courses.aggregate([
  {
    $lookup: {
      from: "students",
      localField: "student_id",
      foreignField: "_id",
      as: "student"
    }
  },
  {
    $unwind: "$student"
  },
  {
    $project: {
      _id: 0,
      course_name: 1,
      student_name: "$student.name",
      email: "$student.email"
    }
  }
]);
```

---

#### 6. Analysing order using Mongo Group
- **Task:** Group orders by `customer_id`, calculate `total_spent` by summing `price`, display `total_spent` and `customer_id`, and sort by `total_spent` descending.
- **Solution:**
```javascript
db.orders.aggregate([
  {
    $group: {
      _id: "$customer_id",
      total_spent: { $sum: "$price" }
    }
  },
  {
    $project: {
      _id: 0,
      total_spent: 1,
      customer_id: "$_id"
    }
  },
  {
    $sort: {
      total_spent: -1
    }
  }
]);
```

---

#### 7. Look Up Mongo stores
- **Task:** Lookup customer details for each order: show `book_title`, `price`, `customer_name`, and `email` without `_id`.
- **Solution:**
```javascript
db.orders.aggregate([
  {
    $lookup: {
      from: "customers",
      localField: "customer_id",
      foreignField: "_id",
      as: "customer"
    }
  },
  {
    $unwind: "$customer"
  },
  {
    $project: {
      _id: 0,
      book_title: 1,
      price: 1,
      customer_name: "$customer.name",
      email: "$customer.email"
    }
  }
]);
```

---

### Assignment 2: Referencing Documents & Aggregation

#### 8. Ecom Aggregation
- **Task:** Find total orders and revenue per month for 2025 where status is `"delivered"`. Sort ascending by month.
- **Solution:**
```javascript
db.orders.aggregate([
  {
    $match: {
      status: "delivered",
      $expr: { $eq: [{ $year: "$order_date" }, 2025] }
    }
  },
  {
    $project: {
      month: { $month: "$order_date" },
      order_total: {
        $sum: {
          $map: {
            input: "$items",
            as: "item",
            in: { $multiply: ["$$item.quantity", "$$item.price"] }
          }
        }
      }
    }
  },
  {
    $group: {
      _id: "$month",
      total_orders: { $sum: 1 },
      total_revenue: { $sum: "$order_total" }
    }
  },
  {
    $project: {
      _id: 0,
      month: "$_id",
      total_orders: 1,
      total_revenue: 1
    }
  },
  {
    $sort: { month: 1 }
  }
]);
```

---

#### 9. Users with Cities
- **Task:** Fetch all users along with the complete city information array (`city_info`) where they live.
- **Solution:**
```javascript
db.users.aggregate([
  {
    $lookup: {
      from: "cities",
      localField: "city_id",
      foreignField: "_id",
      as: "city_info"
    }
  }
]);
```

---

#### 10. Orders Sum
- **Task:** Calculate `totalAmountSpent`, `deliveredCount` (orders with status `"Delivered"`), and `maxOrderAmount` for each customer. Sort by customer name (`_id`).
- **Solution:**
```javascript
db.orders.aggregate([
  {
    $group: {
      _id: "$customer",
      totalAmountSpent: { $sum: "$amount" },
      deliveredCount: {
        $sum: {
          $cond: [{ $eq: ["$status", "Delivered"] }, 1, 0]
        }
      },
      maxOrderAmount: { $max: "$amount" }
    }
  },
  {
    $sort: { _id: 1 }
  }
]);
```

---

#### 11. Category Avg
- **Task:** Calculate the average price of products for each category. Show `category`, `averagePrice`, and sort by category name.
- **Solution:**
```javascript
db.products.aggregate([
  {
    $group: {
      _id: "$category",
      averagePrice: { $avg: "$price" }
    }
  },
  {
    $project: {
      _id: 0,
      category: "$_id",
      averagePrice: 1
    }
  },
  {
    $sort: { category: 1 }
  }
]);
```

---

#### 12. Books and Borrow
- **Task:** Add student "Luna Lovegood", insert two books ("Quidditch Through the Ages", "Fantastic Beasts"), let Luna borrow "Fantastic Beasts", decrement available copies by 1, and show students collection.
- **Solution:**
```javascript
db.students.insertOne({ name: "Luna Lovegood", house: "Ravenclaw", borrowed_books: [] });
db.books.insertMany([
  { title: "Quidditch Through the Ages", available_copies: 4 },
  { title: "Fantastic Beasts", available_copies: 3 }
]);
db.students.updateOne({ name: "Luna Lovegood" }, { $set: { borrowed_books: ["Fantastic Beasts"] } });
db.books.updateOne({ title: "Fantastic Beasts" }, { $inc: { available_copies: -1 } });
db.students.find();
```

---

### Assignment 3: Embedded Documents & Array Queries

#### 13. User Collection Embedded
- **Task:** Insert user "Ravi Sharma" with embedded `address` document, and show all users.
- **Solution:**
```javascript
db.users.insertOne({
  name: "Ravi Sharma",
  email: "ravi@example.com",
  address: {
    street: "12 MG Road",
    city: "Pune",
    zip: "411001"
  }
});
db.users.find();
```

---

#### 14. Doraemon Universe
- **Task:** Insert Doraemon character with embedded gadgets array, find characters with "Anywhere Door", and increase level of "Take-copter" by 1.
- **Solution:**
```javascript
db.characters.insertOne({
  name: "Doraemon",
  type: "Robot Cat",
  gadgets: [
    { gadget_name: "Take-copter", level: 5 },
    { gadget_name: "Anywhere Door", level: 4 }
  ]
});
db.characters.find({ "gadgets.gadget_name": "Anywhere Door" });
db.characters.updateOne(
  { "gadgets.gadget_name": "Take-copter" },
  { $inc: { "gadgets.$.level": 1 } }
);
```

---

#### 15. Hermione Granger HOGWARTS
- **Task:** Update the level of spell "Alohomora" to 5 for Hermione Granger in embedded `spells` array, and output collection.
- **Solution:**
```javascript
db.students.updateOne(
  { name: "Hermione Granger", "spells.spell_name": "Alohomora" },
  { $set: { "spells.$.level": 5 } }
);
db.students.find();
```

---

#### 16. Doremon Nobita Shizuka
- **Task:** Insert Doraemon, Nobita, and Shizuka. Find all Human characters, and count Robot Cat characters.
- **Solution:**
```javascript
db.characters.insertMany([
  { name: "Doraemon", type: "Robot Cat" },
  { name: "Nobita", type: "Human" },
  { name: "Shizuka", type: "Human" }
]);
db.characters.find({ type: "Human" });
db.characters.countDocuments({ type: "Robot Cat" });
```

---

### Assignment 4: MongoDB CRUD Operations & Query Operators

#### 17. Use $nor to Filter Employees
- **Task:** Find employees who are neither from "Sales" nor older than 25. Return only `name`, `age`, and `department`.
- **Solution:**
```javascript
db.employees.find(
  {
    $nor: [
      { department: "Sales" },
      { age: { $gt: 25 } }
    ]
  },
  {
    _id: 0,
    name: 1,
    age: 1,
    department: 1
  }
);
```

---

#### 18. Update Cricket Player Scores
- **Task:** Cap scores at 100 using `$min`, then fetch top 5 players sorted by score descending (display `name`, `team`, `score`).
- **Solution:**
```javascript
db.players.updateMany({}, { $min: { score: 100 } });
db.players.find({}, { _id: 0, name: 1, team: 1, score: 1 }).sort({ score: -1 }).limit(5);
```

---

#### 19. Find min and rename
- **Task:** Cap employee score at 60 using `$min`, rename `dept` field to `department`, and fetch `name`, `department`, `score` without `_id`.
- **Solution:**
```javascript
db.employees.updateMany({}, { $min: { score: 60 }, $rename: { dept: "department" } });
db.employees.find({}, { _id: 0, name: 1, department: 1, score: 1 });
```

---

#### 20. Update Employee Experience and Salary
- **Task:** Cap experience at 2 using `$min`, multiply salary by 1.1 using `$mul`, and fetch `name`, `experience`, `salary` without `_id`.
- **Solution:**
```javascript
db.employees.updateMany({}, { $min: { experience: 2 }, $mul: { salary: 1.1 } });
db.employees.find({}, { _id: 0, name: 1, experience: 1, salary: 1 });
```

---

#### 21. Update Phone in MongoDB
- **Task:** Update phone to `"9876543210"` for patient "Sunil" in "Cardiology", then query the updated document.
- **Solution:**
```javascript
db.patients.updateOne(
  { name: "Sunil", department: "Cardiology" },
  { $set: { "contact.phone": "9876543210" } }
);
db.patients.find({ name: "Sunil", department: "Cardiology" });
```

---

#### 22. Checking Field Existence and Age Conditions
- **Task:** Find users where `middleName` exists and `age` is a multiple of 5 (`$mod: [5, 0]`). Return `name`, `middleName`, `age` without `_id`.
- **Solution:**
```javascript
db.users.find(
  {
    middleName: { $exists: true },
    age: { $mod: [5, 0] }
  },
  {
    _id: 0,
    name: 1,
    middleName: 1,
    age: 1
  }
);
```

---

#### 23. Bulk Update Vehicle Availability
- **Task:** Update all cars from "Toyota" to set `isAvailable: true`, then retrieve all vehicles.
- **Solution:**
```javascript
db.vehicles.updateMany(
  { company: "Toyota" },
  { $set: { isAvailable: true } }
);
db.vehicles.find();
```

---

#### 24. Filter Users by Age and Tag Count
- **Task:** Find users with `age >= 30` and exactly 3 tags (`tags: { $size: 3 }`). Return `name`, `age`, `tags` without `_id`.
- **Solution:**
```javascript
db.users.find(
  {
    age: { $gte: 30 },
    tags: { $size: 3 }
  },
  {
    _id: 0,
    name: 1,
    age: 1,
    tags: 1
  }
);
```

---

### Assignment 5: Execution Plan, Find & Updates

#### 25. Mongo Query: Find
- **Task:** Retrieve all user records from `users` collection.
- **Solution:**
```javascript
db.users.find();
```

---

#### 26. New Products in the shopDB
- **Task:** Insert two new products into `products` with additional fields, display all products sorted by `name` ascending.
- **Solution:**
```javascript
db.products.insertMany([
  { name: "Wireless Mouse", price: 799, category: "Electronics", supplier: "GadgetMart" },
  { name: "Cotton T-shirt", price: 499, category: "Apparel", supplier: "FashionCo", inStock: true }
]);
db.products.find().sort({ name: 1 });
```

---

#### 27. Retrieve Eligible Students for Mentoring in universityDB
- **Task:** Find and return the first book where `genre` is `"Classic"` and `isAvailable: true`.
- **Solution:**
```javascript
db.books.findOne({ genre: "Classic", isAvailable: true });
```

---

#### 28. Remove a Transferred Student from Your Batch
- **Task:** Delete student "Martha Shrivastava" from `alan_turing_batch`.
- **Solution:**
```javascript
db.alan_turing_batch.deleteOne({ name: "Martha Shrivastava" });
```

---

#### 29. Weekly Meal Plan
- **Task:** Insert Monday's meal plan into `weekly_meals`, format with `.pretty()`.
- **Solution:**
```javascript
db.weekly_meals.insertOne({
  day: "Monday",
  breakfast: "Oatmeal with fruits",
  lunch: "Grilled chicken salad",
  dinner: "Vegetable soup",
  special_note: "Healthy start of the week"
});
db.weekly_meals.find().pretty();
```

---

#### 30. Fitness Log
- **Task:** Insert Wednesday's workout into `fitness_log`, then show records.
- **Solution:**
```javascript
db.fitness_log.insertOne({
  day: "Wednesday",
  exercise: "Leg workout",
  duration: 60,
  special_focus: "Leg day"
});
db.fitness_log.find();
```

---

#### 31. Outfits for week
- **Task:** Insert Tuesday outfit, update with accessories `"Watch"`, and retrieve all records.
- **Solution:**
```javascript
db.weekly_outfits.insertOne({
  day: "Tuesday",
  attire: "Kurta Pajama",
  footwear: "Kolhapuri sandals",
  special_about_today: "traditional day"
});

db.weekly_outfits.updateOne(
  { day: "Tuesday" },
  { $set: { accessories: "Watch" } }
);

db.weekly_outfits.find();
```

---

#### 32. Outfits Weekly
- **Task:** Insert batch outfits for Monday, Tuesday, Wednesday into `weekly_outfits`, and retrieve all records.
- **Solution:**
```javascript
db.weekly_outfits.insertMany([
  {
    day: "Monday",
    attire: "Jeans and T-shirt",
    footwear: "Sneakers"
  },
  {
    day: "Tuesday",
    attire: "Kurta Pajama",
    footwear: "Kolhapuri sandals",
    special_about_today: "traditional day"
  },
  {
    day: "Wednesday",
    attire: "Formal Shirt and Trousers",
    footwear: "Loafers"
  }
]);

db.weekly_outfits.find();
```

---

## 2. Subject: Data Engineering - E (`b2dw0kdg00ss`)

#### 1. Fix Mistaken Student Record
- **Task:** Update student "Riya" in Computer Science from year 3 to year 4, and query her record.
- **Solution:**
```javascript
var u = db.students.updateOne(
  { name: "Riya", year: 3, department: "Computer Science" },
  { $set: { year: 4 } }
);
db.students.find({ name: "Riya" });
```

---

#### 2. Add Availability Field to All Books
- **Task:** Update all documents in `books` collection to set `available: true`.
- **Solution:**
```javascript
db.books.updateMany({}, { $set: { available: true } });
```

---

#### 3. Add Today’s Dinner Menu to the Dining Hall Collection
- **Task:** Insert today's dinner menu for Pushpa Devi Dining Hall (`menu: "mexican bread and humus"`, `date: "today"`, `meal: "dinner"`), then display the collection. *(Note: single 'm' in "humus")*
- **Solution:**
```javascript
db.pushpa_devi_dining_hall.insertOne({
  meal: "dinner",
  date: "today",
  menu: "mexican bread and humus"
});
db.pushpa_devi_dining_hall.find();
```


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
