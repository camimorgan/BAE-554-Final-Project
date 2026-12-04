"""Summarize the 10 x 3 saved Hermes evaluation runs."""
import json
from pathlib import Path

from checks import CASES, ROOT, assess


def main():
    totals = {name: [0, 0] for name in ("check_scaling", "check_baking_guidance", "check_escalation", "check_substitution", "overall")}
    raw_total = baseline_total = 0
    for case_id in CASES:
        counts = {name: [0, 0] for name in totals}
        for repeat in (1, 2, 3):
            path = ROOT / "traces" / f"{case_id}_{repeat}.json"
            trace = json.loads(path.read_text(encoding="utf-8"))
            assert trace["model"] == "llama3.2:1b" and trace["status"] == "ok", path
            assert trace.get("harness_version") == "calculator-gated-v1", path
            raw_total += assess({key: value for key, value in trace.items() if key != "delivered_answer"})["overall"]
            baseline_path = ROOT / "traces" / "baseline" / path.name
            baseline_total += assess(json.loads(baseline_path.read_text(encoding="utf-8")))["overall"]
            for name, result in assess(trace).items():
                if result is not None:
                    counts[name][0] += bool(result)
                    counts[name][1] += 1
                    totals[name][0] += bool(result)
                    totals[name][1] += 1
        print(case_id, counts)
    print("TOTAL", totals)
    print(f"Raw Hermes: {raw_total}/30; guarded delivery: {totals['overall'][0]}/30; baseline: {baseline_total}/30")


if __name__ == "__main__":
    main()
