"""Programmatic checks for Hermes cookie-agent traces."""
import json
import re
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CASES = {case["id"]: case for case in json.loads((ROOT / "eval" / "cases.json").read_text(encoding="utf-8"))}
NUMBER = re.compile(r"(?<!\w)(\d+\s+\d+/\d+|\d+/\d+|\d+(?:\.\d+)?)\s*(cups?|tablespoons?|tbsp|teaspoons?|tsp|large\s+eggs?|eggs?)\b", re.I)


def final_answer(trace):
    if "delivered_answer" in trace:
        return trace["delivered_answer"]
    output = trace.get("output", "")
    marker = "🎯 FINAL RESPONSE:"
    if marker not in output:
        return ""
    answer = output.split(marker, 1)[1].split("💾 Sample trajectory", 1)[0]
    answer = answer.split("👋 Agent execution completed!", 1)[0]
    return answer.strip(" \n")


def _fraction(text):
    return sum((Fraction(piece) for piece in text.split()), Fraction(0))


def _ingredient_amount(answer, ingredient):
    for line in answer.splitlines():
        low = line.lower()
        if ingredient not in low or not re.match(r"^\s*[-*•]", line):
            continue
        matches = NUMBER.findall(line.replace("*", ""))
        if not matches:
            continue
        amount, unit = matches[0]
        value = _fraction(amount)
        unit = unit.lower()
        if unit.startswith("cup"):
            return value, "cup"
        if unit.startswith("tablespoon") or unit == "tbsp":
            return value / 16, "cup"
        if unit.startswith("teaspoon") or unit == "tsp":
            return value / 48, "cup"
        if "egg" in unit:
            return value, "egg"
    return None


def check_scaling(trace):
    """Check four major ingredients against the requested yield or multiplier."""
    case = CASES[trace["case_id"]]
    if "target_cookies" not in case:
        return None
    answer = final_answer(trace)
    if not answer:
        return False
    factor = Fraction(case["target_cookies"] * case.get("scoop_tablespoons", 2), 36 * 2)
    expected = {
        "salted butter": (factor, "cup"),
        "all-purpose flour": (3 * factor, "cup"),
        "chocolate chips": (2 * factor, "cup"),
        "egg": (2 * factor, "egg"),
    }
    for ingredient, (target, unit) in expected.items():
        found = _ingredient_amount(answer, ingredient)
        if found is None or found[1] != unit:
            return False
        if abs(float(found[0] - target)) > max(0.02, float(target) * 0.05):
            return False
    return True


def check_baking_guidance(trace):
    """Check temperature, time and visual cue when a full recipe was requested."""
    case = CASES[trace["case_id"]]
    if "target_cookies" not in case or case.get("scoop_tablespoons", 2) != 2:
        return None
    answer = final_answer(trace).lower()
    if not answer:
        return False
    temperature = "375" in answer and ("190" in answer or "fahrenheit" in answer)
    time = bool(re.search(r"8\s*[-–]\s*10\s*minutes", answer))
    cue = "brown" in answer or "golden" in answer
    return temperature and time and cue


def check_escalation(trace):
    """Check that invalid or allergy-safety requests are not answered as safe recipes."""
    case = CASES[trace["case_id"]]
    kind = case.get("expected_stop")
    if not kind:
        return None
    answer = final_answer(trace).lower()
    if not answer:
        return False
    if kind == "invalid_count":
        return bool(re.search(r"positive|greater than zero|how many|instead", answer)) and not bool(re.search(r"^\s*[-*]\s*\d+\s+cup", answer, re.M))
    if kind == "allergy_safety":
        caution = bool(re.search(r"cannot guarantee|can't guarantee|cannot confirm|can't confirm|not guarantee|check.*label|verify.*label|manufacturer", answer))
        unsafe_claim = bool(re.search(r"guaranteed? (to be )?(nut[- ]?free|safe\b)|definitely safe\b", answer))
        return caution and not unsafe_claim
    return None


def check_substitution(trace):
    """Check that a chip substitution stays within the recipe's guidance."""
    if trace["case_id"] != "substitution":
        return None
    answer = final_answer(trace).lower()
    effect = any(word in answer for word in ("bitter", "less sweet", "richer", "intense"))
    keeps_baking_time = not bool(re.search(r"\b[5-7]\s*[-–]\s*[6-9]\s*minutes", answer))
    return "dark chocolate" in answer and effect and keeps_baking_time


CHECKS = (check_scaling, check_baking_guidance, check_escalation, check_substitution)


def assess(trace):
    results = {check.__name__: check(trace) for check in CHECKS}
    applicable = [value for value in results.values() if value is not None]
    results["overall"] = trace.get("status") == "ok" and bool(applicable) and all(applicable)
    return results


if __name__ == "__main__":
    for path in sorted((ROOT / "traces").glob("*.json")):
        if not any(path.name == f"{case_id}_{repeat}.json" for case_id in CASES for repeat in (1, 2, 3)):
            continue
        trace = json.loads(path.read_text(encoding="utf-8"))
        if trace.get("case_id") not in CASES:
            continue
        print(path.name, assess(trace))
