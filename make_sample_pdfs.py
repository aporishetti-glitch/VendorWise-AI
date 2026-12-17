"""Creates 3 demo invoice PDFs in sample_invoices/ (run once)."""
def make_pdf(path, lines):
    content = "BT /F1 12 Tf 50 750 Td 18 TL\n" + "\n".join(f"({l}) Tj T*" for l in lines) + "\nET"
    objs = ["<< /Type /Catalog /Pages 2 0 R >>", "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
            "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
            f"<< /Length {len(content)} >>\nstream\n{content}\nendstream",
            "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
    out, offs = "%PDF-1.4\n", []
    for i, o in enumerate(objs, 1):
        offs.append(len(out)); out += f"{i} 0 obj\n{o}\nendobj\n"
    x = len(out)
    out += f"xref\n0 {len(objs)+1}\n0000000000 65535 f \n" + "".join(f"{o:010d} 00000 n \n" for o in offs)
    out += f"trailer\n<< /Size {len(objs)+1} /Root 1 0 R >>\nstartxref\n{x}\n%%EOF"
    open(path, "wb").write(out.encode("latin-1"))

for no, idate, due, amt in [("INV001", "2026-12-01", "2026-12-31", 50000), ("INV002", "2026-12-10", "2027-01-09", 65000), ("INV003", "2026-12-15", "2027-01-14", 65000)]:
    make_pdf(f"sample_invoices/{no}.pdf", ["INVOICE", f"Invoice No: {no}", "Vendor: ABC Electronics", f"Invoice Date: {idate}",
             f"Due Date: {due}", "PO Number: PO-100", f"GST: Rs. {int(amt*0.18)}", f"Total Amount: Rs. {amt}"])
print("sample PDFs created")
