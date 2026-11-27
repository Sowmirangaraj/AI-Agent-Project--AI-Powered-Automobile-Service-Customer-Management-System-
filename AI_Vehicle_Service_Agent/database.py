import os, sqlite3
from flask import current_app, g

SCHEMA = """
CREATE TABLE IF NOT EXISTS customers (
 id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, phone TEXT NOT NULL, email TEXT
);
CREATE TABLE IF NOT EXISTS vehicles (
 id INTEGER PRIMARY KEY AUTOINCREMENT, customer_id INTEGER NOT NULL, registration_no TEXT UNIQUE NOT NULL,
 model TEXT NOT NULL, status TEXT DEFAULT 'Not Received',
 FOREIGN KEY(customer_id) REFERENCES customers(id)
);
CREATE TABLE IF NOT EXISTS appointments (
 id INTEGER PRIMARY KEY AUTOINCREMENT, customer_id INTEGER NOT NULL, vehicle_id INTEGER NOT NULL,
 service_date TEXT NOT NULL, service_time TEXT NOT NULL, service_type TEXT NOT NULL,
 status TEXT DEFAULT 'Pending', notes TEXT,
 FOREIGN KEY(customer_id) REFERENCES customers(id), FOREIGN KEY(vehicle_id) REFERENCES vehicles(id)
);
CREATE TABLE IF NOT EXISTS service_updates (
 id INTEGER PRIMARY KEY AUTOINCREMENT, vehicle_id INTEGER NOT NULL, status TEXT NOT NULL,
 note TEXT, updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
 FOREIGN KEY(vehicle_id) REFERENCES vehicles(id)
);
CREATE TABLE IF NOT EXISTS followups (
 id INTEGER PRIMARY KEY AUTOINCREMENT, customer_id INTEGER NOT NULL, subject TEXT NOT NULL,
 due_date TEXT NOT NULL, status TEXT DEFAULT 'Pending',
 FOREIGN KEY(customer_id) REFERENCES customers(id)
);
CREATE TABLE IF NOT EXISTS pickup_requests (
 id INTEGER PRIMARY KEY AUTOINCREMENT, appointment_id INTEGER NOT NULL, pickup_address TEXT NOT NULL,
 preferred_time TEXT NOT NULL, status TEXT DEFAULT 'Requested',
 FOREIGN KEY(appointment_id) REFERENCES appointments(id)
);
"""

def get_db():
    if "db" not in g:
        path = current_app.config["DATABASE"]
        os.makedirs(os.path.dirname(path), exist_ok=True)
        g.db = sqlite3.connect(path)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db

def close_db(_=None):
    db = g.pop("db", None)
    if db is not None: db.close()

def init_db(app):
    with app.app_context():
        db = get_db()
        db.executescript(SCHEMA)
        count = db.execute("SELECT COUNT(*) FROM customers").fetchone()[0]
        if count == 0:
            db.executemany("INSERT INTO customers(name,phone,email) VALUES(?,?,?)", [
                ("Arun Kumar", "9876543210", "arun@example.com"),
                ("Meena Ravi", "9876501234", "meena@example.com"),
                ("Karthik S", "9894012345", "karthik@example.com")])
            db.executemany("INSERT INTO vehicles(customer_id,registration_no,model,status) VALUES(?,?,?,?)", [
                (1,"TN 37 AB 1234","Hyundai i20","In Progress"),
                (2,"TN 38 CD 5678","Maruti Baleno","Ready for Delivery"),
                (3,"TN 39 EF 9012","Tata Nexon","Not Received")])
            db.executemany("INSERT INTO service_updates(vehicle_id,status,note) VALUES(?,?,?)", [
                (1,"Vehicle Received","Vehicle checked in at service center"),
                (1,"Inspection","Initial inspection completed"),
                (1,"In Progress","Routine service is underway"),
                (2,"Ready for Delivery","Service completed; customer confirmation pending")])
            db.executemany("INSERT INTO followups(customer_id,subject,due_date,status) VALUES(?,?,?,?)", [
                (1,"Confirm service completion and delivery","2026-11-13","Pending"),
                (2,"Collect customer feedback","2026-11-14","Pending"),
                (3,"Confirm appointment requirement","2026-11-15","Pending")])
            db.commit()
        app.teardown_appcontext(close_db)
