"""Groq: explanations and summaries only. Numbers/checks come from Python rules."""
import os
from dotenv import load_dotenv
load_dotenv()

MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

def available():
    k = os.getenv("GROQ_API_KEY", "")
    return bool(k) and "your_" not in k

def ask(system, user):
    if not available():
        return "(AI unavailable: GROQ_API_KEY not set)"
    try:
        from groq import Groq
        r = Groq(api_key=os.getenv("GROQ_API_KEY")).chat.completions.create(
            model=MODEL, temperature=0.3,
            messages=[{"role": "system", "content": system}, {"role": "user", "content": user}])
        return r.choices[0].message.content
    except Exception as e:
        return f"(AI unavailable: {e})"

def explain_findings(invoice, findings, memories):
    system = ("You are an accounts-payable assistant. Explain the verification findings to an accountant "
              "in simple words. Use ONLY the given findings and memories. Do not invent numbers. "
              "Never approve payments; the accountant decides.")
    user = f"Invoice: {invoice}\nFindings: {findings}\nPast memories: {memories or 'none'}"
    return ask(system, user)

def answer_question(question, db_context, memories):
    system = "Answer the accountant's question using ONLY the database context and memories provided."
    return ask(system, f"Question: {question}\nDatabase: {db_context}\nMemories: {memories or 'none'}")
