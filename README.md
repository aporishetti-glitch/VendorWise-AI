# 🧾 VendorWise AI

> **An AI That Remembers Every Vendor and Learns From Every Invoice.**

An accounts-payable agent that verifies vendor invoices with deterministic rules, remembers every vendor interaction with **Hindsight** long-term memory, and explains problems in plain language with **Groq**. Built for **HackwithHyderabad 4.0** (Operations & Support: Accounts Payable Agent).

🎥 [Demo video](https://youtu.be/4fQGq_vzxPg) · 📝 [Article](YOUR_ARTICLE_LINK) · 💼 [LinkedIn post](YOUR_LINKEDIN_POST_LINK)

---

## The problem

Accountants check every invoice by hand: is it a duplicate, does the amount match the purchase order, are the payment terms right? The same vendor mistakes repeat, and the knowledge of *how they were fixed last time* lives only in people's heads.

## Our solution

**Rules decide. Memory remembers. AI explains.**

| Layer | Technology | Job |
|---|---|---|
| Verification | Python + SQLite | Exact checks: duplicates, PO match, due dates. No LLM guesswork |
| Memory | **Hindsight** | Remembers vendor history, past issues and how the accountant resolved them |
| Explanation | **Groq** | Explains findings and answers accountant questions using only retrieved data |
| Interface | Streamlit | 7-page dashboard |

## Features

- **Dashboard**: vendors, invoices, pending, paid, flagged, upcoming payments, charts
- **Vendors**: add, edit, delete, search, full vendor history
- **Invoice Upload**: text-based PDF, auto-extraction, editable preview before saving
- **Verification**: open issues, resolution notes, accountant approval before anything is marked paid
- **AI Assistant**: ask about vendors, invoices, discrepancies, due payments
- **Memory Center**: stored memories, recall, reflect, repeated-problem patterns
- **Reports**: monthly invoices, vendor performance, pending payments, discrepancies, memory insights (CSV download)

## Verification rules (pure Python)

| Check | Rule |
|---|---|
| Duplicate invoice | Same vendor + invoice number already exists |
| Unknown vendor | Vendor not registered (invoice is not saved) |
| Missing information | Invoice number, vendor, date or total missing |
| Amount mismatch | Invoice total differs from the purchase order |
| Amount increase | Total is more than 20% above the vendor's previous invoice |
| Due date mismatch | Due date differs from invoice date + vendor payment terms |

Every warning shows **what it was checked against**, so the result is explainable.

## How Hindsight memory is used

| Operation | When | What |
|---|---|---|
| **Retain** | Every invoice processed, every resolution recorded | A short fact, e.g. "ABC Electronics had an amount mismatch; accountant verified the PO and resolved it" |
| **Recall** | An invoice has findings; the assistant is asked a question | Past issues and resolutions for that vendor |
| **Reflect** | Memory Center → Reflect | Summary of recurring problems and how they were resolved |

Details: [docs/HINDSIGHT_MEMORY.md](docs/HINDSIGHT_MEMORY.md)

**The learning loop:** 1st invoice is clean → 2nd invoice has an amount mismatch → the accountant records the resolution → on the 3rd similar invoice, the app recalls the earlier resolution and suggests it.

## Architecture

```mermaid
flowchart LR
    U[Accountant] --> S[Streamlit UI]
    S --> W[Workflow service]
    W --> R[Verification rules]
    W --> D[(SQLite)]
    W <--> H[Hindsight memory]
    W --> G[Groq AI]
```

SQLite keeps the financial records. Hindsight keeps long-term memory. If Hindsight or Groq is not configured, the app still runs: memories are logged locally and explanations fall back to rule-based text.

## Project structure

```
VendorWise-AI/
├── app.py                    # Streamlit entry point
├── database/db.py            # SQLite schema + queries
├── modules/                  # 7 Streamlit pages
├── services/
│   ├── invoice_service.py    # PDF extraction + verification rules
│   ├── hindsight_service.py  # retain / recall / reflect
│   ├── groq_service.py       # AI explanations
│   └── workflow.py           # connects everything
├── sample_invoices/          # INV001-003 demo PDFs
├── test_backend.py
└── test_workflow.py
```

## Setup (Windows)

```powershell
git clone https://github.com/aporishetti-glitch/VendorWise-AI.git
cd VendorWise-AI
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
streamlit run app.py
```

If PowerShell blocks activation: `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`

### Environment variables (`.env`)

| Variable | Purpose |
|---|---|
| `GROQ_API_KEY` | Groq API key |
| `GROQ_MODEL` | Groq model name |
| `HINDSIGHT_URL` | Hindsight API URL (must start with `http`) |
| `HINDSIGHT_API_KEY` | Hindsight API key |
| `HINDSIGHT_BANK` | Memory bank name |

Never commit `.env`. It is in `.gitignore`.

## Demo walkthrough

1. **Dashboard** → *Load demo vendors + PO-100*
2. **Invoices** → upload `sample_invoices/INV001.pdf` → clean, saved as Pending
3. Upload `INV002.pdf` → **Amount Mismatch** + **Amount Increase**, flagged, with explanation
4. **Verification** → write the resolution → *Record resolution* (retained in memory)
5. Upload `INV003.pdf` → 🧠 *similar issue happened before*, previous resolution suggested
6. **Memory Center** → *Reflect* → recurring problems summary
7. **AI Assistant** → "Which invoices have discrepancies?"

## Screenshots

| | |
|---|---|
| ![Dashboard](docs/screenshots/01_dashboard.png) | ![Clean invoice](docs/screenshots/02_invoice_clean.png) |
| ![Mismatch flagged](docs/screenshots/03_mismatch_flagged.png) | ![Resolution](docs/screenshots/04_resolution.png) |
| ![Memory suggestion](docs/screenshots/05_memory_suggestion.png) | ![Reflect](docs/screenshots/06_memory_center_reflect.png) |
| ![Assistant](docs/screenshots/07_assistant.png) | ![Reports](docs/screenshots/08_reports.png) |

## Safety by design

- **No automatic payments.** An invoice becomes *Paid* only when the accountant approves it.
- Invoices with errors are never auto-approved; they are flagged for review.
- The LLM never does arithmetic or duplicate detection. Those are code.
- Demo uses fictional vendors and invoices only.

## Tests

```powershell
python test_backend.py
python test_workflow.py
```

## Limitations and roadmap

- Text-based PDFs only (OCR for scanned invoices is next)
- Single-company, no login yet
- Next: email invoice intake, ERP integration, multi-user roles

## Team

- **Anusha Porishetti**: AI and backend (database, verification, Hindsight, Groq)
- **Vaddireddy Praveen reddy**: frontend and integration
