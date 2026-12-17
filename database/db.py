import os
import sqlite3
from datetime import datetime, timedelta

DB_PATH = "data/vendorwise.db"

def conn():
    c = sqlite3.connect(DB_PATH, check_same_thread=False)
    c.row_factory = sqlite3.Row
    return c

def init_db():
    os.makedirs(os.path.dirname(DB_PATH) or ".", exist_ok=True)
    c = conn()
    c.executescript("""
    CREATE TABLE IF NOT EXISTS vendors(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL, vendor_code TEXT, email TEXT, phone TEXT,
        payment_terms_days INTEGER DEFAULT 30, address TEXT);
    CREATE TABLE IF NOT EXISTS invoices(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        invoice_number TEXT NOT NULL, vendor_id INTEGER,
        invoice_date TEXT, due_date TEXT,
        total_amount REAL, tax_amount REAL,
        status TEXT DEFAULT 'Pending', created_at TEXT,
        FOREIGN KEY(vendor_id) REFERENCES vendors(id));
    CREATE TABLE IF NOT EXISTS purchase_orders(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        po_number TEXT UNIQUE NOT NULL, vendor_id INTEGER, amount REAL,
        FOREIGN KEY(vendor_id) REFERENCES vendors(id));
    CREATE TABLE IF NOT EXISTS payments(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        invoice_id INTEGER, paid_on TEXT, amount REAL,
        FOREIGN KEY(invoice_id) REFERENCES invoices(id));
    CREATE TABLE IF NOT EXISTS invoice_issues(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        invoice_id INTEGER, vendor_id INTEGER, issue_type TEXT,
        description TEXT, resolution TEXT, resolved INTEGER DEFAULT 0,
        created_at TEXT);
    CREATE TABLE IF NOT EXISTS memory_log(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        vendor_id INTEGER, kind TEXT, content TEXT, created_at TEXT);
    """)
    c.commit(); c.close()

# ---------- Vendors ----------
def add_vendor(name, vendor_code="", email="", phone="", terms=30, address=""):
    c = conn()
    cur = c.execute("INSERT INTO vendors(name,vendor_code,email,phone,payment_terms_days,address) VALUES(?,?,?,?,?,?)",
                    (name, vendor_code, email, phone, terms, address))
    c.commit(); vid = cur.lastrowid; c.close(); return vid

def get_vendors():
    c = conn(); r = [dict(x) for x in c.execute("SELECT * FROM vendors ORDER BY name")]; c.close(); return r

def search_vendors(q):
    c = conn()
    r = [dict(x) for x in c.execute("SELECT * FROM vendors WHERE name LIKE ? OR vendor_code LIKE ?", (f"%{q}%", f"%{q}%"))]
    c.close(); return r

def get_vendor_by_name(name):
    c = conn(); r = c.execute("SELECT * FROM vendors WHERE lower(name)=lower(?)", (name,)).fetchone(); c.close()
    return dict(r) if r else None

def update_vendor(vid, **fields):
    if not fields: return
    c = conn()
    cols = ", ".join(f"{k}=?" for k in fields)
    c.execute(f"UPDATE vendors SET {cols} WHERE id=?", (*fields.values(), vid))
    c.commit(); c.close()

def delete_vendor(vid):
    c = conn(); c.execute("DELETE FROM vendors WHERE id=?", (vid,)); c.commit(); c.close()

# ---------- Invoices / POs ----------
def add_invoice(invoice_number, vendor_id, invoice_date, due_date, total, tax=0.0, status="Pending"):
    c = conn()
    cur = c.execute("""INSERT INTO invoices(invoice_number,vendor_id,invoice_date,due_date,total_amount,tax_amount,status,created_at)
                       VALUES(?,?,?,?,?,?,?,?)""",
                    (invoice_number, vendor_id, invoice_date, due_date, total, tax, status, datetime.now().isoformat()))
    c.commit(); iid = cur.lastrowid; c.close(); return iid

def invoice_exists(invoice_number, vendor_id=None):
    c = conn()
    if vendor_id:
        r = c.execute("SELECT id FROM invoices WHERE invoice_number=? AND vendor_id=?", (invoice_number, vendor_id)).fetchone()
    else:
        r = c.execute("SELECT id FROM invoices WHERE invoice_number=?", (invoice_number,)).fetchone()
    c.close(); return r is not None

def get_invoices(vendor_id=None):
    c = conn()
    q = "SELECT i.*, v.name AS vendor FROM invoices i LEFT JOIN vendors v ON v.id=i.vendor_id"
    r = c.execute(q + (" WHERE i.vendor_id=?" if vendor_id else "") + " ORDER BY i.id DESC",
                  (vendor_id,) if vendor_id else ()).fetchall()
    c.close(); return [dict(x) for x in r]

def last_invoice(vendor_id):
    c = conn()
    r = c.execute("SELECT * FROM invoices WHERE vendor_id=? ORDER BY id DESC LIMIT 1", (vendor_id,)).fetchone()
    c.close(); return dict(r) if r else None

def update_invoice_status(iid, status):
    c = conn(); c.execute("UPDATE invoices SET status=? WHERE id=?", (status, iid)); c.commit(); c.close()

