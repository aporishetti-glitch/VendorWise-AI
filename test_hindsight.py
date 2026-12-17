from services import hindsight_service as hs

print("Testing Hindsight AI...")

print("\n1. RETAIN TEST")

saved = hs.retain(
    "ABC Electronics invoice INV001 had an amount mismatch. "
    "Accountant verified the purchase order and resolved it."
)

print("Retain result:", saved)

print("\n2. RECALL TEST")

memory = hs.recall(
    "What happened with ABC Electronics previous invoice?"
)

print("Recall result:", memory)

print("\n3. REFLECT TEST")

insight = hs.reflect(
    "Summarize ABC Electronics invoice issues and resolutions."
)

print("Reflect result:", insight)

print("\nTesting completed!")