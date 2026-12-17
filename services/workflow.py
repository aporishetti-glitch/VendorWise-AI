"""Connects Database + Verification + Hindsight + Groq. Works even if keys are missing."""
from collections import Counter
from database import db
from services import invoice_service as inv, hindsight_service as hs, groq_service as gq

BLOCKING = {"Duplicate Invoice", "Missing Info", "Unknown Vendor"}

def seed_demo():
    for name, code, terms in [("ABC Electronics", "V001", 30), ("XYZ Traders", "V002", 15), ("Smart Supplies", "V003", 45)]:
        if not db.get_vendor_by_name(name):
            vid = db.add_vendor(name, code, f"{code.lower()}@example.com", "9999999999", terms, "Hyderabad")
            if name == "ABC Electronics" and not db.get_po("PO-100"):
                db.add_po("PO-100", vid, 50000)

def past_resolutions(vendor_id, issue_types):
    out = []
    for i in db.get_issues(vendor_id=vendor_id):
        if i["resolved"] and i["issue_type"] in issue_types:
            out.append(f"{i['issue_type']}: {i['description']} -> Resolution: {i['resolution']}")
    return out[:3]

def _rule_text(findings, past):
    lines = [f"- {f['message']} (checked against: {f['evidence']})" for f in findings] or ["- No issues found."]
    if past:
        lines.append("Previous resolution for similar issue: " + " | ".join(past))
    lines.append("Please verify and approve manually.")
    return "\n".join(lines)

def process_invoice(data):
    """Verify -> save -> record issues -> recall memory -> explain -> retain memory."""
    findings = inv.verify_invoice(data)
    res = {"findings": findings, "saved": False, "invoice_id": None, "past": [], "hindsight": "", "explanation": ""}
    if any(f["type"] in BLOCKING for f in findings):
        return res
    vendor = db.get_vendor_by_name(data["vendor_name"])
    due = data.get("due_date") or inv.calc_due_date(data["invoice_date"], vendor["payment_terms_days"])
    status = "Flagged" if findings else "Pending"
    iid = db.add_invoice(data["invoice_number"], vendor["id"], data["invoice_date"], due,
                         data["total_amount"], data.get("tax_amount") or 0.0, status)
    res.update(saved=True, invoice_id=iid)
    types = {f["type"] for f in findings}
    for f in findings:
        db.add_issue(iid, vendor["id"], f["type"], f["message"])
    res["past"] = past_resolutions(vendor["id"], types) if types else []
    if types:
        res["hindsight"] = hs.recall(f"Previous invoice issues and resolutions for {vendor['name']}: {', '.join(types)}")
    if findings:
        text = gq.explain_findings(data, findings, res["past"] or res["hindsight"])
        res["explanation"] = _rule_text(findings, res["past"]) if text.startswith("(AI unavailable") else text
    else:
        res["explanation"] = "All checks passed. Invoice saved as Pending for accountant approval."
    summary = (f"Invoice {data['invoice_number']} from {vendor['name']} dated {data['invoice_date']} "
               f"for Rs.{data['total_amount']:,.0f}. Findings: {', '.join(types) or 'none'}.")
    db.log_memory(vendor["id"], "invoice", summary)
    hs.retain(summary)
    return res

def resolve_issue(issue_id, resolution):
    issue = db.get_issue(issue_id)
    db.resolve_issue(issue_id, resolution)
    vendor = db.get_vendor(issue["vendor_id"])
    text = (f"Vendor {vendor['name']} had issue '{issue['issue_type']}': {issue['description']} "
            f"Accountant resolution: {resolution}")
    db.log_memory(issue["vendor_id"], "resolution", text)
    hs.retain(text)
    if issue["invoice_id"] and db.open_issue_count(issue["invoice_id"]) == 0:
        db.update_invoice_status(issue["invoice_id"], "Pending")

def patterns():
    """Repeated (vendor, issue type) pairs from the database."""
    c = Counter((i["vendor"], i["issue_type"]) for i in db.get_issues_full())
    return [{"vendor": v, "issue_type": t, "times": n} for (v, t), n in c.most_common() if n >= 2]

def reflect():
    text = hs.reflect("Summarize recurring invoice problems and their resolutions.")
    if text:
        return text, "Hindsight reflect"
    pats = patterns()
    if not pats:
        return "No repeated problems found yet.", "Local analysis"
    lines = [f"- {p['vendor']}: '{p['issue_type']}' happened {p['times']} times." for p in pats]
    return "Recurring problems:\n" + "\n".join(lines), "Local analysis"

def _fallback_answer(q):
    q = q.lower()
    if "vendor" in q:
        rows = db.get_vendors()
        return "Vendors: " + (", ".join(f"{v['name']} ({v['payment_terms_days']} days)" for v in rows) or "none yet.")
    if "due" in q or "payment" in q:
        rows = db.upcoming_due(14)
        return "Payments due soon: " + ("; ".join(f"{r['invoice_number']} ({r['vendor']}) Rs.{r['total_amount']:,.0f} due {r['due_date']}" for r in rows) or "none.")
    if "discrep" in q or "issue" in q or "problem" in q:
        rows = db.get_issues_full(only_open=True)
        return "Open issues: " + ("; ".join(f"{r['vendor']} {r['invoice_number']}: {r['issue_type']}" for r in rows) or "none.")
    rows = db.get_invoices()[:10]
    return "Recent invoices: " + ("; ".join(f"{r['invoice_number']} ({r['vendor']}) Rs.{r['total_amount']:,.0f} {r['status']}" for r in rows) or "none yet.")

def ask_assistant(question):
    ctx = {"vendors": db.get_vendors(), "invoices": db.get_invoices()[:30],
           "open_issues": db.get_issues_full(only_open=True)[:20], "due_soon": db.upcoming_due(14)}
    mem = hs.recall(question) or [m["content"] for m in db.get_memory_log(limit=10)]
    ans = gq.answer_question(question, ctx, mem)
    if ans.startswith("(AI unavailable"):
        return _fallback_answer(question) + "\n\n(AI is offline, so this answer comes directly from the database.)"
    return ans
