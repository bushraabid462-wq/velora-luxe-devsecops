import os
import sqlite3
import threading
import time

from flask import Flask, jsonify, redirect, render_template_string, request

app = Flask(__name__)

APP_ENV = os.environ.get("APP_ENV", "PRODUCTION")
DB_PATH = os.environ.get("DB_PATH", "/data/velora.db")

WATCHES = [
    {"id": 1, "name": "Titanium Skeleton Tourbillon", "price": 9200},
    {"id": 2, "name": "Vanguard Rose Gold Chrono", "price": 6400},
    {"id": 3, "name": "Chrono Slate Carbon", "price": 5800},
    {"id": 4, "name": "Celestial Moonphase Rose", "price": 7900},
    {"id": 5, "name": "Apex Diver 300M Titanium", "price": 4950},
    {"id": 6, "name": "Heritage Automatic Gold", "price": 5200},
    {"id": 7, "name": "Meridian GMT Steel", "price": 3900},
    {"id": 8, "name": "Aurora Minimalist Dress", "price": 3200},
]


def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    with db() as c:
        c.execute(
            "CREATE TABLE IF NOT EXISTS orders ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, client TEXT, watch TEXT, "
            "price INTEGER, qty INTEGER, env TEXT, "
            "created TEXT DEFAULT CURRENT_TIMESTAMP)"
        )


init_db()

PAGE = """
<!doctype html>
<html><head><meta charset="utf-8"><title>VELORA LUXE</title>
<style>
body{font-family:Georgia,serif;background:#0d0f14;color:#eee;margin:0;padding:24px}
.badge{background:#0a7a4a;padding:4px 12px;border-radius:14px;font-size:14px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:14px}
.card{background:#181b22;padding:16px;border-radius:10px}
.price{color:#d9956c;font-size:20px}
table{width:100%;border-collapse:collapse}
td,th{padding:8px;border-bottom:1px solid #333;text-align:left}
input,select,button{padding:8px;margin:4px 0;width:100%}
button{background:#d9956c;border:0;cursor:pointer;font-weight:bold}
.red{background:#b3261e;color:#fff}
</style></head><body>
<h1>VELORA LUXE <span class="badge">{{ env }}</span></h1>
<p>Haute horology, delivered by a 9-stage DevSecOps pipeline.</p>

<h2>Timepieces ({{ watches|length }})</h2>
<div class="grid">
{% for w in watches %}
  <div class="card"><h3>{{ w.name }}</h3>
  <div class="price">${{ "{:,}".format(w.price) }}</div></div>
{% endfor %}
</div>

<h2 id="ledger">Order Ledger</h2>
<form method="post" action="/order">
  <input name="client" placeholder="Client name" required>
  <select name="watch">
  {% for w in watches %}<option value="{{ w.id }}">{{ w.name }}</option>{% endfor %}
  </select>
  <input name="qty" type="number" value="1" min="1" max="10">
  <button type="submit">Confirm Reservation</button>
</form>

<h3>Recorded Orders ({{ orders|length }})</h3>
<table><tr><th>#</th><th>Client</th><th>Watch</th><th>Qty</th><th>Env</th><th>Time</th></tr>
{% for o in orders %}
<tr><td>{{ o.id }}</td><td>{{ o.client }}</td><td>{{ o.watch }}</td>
<td>{{ o.qty }}</td><td>{{ o.env }}</td><td>{{ o.created }}</td></tr>
{% endfor %}
</table>

<h2>CPU Telemetry Drill</h2>
<form method="post" action="/stress">
  <button class="red" type="submit">Trigger CPU Spike (60s)</button>
</form>
</body></html>
"""


@app.route("/")
def home():
    with db() as c:
        orders = c.execute("SELECT * FROM orders ORDER BY id DESC").fetchall()
    return render_template_string(PAGE, watches=WATCHES, orders=orders, env=APP_ENV)


@app.route("/order", methods=["POST"])
def order():
    client = request.form.get("client", "").strip()[:60]
    try:
        watch = next(w for w in WATCHES if w["id"] == int(request.form["watch"]))
        qty = max(1, min(int(request.form.get("qty", 1)), 10))
    except (StopIteration, ValueError, KeyError):
        return "Invalid order", 400
    if not client:
        return "Client name required", 400
    with db() as c:
        c.execute(
            "INSERT INTO orders (client, watch, price, qty, env) VALUES (?,?,?,?,?)",
            (client, watch["name"], watch["price"], qty, APP_ENV),
        )
    return redirect("/#ledger")


@app.route("/health")
def health():
    return jsonify(status="ok", env=APP_ENV, watches=len(WATCHES))


def burn(seconds):
    end = time.time() + seconds
    while time.time() < end:
        pass


@app.route("/stress", methods=["POST"])
def stress():
    threading.Thread(target=burn, args=(60,), daemon=True).start()
    return jsonify(status="CPU stress started for 60 seconds")
