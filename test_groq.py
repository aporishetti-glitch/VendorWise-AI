from services import groq_service as ai

invoice = {
    "invoice_number": "INV001",
    "vendor_name": "ABC Electronics",
    "total_amount": 50000
}

findings = ["Amount Mismatch", "Amount Increase"]

memories = "Previous invoice amount was 45000."

print("Testing Invoice Explanation...")

result = ai.explain_findings(
    invoice,
    findings,
    memories
)

print(result)

print("\nTesting Accountant Questions...")

answer = ai.answer_question(
    "Why is this invoice flagged?",
    str(invoice),
    memories
)

print(answer)

print("\nAI TESTING COMPLETED!")