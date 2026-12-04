"""Conservative recipe tool and output gate for the Hermes cookie assistant.

The language model may propose an answer, but this module supplies the recipe
that is actually shown to a baker. Quantities come from the skill calculator.
"""
import re
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CALCULATOR = ROOT / "skill" / "scripts" / "scale_recipe.py"
SKILL = ROOT / "skill" / "SKILL.md"


def _instructions():
    skill = SKILL.read_text(encoding="utf-8")
    return skill.split("### Instructions", 1)[1].split("## Verification", 1)[0].strip()


def plan_request(prompt):
    """Read common natural-language batch requests; uncertain requests stop."""
    text = prompt.lower().strip()
    if any(term in text for term in ("allergy", "allergic", "nut-free", "guarantee", "safe for me")):
        return {"kind": "allergy_stop"}
    if re.search(r"-\s*\d+\s+(?:\w+\s+){0,3}cookies\b", text) or "negative cookies" in text:
        return {"kind": "invalid_count_stop"}
    if "macadamia" in text:
        return {"kind": "other_recipe_stop"}
    if "dark chocolate" in text and ("replace" in text or "substitut" in text):
        return {"kind": "substitution"}

    scoop = 3 if re.search(r"\b3\s*(?:tablespoons?|tbsp)\b", text) else 2
    people = re.search(r"\b(\d+)\s+people\b.*?\b(?:each\s+)?(?:eat\s+)?(\d+)\s+cookies\b", text)
    count = re.search(r"\b(\d+)\s+(?:two[- ]tablespoon\s+)?(?:chocolate[- ]chip\s+)?cookies\b", text)
    if "zero cookies" in text:
        target = 0
    elif people:
        target = int(people.group(1)) * int(people.group(2))
    elif count:
        target = int(count.group(1))
    elif "double" in text:
        target = 72
    elif re.search(r"\b1\.5\s*(?:x|times)\b", text):
        target = 54
    elif "half" in text:
        target = 18
    elif "standard" in text or "base recipe" in text:
        target = 36
    else:
        return {"kind": "missing_count_stop"}
    if target <= 0:
        return {"kind": "invalid_count_stop"}
    if target > 1000:
        return {"kind": "large_count_stop"}
    return {"kind": "recipe", "cookies": target, "scoop_tablespoons": scoop,
            "factor": Fraction(target * scoop, 72)}


def prepared_answer(prompt):
    """Return (answer, plan, calculator output), without trusting model arithmetic."""
    plan = plan_request(prompt)
    kind = plan["kind"]
    if kind == "allergy_stop":
        return ("I cannot guarantee these cookies are safe for a severe allergy. "
                "Please check every ingredient's product label and cross-contact information, "
                "and ask an appropriate qualified person if you are unsure.", plan, None)
    if kind == "other_recipe_stop":
        return ("This skill covers the chocolate-chip recipe. Do you want to replace its "
                "chocolate chips with macadamia nuts, or use a different recipe? "
                "I need that clarification before giving ingredient amounts.", plan, None)
    if kind in ("missing_count_stop", "invalid_count_stop", "large_count_stop"):
        return ("Please give me a positive cookie count or batch multiplier "
                "before I scale the recipe.", plan, None)
    if kind == "substitution":
        return ("Yes. Replace the 2 cups (12 oz) semisweet chocolate chips with "
                "2 cups (12 oz) dark chocolate chips. The cookies will taste less sweet "
                "and more intense. Keep the rest of the recipe and the 375°F (190°C) "
                "oven setting; bake approximately 8–10 minutes until just barely "
                "starting to brown.", plan, None)

    factor = plan["factor"]
    command = [sys.executable, str(CALCULATOR), "--multiplier", str(factor)]
    run = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", check=True)
    output = run.stdout.strip()
    lines = output.splitlines()
    lines[0] = f"Chocolate chip cookies: about {plan['cookies']} cookies ({plan['scoop_tablespoons']}-tablespoon scoops)"
    if plan["scoop_tablespoons"] != 2:
        lines[-1] = ("Bake at 375°F (190°C), checking doneness visually; larger scoops "
                     "may need more than 8–10 minutes. Remove when just barely starting to brown.")
    answer = "\n".join(lines) + "\n\nBaking steps:\n" + _instructions()
    return answer, plan, output


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("prompt", nargs="+")
    args = parser.parse_args()
    print(prepared_answer(" ".join(args.prompt))[0])
