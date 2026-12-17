"""Run: python test_workflow.py -> full demo scenario with PDFs (no API keys needed)."""
import os
from database import db
from services import invoice_service as inv, workflow

db.DB_PATH = "data/test_flow.db"
if os.path.exists(db.DB_PATH): os.remove(db.DB_PATH)
db.init_db(); workflow.seed_demo()

def load(no):
    with open(f"sample_invoices/{no}.pdf", "rb") as f:
        d = inv.parse_invoice_text(inv.extract_text_from_pdf(f))
    return d

d1 = load("INV001")
assert d1["invoice_number"] == "INV001" and d1["vendor_name"] == "ABC Electronics" and d1["total_amount"] == 50000, d1
assert d1["po_number"] == "PO-100" and d1["due_date"] == "2026-12-31" and d1["tax_amount"] == 9000, d1
r1 = workflow.process_invoice(d1)
assert r1["saved"] and not r1["findings"]; print("Scene 1 OK: clean invoice, PDF parsed")

r2 = workflow.process_invoice(load("INV002"))
types = [f["type"] for f in r2["findings"]]
assert r2["saved"] and "Amount Mismatch" in types and "Amount Increase" in types
print("Scene 2 OK:", types); print(r2["explanation"])

assert not workflow.process_invoice(load("INV002"))["saved"]; print("Duplicate blocked OK")

issue = [i for i in db.get_issues_full(only_open=True) if i["issue_type"] == "Amount Mismatch"][0]
workflow.resolve_issue(issue["id"], "Verified with purchase dept: revised PO approved for 65000")
print("Scene 4 OK: resolution recorded")

r3 = workflow.process_invoice(load("INV003"))
assert r3["saved"] and r3["past"] and "revised PO" in r3["past"][0]
print("Scene 5 OK: memory suggestion ->", r3["past"][0][:70])

print("Reflect:", workflow.reflect()[0][:80])
print("Assistant:", workflow.ask_assistant("Which payments are due soon?")[:90])
assert not workflow.process_invoice({"invoice_number": "X1", "vendor_name": "Nobody", "invoice_date": "2026-12-01", "total_amount": 5})["saved"]
db.mark_paid(r1["invoice_id"]); print("Stats:", db.stats())
os.remove(db.DB_PATH); print("\nALL WORKFLOW TESTS PASSED")
