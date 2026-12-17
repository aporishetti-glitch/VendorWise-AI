# How VendorWise AI uses Hindsight memory

VendorWise AI uses **Hindsight** as the long-term memory of the accounts-payable team. SQLite stores *records* (invoices, vendors, POs). Hindsight stores *experience*: what went wrong before and how it was fixed.

Memory bank: one shared bank per company (`HINDSIGHT_BANK`). Code: `services/hindsight_service.py` and `services/workflow.py`.

## 1. Retain: what we remember and when

| Trigger | Retained fact (example) |
|---|---|
| Invoice processed | "Invoice INV002 from ABC Electronics dated 2026-12-10 for Rs.65,000. Findings: Amount Mismatch, Amount Increase." |
| Resolution recorded | "Vendor ABC Electronics had issue 'Amount Mismatch': Invoice Rs.65,000 vs PO PO-100 Rs.50,000. Accountant resolution: Verified with purchase team, revised PO approved for 65000" |
| Manual note (Memory Center) | "ABC Electronics: prefers payment on Fridays" |

We retain **outcomes and resolutions**, not raw chat, so memories stay short and useful.

## 2. Recall: how memory changes behaviour

- **New invoice with findings** → we recall past issues and resolutions for that vendor and issue types. The Invoices page shows 🧠 *"similar issue happened before"* with the previous resolution.
- **Verification page** → when the accountant opens an issue, the earlier resolution for the same vendor and issue type is suggested.
- **AI Assistant** → each question recalls relevant memories before Groq answers.

This is the core learning loop: **the second time a problem appears, the system already knows what the accountant did last time.**

## 3. Reflect: learning patterns

Memory Center → **Reflect** asks Hindsight to summarise recurring invoice problems and their resolutions, for example "ABC Electronics repeatedly sends invoices above the PO amount". The Patterns tab also counts repeated vendor/issue pairs directly from the database.

## 4. Division of work

| Component | Responsibility |
|---|---|
| Python rules | Duplicates, PO match, due dates, math. Deterministic |
| SQLite | Source of truth for financial records |
| Hindsight | Vendor history, past resolutions, patterns |
| Groq | Plain-language explanations using only the findings and recalled memories |

## 5. Reliability

If Hindsight is not configured or unreachable, the app does not crash. Memories are still logged in a local `memory_log` table and past resolutions are suggested from the database, so the demo works offline. With Hindsight connected, the same events are also retained in Hindsight.

## 6. Human in the loop

Memory only **suggests**. Nothing is approved or paid automatically; the accountant decides.