def add_po(po_number, vendor_id, amount):
    c = conn()
    cur = c.execute("INSERT INTO purchase_orders(po_number,vendor_id,amount) VALUES(?,?,?)", (po_number, vendor_id, amount))
    c.commit(); pid = cur.lastrowid; c.close(); return pid

def get_po(po_number):
    c = conn(); r = c.execute("SELECT * FROM purchase_orders WHERE po_number=?", (po_number,)).fetchone(); c.close()
    return dict(r) if r else None

# ---------- Issues ----------
def add_issue(invoice_id, vendor_id, issue_type, description):
    c = conn()
    cur = c.execute("INSERT INTO invoice_issues(invoice_id,vendor_id,issue_type,description,created_at) VALUES(?,?,?,?,?)",
                    (invoice_id, vendor_id, issue_type, description, datetime.now().isoformat()))
    c.commit(); i = cur.lastrowid; c.close(); return i

def resolve_issue(issue_id, resolution):
    c = conn(); c.execute("UPDATE invoice_issues SET resolution=?, resolved=1 WHERE id=?", (resolution, issue_id))
    c.commit(); c.close()

def get_issues(vendor_id=None, issue_type=None):
    c = conn(); q = "SELECT * FROM invoice_issues WHERE 1=1"; p = []
    if vendor_id: q += " AND vendor_id=?"; p.append(vendor_id)
    if issue_type: q += " AND issue_type=?"; p.append(issue_type)
    r = c.execute(q + " ORDER BY id DESC", p).fetchall(); c.close(); return [dict(x) for x in r]

# ---------- Dashboard ----------
def stats():
    c = conn()
    s = {
        "vendors": c.execute("SELECT COUNT(*) FROM vendors").fetchone()[0],
        "invoices": c.execute("SELECT COUNT(*) FROM invoices").fetchone()[0],
        "pending": c.execute("SELECT COUNT(*) FROM invoices WHERE status='Pending'").fetchone()[0],
        "paid": c.execute("SELECT COUNT(*) FROM invoices WHERE status='Paid'").fetchone()[0],
        "flagged": c.execute("SELECT COUNT(*) FROM invoices WHERE status='Flagged'").fetchone()[0],
    }
    c.close(); return s

# ---------- Extra helpers (frontend + workflow) ----------
def get_vendor(vid):
    c = conn(); r = c.execute("SELECT * FROM vendors WHERE id=?", (vid,)).fetchone(); c.close()
    return dict(r) if r else None

def get_issues_full(only_open=False):
    c = conn()
    q = """SELECT x.id, x.invoice_id, x.vendor_id, v.name AS vendor, i.invoice_number,
                  x.issue_type, x.description, x.resolution, x.resolved, x.created_at
           FROM invoice_issues x LEFT JOIN vendors v ON v.id=x.vendor_id
           LEFT JOIN invoices i ON i.id=x.invoice_id"""
    if only_open: q += " WHERE x.resolved=0"
    r = c.execute(q + " ORDER BY x.id DESC").fetchall(); c.close(); return [dict(x) for x in r]

def get_issue(issue_id):
    c = conn(); r = c.execute("SELECT * FROM invoice_issues WHERE id=?", (issue_id,)).fetchone(); c.close()
    return dict(r) if r else None

def open_issue_count(invoice_id):
    c = conn()
    n = c.execute("SELECT COUNT(*) FROM invoice_issues WHERE invoice_id=? AND resolved=0", (invoice_id,)).fetchone()[0]
    c.close(); return n

def mark_paid(invoice_id):
    c = conn()
    inv = c.execute("SELECT total_amount FROM invoices WHERE id=?", (invoice_id,)).fetchone()
    c.execute("UPDATE invoices SET status='Paid' WHERE id=?", (invoice_id,))
    c.execute("INSERT INTO payments(invoice_id, paid_on, amount) VALUES(?,?,?)",
              (invoice_id, datetime.now().strftime("%Y-%m-%d"), inv["total_amount"] if inv else 0))
    c.commit(); c.close()

def upcoming_due(days=14):
    limit = (datetime.now() + timedelta(days=days)).strftime("%Y-%m-%d")
    c = conn()
    r = c.execute("""SELECT i.*, v.name AS vendor FROM invoices i LEFT JOIN vendors v ON v.id=i.vendor_id
                     WHERE i.status IN ('Pending','Flagged') AND i.due_date IS NOT NULL AND i.due_date<=?
                     ORDER BY i.due_date""", (limit,)).fetchall()
    c.close(); return [dict(x) for x in r]

def log_memory(vendor_id, kind, content):
    c = conn()
    c.execute("INSERT INTO memory_log(vendor_id,kind,content,created_at) VALUES(?,?,?,?)",
              (vendor_id, kind, content, datetime.now().isoformat(timespec="seconds")))
    c.commit(); c.close()

def get_memory_log(vendor_id=None, limit=100):
    c = conn()
    q = "SELECT m.*, v.name AS vendor FROM memory_log m LEFT JOIN vendors v ON v.id=m.vendor_id"
    if vendor_id:
        r = c.execute(q + " WHERE m.vendor_id=? ORDER BY m.id DESC LIMIT ?", (vendor_id, limit)).fetchall()
    else:
        r = c.execute(q + " ORDER BY m.id DESC LIMIT ?", (limit,)).fetchall()
    c.close(); return [dict(x) for x in r]
