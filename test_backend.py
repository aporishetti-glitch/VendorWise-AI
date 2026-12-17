"""Run: python test_backend.py  -> tests the demo scenario (no API keys needed)."""
import os
from database import db
from services import invoice_service as inv

db.DB_PATH = "data/test.db"
if os.path.exists(db.DB_PATH): os.remove(db.DB_PATH)
db.init_db()

vid = db.add_vendor("ABC Electronics", "V001", "abc@mail.com", "9999999999", 30, "Hyderabad")
db.add_po("PO-100", vid, 50000)

# Scene 1: first invoice
i1 = {"invoice_number": "INV001", "vendor_name": "ABC Electronics", "invoice_date": "2026-12-01",
      "due_date": "2026-12-31", "total_amount": 50000, "po_number": "PO-100"}
assert inv.verify_invoice(i1) == [], "first invoice should be clean"
db.add_invoice("INV001", vid, i1["invoice_date"], i1["due_date"], 50000)
print("Scene 1 OK: clean invoice saved")

# Scene 2: higher amount vs PO
i2 = {"invoice_number": "INV002", "vendor_name": "ABC Electronics", "invoice_date": "2026-12-10",
      "due_date": "2027-01-09", "total_amount": 65000, "po_number": "PO-100"}
types = [x["type"] for x in inv.verify_invoice(i2)]
assert "Amount Mismatch" in types and "Amount Increase" in types
print("Scene 2 OK:", types)

# Duplicate, unknown vendor, missing info, due date
assert any(x["type"] == "Duplicate Invoice" for x in inv.verify_invoice(i1))
assert inv.verify_invoice({**i1, "vendor_name": "Nobody Ltd"})[0]["type"] == "Unknown Vendor"
assert inv.verify_invoice({"vendor_name": "ABC Electronics"})[0]["type"] == "Missing Info"
assert any(x["type"] == "Due Date Mismatch" for x in inv.verify_invoice({**i2, "invoice_number": "INV003", "due_date": "2027-02-01", "total_amount": 50000}))
print("Duplicate / unknown vendor / missing info / due date OK")

# Issue + resolution
iid = db.add_issue(None, vid, "Amount Mismatch", "Invoice 65000 vs PO 50000")
db.resolve_issue(iid, "Accountant verified revised PO-101 for 65000")
print("Scene 4 OK:", db.get_issues(vid)[0]["resolution"])
print("Stats:", db.stats())
os.remove(db.DB_PATH)
print("\nALL BACKEND TESTS PASSED")
