setup()from flask import Flask, render_template, request, redirect, url_for import sqlite3 
from datetime import datetime

app = Flask(__name__) DB = "velmurugan.db" if __name__ == "__main__": def connect():
    app.run(host="0.0.0.0", port=5000, debug=False)
return redirect(url_for("home"))
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con

def setup():
    con = connect()
    con.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT DEFAULT '',
            price REAL DEFAULT 0
        )
    """)
    con.execute("""
        CREATE TABLE IF NOT EXISTS bills (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_name TEXT,
            weight TEXT,
            amount REAL,
            created_at TEXT
        )
    """)
    count = con.execute("SELECT COUNT(*) FROM products").fetchone()[0]
    if count == 0:
        for i in range(30):
            con.execute(
                "INSERT INTO products (name, price) VALUES (?, ?)",
                ("", 0)
            )
    con.commit()
    con.close()

@app.route("/")
def home():
    con = connect()
    products = con.execute("SELECT * FROM products ORDER BY id").fetchall()
    con.close()
    return render_template("index.html", products=products)

@app.route("/save_product/<int:pid>", methods=["POST"])
def save_product(pid):
    name = request.form.get("name", "").strip()
    con = connect()
    con.execute("UPDATE products SET name=? WHERE id=?", (name, pid))
    con.commit()
    con.close()
    return redirect(url_for("home"))

@app.route("/billing/<int:pid>")
def billing(pid):
    con = connect()
    product = con.execute("SELECT * FROM products WHERE id=?", (pid,)).fetchone()
    con.close()
    return render_template("billing.html", product=product)

@app.route("/save_bill", methods=["POST"])
def save_bill():
    name = request.form.get("name", "").strip()
    weight = request.form.get("weight", "")
    amount = float(request.form.get("amount", 0))
    con = connect()
    con.execute(
        "INSERT INTO bills (product_name, weight, amount, created_at) VALUES (?, ?, ?, ?)",
        (name, weight, amount, datetime.now().strftime("%d-%m-%Y %I:%M %p"))
    )
    con.commit()
    con.close()
    return redirect(url_for("history"))

@app.route("/history")
def history():
    con = connect()
    bills = con.execute("SELECT * FROM bills ORDER BY id DESC").fetchall()
    con.close()
    return render_template("history.html", bills=bills)

if __name__ == "__main__":
    setup()
    app.run(host="127.0.0.1", port=5000, debug=False)
