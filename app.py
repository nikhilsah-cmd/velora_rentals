from flask import Flask, render_template, request, jsonify
import sqlite3
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "rentals.db"

app = Flask(__name__)

# Demo inventory. Replace these sample vehicles and prices with your real fleet.
SEED_VEHICLES = [
    ("car", "Mercedes-Benz E-Class", "New", 2025, 199, 5, 199, 4.9, 25,
     "Executive sedan with a quiet cabin and refined ride.", "https://images.unsplash.com/photo-1552519507-da3b142c6e3d?auto=format&fit=crop&w=1200&q=85"),
    ("car", "Porsche 911 Carrera", "New", 2024, 298, 2, 3000, 5.0, 25,
     "A performance coupe for memorable weekend drives.", "https://images.unsplash.com/photo-1503376780353-7e6692767b70?auto=format&fit=crop&w=1200&q=85"),
    ("car", "BMW 5 Series", "Reused", 2022, 145, 5, 1998, 4.7, 23,
     "A balanced business-class sedan with premium comfort.", "https://images.unsplash.com/photo-1555215695-3004980ad54e?auto=format&fit=crop&w=1200&q=85"),
    ("car", "Range Rover Sport", "Reused", 2021, 230, 5, 2997, 4.8, 25,
     "Confident SUV space for business travel and longer journeys.", "https://images.unsplash.com/photo-1519641471654-76ce0107ad1b?auto=format&fit=crop&w=1200&q=85"),
    ("bike", "BMW S 1000 RR", "New", 2025, 165, 2, 999, 4.9, 25,
     "Precision-engineered sport motorcycle with an exhilarating ride.", "https://images.unsplash.com/photo-1705460935224-03f990695b3a?auto=format&fit=crop&w=1200&q=85"),
    ("bike", "Triumph Street Triple", "Reused", 2022, 95, 2, 765, 4.8, 23,
     "Agile naked bike suited to confident city and open-road riding.", "https://images.unsplash.com/photo-1558981806-ec527fa84c39?auto=format&fit=crop&w=1200&q=85"),
    ("bike", "Royal Enfield Himalayan", "New", 2024, 65, 2, 450, 4.6, 21,
     "Versatile touring motorcycle for everyday use and weekend escapes.", "https://images.unsplash.com/photo-1558981403-c5f9899a28bc?auto=format&fit=crop&w=1200&q=85"),
    ("bike", "Kawasaki Z900", "Reused", 2021, 88, 2, 948, 4.7, 23,
     "A powerful, comfortable naked bike with a distinctive character.", "https://images.unsplash.com/photo-1568772585407-9361f9bf3a87?auto=format&fit=crop&w=1200&q=85"),
]

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS vehicles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT NOT NULL,
                model TEXT NOT NULL,
                condition TEXT NOT NULL,
                year INTEGER NOT NULL,
                price_per_day REAL NOT NULL,
                capacity INTEGER NOT NULL,
                engine_cc INTEGER NOT NULL,
                rating REAL NOT NULL,
                minimum_age INTEGER NOT NULL,
                description TEXT NOT NULL,
                image_url TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS bookings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                vehicle_id INTEGER NOT NULL,
                customer_name TEXT NOT NULL,
                customer_email TEXT NOT NULL,
                start_date TEXT NOT NULL,
                end_date TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY(vehicle_id) REFERENCES vehicles(id)
            )
        """)
        count = conn.execute("SELECT COUNT(*) FROM vehicles").fetchone()[0]
        if count == 0:
            conn.executemany("""
                INSERT INTO vehicles
                (category, model, condition, year, price_per_day, capacity,
                 engine_cc, rating, minimum_age, description, image_url)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, SEED_VEHICLES)

@app.route("/")
def home():
    return render_template("index.html")

@app.get("/api/vehicles")
def vehicles():
    query = "SELECT * FROM vehicles WHERE 1=1"
    params = []
    category = request.args.get("category", "").lower()
    condition = request.args.get("condition", "")
    max_price = request.args.get("max_price", "")
    min_year = request.args.get("min_year", "")
    min_cc = request.args.get("min_cc", "")
    max_cc = request.args.get("max_cc", "")
    min_rating = request.args.get("min_rating", "")
    age = request.args.get("age", "")
    search = request.args.get("search", "")

    if category in ("car", "bike"):
        query += " AND category = ?"; params.append(category)
    if condition in ("New", "Reused"):
        query += " AND condition = ?"; params.append(condition)
    for value, clause in [(max_price, "price_per_day <= ?"),
                          (min_year, "year >= ?"),
                          (min_cc, "engine_cc >= ?"),
                          (max_cc, "engine_cc <= ?"),
                          (min_rating, "rating >= ?"),
                          (age, "minimum_age <= ?")]:
        if value:
            try:
                query += " AND " + clause
                params.append(float(value))
            except ValueError:
                pass
    if search:
        query += " AND model LIKE ?"; params.append(f"%{search}%")

    sort = request.args.get("sort", "recommended")
    sort_map = {
        "price-low": "price_per_day ASC",
        "price-high": "price_per_day DESC",
        "model": "model COLLATE NOCASE ASC",
        "year": "year DESC",
        "rating": "rating DESC"
    }
    query += " ORDER BY " + sort_map.get(sort, "rating DESC, year DESC")
    with get_db() as conn:
        rows = conn.execute(query, params).fetchall()
    return jsonify([dict(row) for row in rows])

@app.post("/api/bookings")
def create_booking():
    data = request.get_json(silent=True) or {}
    required = ["vehicle_id", "customer_name", "customer_email", "start_date", "end_date"]
    if any(not str(data.get(key, "")).strip() for key in required):
        return jsonify({"error": "Please complete every booking field."}), 400
    try:
        vehicle_id = int(data["vehicle_id"])
        start = datetime.strptime(data["start_date"], "%Y-%m-%d").date()
        end = datetime.strptime(data["end_date"], "%Y-%m-%d").date()
    except (ValueError, TypeError):
        return jsonify({"error": "Please enter valid dates and vehicle details."}), 400
    if end <= start:
        return jsonify({"error": "The return date must be after the pick-up date."}), 400
    with get_db() as conn:
        vehicle = conn.execute("SELECT id FROM vehicles WHERE id = ?", (vehicle_id,)).fetchone()
        if not vehicle:
            return jsonify({"error": "That vehicle is no longer available."}), 404
        cursor = conn.execute("""
            INSERT INTO bookings
            (vehicle_id, customer_name, customer_email, start_date, end_date, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (vehicle_id, data["customer_name"].strip(), data["customer_email"].strip(),
              start.isoformat(), end.isoformat(), datetime.utcnow().isoformat()))
        booking_id = cursor.lastrowid
    return jsonify({"message": "Your booking request has been received.", "booking_id": booking_id}), 201

@app.post("/api/membership")
def membership_interest():
    data = request.get_json(silent=True) or {}
    if not data.get("email"):
        return jsonify({"error": "Please provide an email address."}), 400
    # Demo endpoint only: no payment or membership account is created.
    return jsonify({"message": "Thanks. Membership registration will be enabled after account and payment setup."}), 200

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
