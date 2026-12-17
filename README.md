# VendorWise AI
An AI That Remembers Every Vendor and Learns From Every Invoice.

Stack: Python + SQLite + Hindsight (memory) + Groq (AI) + Streamlit

## Run
```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env      (then add your keys)
streamlit run app.py
```
## Tests
```
python test_backend.py
python test_workflow.py
```
## Demo flow
1. Dashboard -> Load demo vendors + PO-100
2. Invoices -> upload sample_invoices/INV001.pdf (clean)
3. Upload INV002.pdf -> Amount Mismatch + Amount Increase
4. Verification -> record resolution (retained in Hindsight)
5. Upload INV003.pdf -> AI recalls previous resolution
6. Memory Center -> Reflect on recurring problems
