"""PDF extraction + rule-based verification. NO LLM guesswork here."""
import re
from datetime import datetime, timedelta
from database import db

def extract_text_from_pdf(file) -> str:
    from pypdf import PdfReader
    reader = PdfReader(file)
    return "\n".join((p.extract_text() or "") for p in reader.pages)

def _find(pattern, text):
    m = re.search(pattern, text, re.I)
    return m.group(1).strip() if m else None

def _num(s):
    return float(re.sub(r"[^\d.]", "", s)) if s else None

def parse_invoice_text(text: str) -> dict:
    return {
        "invoice_number": _find(r"invoice\s*(?:no|number|#)\.?\s*[:\-]?\s*([A-Z0-9\-/]+)", text),
        "vendor_name": _find(r"vendor\s*(?:name)?\s*[:\-]\s*(.+)", text),
        "invoice_date": _find(r"invoice\s*date\s*[:\-]?\s*(\d{4}-\d{2}-\d{2})", text),
        "due_date": _find(r"due\s*date\s*[:\-]?\s*(\d{4}-\d{2}-\d{2})", text),
        "total_amount": _num(_find(r"\btotal\s*(?:amount)?\s*[:\-]?\s*(?:rs\.?|inr|₹)?\s*([\d,]+(?:\.\d+)?)", text)),
        "tax_amount": _num(_find(r"\b(?:tax|gst)\s*(?:amount)?\s*[:\-]?\s*(?:rs\.?|inr|₹)?\s*([\d,]+(?:\.\d+)?)", text)),
        "po_number": _find(r"\b(?:po|purchase\s*order)\b\s*(?:no|number|#)?\.?\s*[:\-]?\s*([A-Z0-9\-/]+)", text),
    }

def calc_due_date(invoice_date: str, terms_days: int) -> str:
    d = datetime.strptime(invoice_date, "%Y-%m-%d") + timedelta(days=terms_days)
    return d.strftime("%Y-%m-%d")

def verify_invoice(inv: dict) -> list:
    """Returns list of findings: {severity, type, message, evidence}."""
    f = []
    required = ["invoice_number", "vendor_name", "invoice_date", "total_amount"]
    missing = [k for k in required if not inv.get(k)]
    if missing:
        f.append({"severity": "error", "type": "Missing Info",
                  "message": f"Missing fields: {', '.join(missing)}", "evidence": "Required-field check"})

    vendor = db.get_vendor_by_name(inv["vendor_name"]) if inv.get("vendor_name") else None
    if inv.get("vendor_name") and not vendor:
        f.append({"severity": "warning", "type": "Unknown Vendor",
                  "message": f"Vendor '{inv['vendor_name']}' is not registered (new vendor).",
                  "evidence": "Vendor table lookup"})
        return f

    if vendor and inv.get("invoice_number") and db.invoice_exists(inv["invoice_number"], vendor["id"]):
        f.append({"severity": "error", "type": "Duplicate Invoice",
                  "message": f"Invoice {inv['invoice_number']} already exists for {vendor['name']}.",
                  "evidence": "Invoice table: same vendor + invoice number"})

    if vendor and inv.get("po_number") and inv.get("total_amount") is not None:
        po = db.get_po(inv["po_number"])
        if po and abs(po["amount"] - inv["total_amount"]) > 0.01:
            f.append({"severity": "error", "type": "Amount Mismatch",
                      "message": f"Invoice Rs.{inv['total_amount']:,.0f} vs PO {po['po_number']} Rs.{po['amount']:,.0f}.",
                      "evidence": f"Purchase order {po['po_number']}"})

    if vendor and inv.get("total_amount") is not None:
        last = db.last_invoice(vendor["id"])
        if last and last["total_amount"] and inv["total_amount"] > last["total_amount"] * 1.2:
            f.append({"severity": "warning", "type": "Amount Increase",
                      "message": f"Previous invoice {last['invoice_number']} was Rs.{last['total_amount']:,.0f}; "
                                 f"this one is Rs.{inv['total_amount']:,.0f}. Verify the purchase order.",
                      "evidence": f"Previous invoice {last['invoice_number']}"})

    if vendor and inv.get("invoice_date") and inv.get("due_date"):
        expected = calc_due_date(inv["invoice_date"], vendor["payment_terms_days"])
        if expected != inv["due_date"]:
            f.append({"severity": "warning", "type": "Due Date Mismatch",
                      "message": f"Expected due date {expected} ({vendor['payment_terms_days']} days terms), invoice says {inv['due_date']}.",
                      "evidence": "Vendor payment terms"})
    return f
