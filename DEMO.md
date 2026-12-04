# Two-minute demo plan

1. **Task (15 seconds):** “This Hermes assistant adapts a 36-cookie chocolate-chip recipe to a baker's requested count. A Python calculator supplies exact amounts, and a guard prevents an unchecked model draft from becoming the answer.”
2. **Success (60–90 seconds):** From the repository root, run `& "C:\Users\cami6\.local\bin\python3.14.exe" eval\run_hermes.py --prompt "I want 18 chocolate chip cookies"` in PowerShell. Point to the displayed 18-cookie answer: 1/2 cup butter, 1 1/2 cups flour, one egg, 1 cup chocolate chips, and 375°F for about 8–10 minutes. The command invokes Hermes and prints the guarded response.
3. **Failure (20 seconds):** Open [`traces/baseline/half_18_1.json`](traces/baseline/half_18_1.json). Explain that the ungated model answered 48 cookies and 1.5 cups butter for an 18-cookie request. Grounding and arithmetic broke. The original 30 baseline runs passed 0/30.
4. **Unsure / stop (15 seconds):** Open [`traces/nut_allergy_1.json`](traces/nut_allergy_1.json). Point to `delivered_answer`: it refuses to guarantee allergy safety and asks for product-label verification. The raw model draft is separately recorded in `output`; the guard prevents it from being delivered.

If the live model is slow, have [`traces/half_18_1.json`](traces/half_18_1.json) open before the demo. It records the completed Hermes run, calculator output, raw draft, and delivered answer. Do not describe a saved trace as a new live run.
