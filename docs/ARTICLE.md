# I Built an AI Accounts-Payable Agent That Remembers Every Vendor

*VendorWise AI: Python, SQLite, Hindsight memory, Groq and Streamlit*

Every company that buys things has the same quiet problem: invoices. An accountant opens an invoice and asks the same questions again and again. Is this a duplicate? Does the amount match the purchase order? Are the payment terms right? And the hardest one: *didn't this vendor make the same mistake last month?*

That last question is where most tools fail. They check the invoice in front of them and forget everything afterwards. The answer to "how did we fix this last time?" lives in someone's head, or in an email thread nobody can find.

For HackwithHyderabad 4.0, my teammate and I built **VendorWise AI**, an accounts-payable agent with one idea: **an AI that remembers every vendor and learns from every invoice.**

## Rules decide, memory remembers, AI explains

The first design decision was the most important one. **I did not let the LLM do the checking.** Duplicate detection, purchase-order matching and due-date calculation are plain Python rules against a SQLite database. Money and duplicates should never depend on a model's guess.

The other two layers do what they are good at:

- **Hindsight** is the long-term memory. It remembers vendor interactions, issues and the accountant's resolutions.
- **Groq** explains the findings in plain language and answers questions, using only the data and memories it is given.

## How it works

1. The accountant uploads an invoice PDF. The app extracts the invoice number, vendor, dates, amounts and PO number, and shows an editable preview.
2. Python rules verify it: duplicate, unknown vendor, missing fields, PO mismatch, a jump of more than 20% over the vendor's last invoice, and due date versus payment terms.
3. The invoice and any issues are saved to SQLite. Invoices with problems are **flagged, never auto-approved**.
4. The event is retained in Hindsight.
5. If there are findings, the app recalls past issues for that vendor and Groq explains the result, naming exactly what it was checked against.

## The moment memory pays off

Here is the demo that shows the idea:

- **Invoice 1** from ABC Electronics for Rs.50,000 matches its PO. Clean.
- **Invoice 2** arrives for Rs.65,000 against the same PO. The app flags an amount mismatch and an unusual increase.
- The accountant checks with purchasing and records the resolution: *revised PO approved for 65,000*. That resolution is retained in memory.
- **Invoice 3** arrives with a similar mismatch. Before the accountant types anything, the app shows: *similar issue happened before*, with the earlier resolution.

That is the difference between a chatbot and an agent that learns. Hindsight's `retain`, `recall` and `reflect` map neatly onto it: retain the outcome, recall it when the problem returns, reflect to find patterns such as a vendor that repeatedly bills above the PO.

## Seven pages

Dashboard, Vendors, Invoice Upload, Verification, AI Assistant, Memory Center and Reports. The Memory Center makes the memory visible: what was retained, what was recalled, and what patterns Hindsight sees across vendors.

## What I learned

- **Keep the arithmetic out of the model.** Deterministic checks made the system trustworthy and easy to test. I wrote tests that replay the whole demo scenario.
- **Store outcomes, not conversations.** A memory like "mismatch resolved by revised PO" is far more useful than a transcript.
- **Design for failure.** If Hindsight or Groq is unavailable, the app still runs with local memory and rule-based explanations.
- **Keep a human in the loop.** The agent suggests; the accountant approves. Nothing is paid automatically.

## What's next

OCR for scanned invoices, email invoice intake, ERP integration and multi-user roles.

🔗 Code: https://github.com/aporishetti-glitch/VendorWise-AI
🎥 Demo: https://youtu.be/4fQGq_vzxPg

*Built with Python, SQLite, Hindsight, Groq and Streamlit. The demo uses fictional vendors and invoices only.*
