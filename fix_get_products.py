import os
import urllib.request, json, time

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

pgh = 'efjk7zm7un8d'
pg_url = f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/'
with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp:
    pg = json.load(resp)
    gl_id = pg.get('git_lab_project_id')
    gl_tok = pg.get('access_token')

code = """const express = require("express");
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
      // Handle duplicate entry error
      return res.status(400).json({ error: "Product name must be unique" });
    }
    console.error(err);
    return res.status(500).json({ error: "Failed to create product" });
  }
});

// Read all products
app.get("/products", async (req, res) => {
  try {
    const [rows] = await pool.query("SELECT * FROM products");
    return res.status(200).json(rows || []);
  } catch (err) {
    console.error(err);
    return res.status(500).json({ error: "Failed to fetch products" });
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
"""

commit_url = f"https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/commits"
payload = json.dumps({'branch': 'main', 'commit_message': 'Implement GET /products', 'actions': [{'action': 'update', 'file_path': 'src/index.js', 'content': code}]}).encode('utf-8')
req_c = urllib.request.Request(commit_url, data=payload, headers={'PRIVATE-TOKEN': gl_tok, 'Content-Type': 'application/json'}, method='POST')
with urllib.request.urlopen(req_c):
    print("Committed GET /products!")

patch_url = f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/?create_and_run_build=true"
req_p = urllib.request.Request(patch_url, data=b"{}", headers={'Authorization': f'Bearer {TOKEN}', 'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0'}, method='PATCH')
with urllib.request.urlopen(req_p):
    print("Triggered build for GET /products!")

