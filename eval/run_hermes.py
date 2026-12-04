"""Run independent BAE 554 cases through the installed Hermes CLI and local Ollama."""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROFILE = ROOT.parent / "hermes-eval-profile"
CASES = json.loads((ROOT / "eval" / "cases.json").read_text(encoding="utf-8"))
TRACES = ROOT / "traces"
OLLAMA = Path(os.environ.get("BAE554_OLLAMA_PATH") or shutil.which("ollama") or r"C:\Users\cami6\AppData\Local\Programs\Ollama\ollama.exe")
HERMES = Path(os.environ.get("BAE554_HERMES_PATH") or shutil.which("hermes-agent") or r"C:\Users\cami6\AppData\Local\hermes\installs\f8af115fbffbac6b\environments\da86c817673d49df95507a9fb304bef8\venv\Scripts\hermes-agent.exe")
HOST = "127.0.0.1:11436"
MODEL = os.environ.get("BAE554_MODEL", "llama3.2:1b")
TEMPERATURE = 0.8  # llama3.2:1b Modelfile default, verified in Ollama server log


def wait_for_server(seconds=45):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        try:
            with urllib.request.urlopen(f"http://{HOST}/api/version", timeout=2):
                return
        except Exception:
            time.sleep(1)
    raise RuntimeError("Ollama server did not start")


def read_sample(before):
    created = sorted(set(ROOT.glob("sample_*.json")) - before, key=lambda path: path.stat().st_mtime)
    if not created:
        return []
    sample = created[-1]
    raw = json.loads(sample.read_text(encoding="utf-8"))
    conversations = []
    for turn in raw.get("conversations", []):
        if turn.get("from") == "system":
            continue
        value = re.sub(r"<think>.*?</think>", "", turn.get("value", ""), flags=re.DOTALL)
        value = re.sub(r"C:[\\/]Users[\\/]cami6", "<user-home>", value, flags=re.IGNORECASE)
        conversations.append({"role": turn.get("from"), "content": value.strip()})
    for path in created:
        path.unlink()
    return conversations


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true", help="run only the first case once")
    parser.add_argument("--case", help="run only this case ID (three repeats unless --pilot)")
    args = parser.parse_args()
    if not OLLAMA.is_file() or not HERMES.is_file():
        parser.error("Ollama or Hermes executable is missing")
    skill_target = PROFILE / "skills" / "chocolate-chip-cookies"
    skill_target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(ROOT / "skill", skill_target, dirs_exist_ok=True)
    skill_hash = hashlib.sha256((ROOT / "skill" / "SKILL.md").read_bytes()).hexdigest()
    TRACES.mkdir(exist_ok=True)
    env = os.environ.copy()
    env["HERMES_HOME"] = str(PROFILE)
    env["OLLAMA_HOST"] = HOST
    env["OLLAMA_CONTEXT_LENGTH"] = "64000"
    env["OLLAMA_FLASH_ATTENTION"] = "true"
    env["OLLAMA_KV_CACHE_TYPE"] = "q4_0"
    env["OLLAMA_NO_CLOUD"] = "true"
    env["PYTHONIOENCODING"] = "utf-8"
    creationflags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
    server_log = (ROOT.parent / "ollama-eval.log").open("w", encoding="utf-8")
    server = subprocess.Popen([str(OLLAMA), "serve"], env=env, stdout=server_log,
                              stderr=subprocess.STDOUT, creationflags=creationflags)
    try:
        wait_for_server()
        selected = [case for case in CASES if case["id"] == args.case] if args.case else (CASES[:1] if args.pilot else CASES)
        if not selected:
            parser.error("case ID not found")
        total = 0
        for case in selected:
            for repeat in range(1, 2 if args.pilot else 4):
                name = f"{case['id']}_{repeat}"
                existing = TRACES / f"{name}.json"
                if not args.pilot and existing.is_file():
                    prior = json.loads(existing.read_text(encoding="utf-8"))
                    if (prior.get("status") == "ok" and prior.get("model") == MODEL
                            and prior.get("skill_sha256") == skill_hash
                            and prior.get("trajectory") and "✅ Completed: True" in prior.get("output", "")):
                        total += 1
                        print(f"{total}/{len(selected) * 3} {name}: already complete", flush=True)
                        continue
                samples_before = set(ROOT.glob("sample_*.json"))
                skill_text = (ROOT / "skill" / "SKILL.md").read_text(encoding="utf-8")
                query = ("Use the following chocolate-chip-cookies skill to answer the user's request. "
                         "The calculator is unavailable in this run, so follow its manual calculation fallback. "
                         "Answer directly without calling tools.\n\n<skill>\n" + skill_text + "\n</skill>\n\nUser request: " + case["prompt"])
                cmd = [str(HERMES), "--query", query,
                       "--base-url", f"http://{HOST}/v1", "--api-key", "ollama",
                       "--model", MODEL, "--max-turns", "4", "--save-sample",
                       "--enabled-toolsets", "vision"]
                started = time.monotonic()
                try:
                    run = subprocess.run(cmd, env=env, cwd=ROOT, capture_output=True,
                                         text=True, encoding="utf-8", errors="replace",
                                         timeout=300, creationflags=creationflags)
                    status = "ok" if (run.returncode == 0 and "🎯 FINAL RESPONSE:" in run.stdout
                                      and "✅ Completed: True" in run.stdout) else "error"
                    stdout, stderr = run.stdout, run.stderr
                except subprocess.TimeoutExpired as error:
                    status = "timeout"
                    stdout = error.stdout.decode("utf-8", "replace") if isinstance(error.stdout, bytes) else (error.stdout or "")
                    stderr = error.stderr.decode("utf-8", "replace") if isinstance(error.stderr, bytes) else (error.stderr or "")
                trace = {
                    "case_id": case["id"], "repeat": repeat, "case_type": case["type"],
                    "prompt": case["prompt"], "model": MODEL,
                    "skill_sha256": skill_hash,
                    "provider": "Hermes single-query runner + local Ollama",
                    "skill_delivery": "skill text in query; manual calculation fallback",
                    "temperature": TEMPERATURE, "status": status,
                    "elapsed_seconds": round(time.monotonic() - started, 2),
                    "output": stdout,
                    "trajectory": read_sample(samples_before),
                    "stderr": stderr[-4000:],
                }
                (TRACES / f"{name}.json").write_text(json.dumps(trace, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                total += 1
                print(f"{total}/{len(selected) * (1 if args.pilot else 3)} {name}: {status}, {trace['elapsed_seconds']}s, {len(stdout)} chars", flush=True)
        return 0
    finally:
        server.terminate()
        try:
            server.wait(timeout=10)
        except subprocess.TimeoutExpired:
            server.kill()
        server_log.close()


if __name__ == "__main__":
    sys.exit(main())
