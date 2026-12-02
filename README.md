# Chocolate Chip Cookie Batch Planner

**BAE 554 Final Project · Fall 2026 · Cambria Morgan**

A Hermes baking assistant helps home bakers adapt a fixed chocolate chip cookie recipe to the number of cookies they need.

---

## 1. Task

**Task:** The agent adapts a chocolate chip cookie recipe that makes about 36 two-tablespoon cookies. A user can request a specific count, half a batch, or another multiplier. The agent uses a Python script for exact ingredient scaling, then explains practical measurements, fractional eggs, baking steps, and the approximate yield.

**User:** A home baker or small food-service worker who needs a different batch size while keeping the original recipe's proportions and baking guidance.

**Why an agent:** The calculation is deterministic, but requests vary. A baker may ask for a count, a multiplier, a different scoop size, a substitution, or help with dough texture. The agent interprets the request, calls the calculator when appropriate, presents a usable recipe, and recognizes when it lacks enough information or cannot establish allergy safety. The script alone cannot handle those conversations.

**Done criterion:** Every ingredient matches the requested scale factor; the stated yield uses the specified scoop size; and a full recipe includes 375°F (190°C), approximately 8–10 minutes, and the barely-browning cue. Ambiguous or unsafe requests lead to a clarifying question rather than an unsupported answer.

## 2. Agent and model

| Item | Your answer |
|---|---|
| Harness | Hermes Agent |
| Model | `qwen3.5:4b` through Ollama |
| Size | 4.2B parameters, as reported by the local Ollama manifest |
| Quantization | `Q4_K_M`, as reported by the local Ollama manifest |
| Runs on | My Windows laptop; Hermes points to a local Ollama endpoint |

**Why this model:** I chose a locally available 4B-class model so the recipe assistant can run on my laptop without sending baking requests to a cloud model. Hermes is configured to use this model by default, and preliminary Hermes sessions show it responding to cookie-recipe prompts. The smaller quantized model is a practical choice for short requests and recipe explanations, while the Python script handles arithmetic that should not depend on language-model accuracy. This is a design rationale, not a measured speed or reliability comparison; the repeated evaluation in Section 5 will establish how consistently the agent selects the skill, calls the script, and handles exceptions.

## 3. Skill

- **Skill file:** [`skill/SKILL.md`](skill/SKILL.md)
- **Triggers when:** Someone asks for this chocolate chip cookie recipe, a different yield or multiplier, baking help, or a substitution for it.
- **Should not trigger when:** Someone asks for an unrelated recipe, such as banana bread, or for general nutrition advice.
- **Stops and asks a person when:** The requested count or multiplier is missing, ambiguous, zero, or negative; or the user needs assurance that an ingredient or substitution is safe for an allergy or dietary restriction.
- **Scripts and references:** [`skill/scripts/scale_recipe.py`](skill/scripts/scale_recipe.py) calculates the quantities from the 36-cookie base recipe. No separate reference file is used.

## 4. Tools and autonomy

| Tool or action | What it does | Built-in or custom | Autonomy level | Why this level |
|---|---|---|---|---|
| Hermes skill loading | Loads the recipe and its operating rules when the request matches | Built-in | Autonomous | Reading instructions has no external side effect and is needed to answer consistently. |
| Hermes terminal | Runs the local scaling script with a count or multiplier | Built-in | Autonomous | The command performs a local calculation and does not alter files or send data elsewhere. |
| `scale_recipe.py` | Computes the scale factor and all ingredient amounts using exact fractions | Custom script in `skill/scripts/` | Autonomous | Deterministic arithmetic is safer and easier to check than model-only calculation. |
| Recipe or substitution recommendation | Presents baking guidance for a person to follow | Agent action | Suggest-only | The baker decides whether to use the recipe or change ingredients. |
| Clarification or allergy-safety handoff | Stops scaling an invalid request or avoids an unverified safety claim | Agent action | Ask-before-acting | A person must supply a positive amount or verify the relevant product label. |

## 5. Evaluation
> 200–400 words plus the results table. Code goes in [`eval/`](eval/); saved runs in [`traces/`](traces/).

**How I ran the cases:** [Through Hermes (batch or scripted) or a notebook that reproduces the agent with my skill text and tools. Model(s), temperature, number of repeats.]

**Test cases:** [Where they are, e.g., `eval/cases.json`. Total cases; which are edge cases; which should escalate or refuse.]

**Programmatic checks:**

| Check | What it tests | Returns None when | Tested on (pass / fail example) |
|---|---|---|---|
| [check_name] | [question it answers] | [cases it doesn't apply to] | [which hand-built runs] |
| [check_name] | | | |

**Results** (passes / runs for each case; mark inconsistent cases with `!`):

| Case | Type | [Check 1] | [Check 2] | Overall |
|---|---|---|---|---|
| [case id] | [normal / edge / escalate] | [3/3] | [2/3 !] | [reliable / inconsistent / always fails] |

**Summary:** [Overall pass rates. Which cases are reliable, always failing, or inconsistent? Did any check disagree with your own judgment after reading a trace?]

## 6. Failure discussion
> 250–450 words.

### Failure 1: [case id]
- **Trace:** [link to the trace file in `traces/`]
- **What the model saw:** [the relevant context: question, skill text, tool results]
- **What it did:** [the call or answer]
- **Step that broke:** [tool choice / arguments / grounding / escalation], because [reason]

### Failure 2: [case id]
- **Trace:** [link]
- **What the model saw:**
- **What it did:**
- **Step that broke:**

### Change I made
[What you changed (skill text, tool description, check, model), the evidence that prompted it, and the before/after result.]

### Peer testing (12/2)
[Who tested it, the cases they wrote, what happened, and what you learned.]

## 7. Variability and safety
> 200–350 words.

**Unusual or poor-quality inputs:** [Examples you tested and how the agent handled them.]

**Escalation:** [When it hands off to a person, and how.]

**Not allowed to do, and how that's enforced:** [Toolsets, approvals, or checks. Instructions alone are not enforcement.]

**Prompt-injection risk:** [Where untrusted text enters, what it could make the agent do, and your mitigation.]

## 8. Physical-systems reflection
> 300–500 words total. Imagine your agent directing a robot, drone, sampler, pump, or dosing device. Use the robot stack from 11/30.

### 8.1 Harness responsibilities and rate
[What your agent would handle, and how often it would need to act.]

### 8.2 Lower layer
[What a VLA or classical controller would handle, and why your agent shouldn't.]

### 8.3 World model
[What you'd need a world model to predict before acting.]

### 8.4 Success detection and escalation
[How the system would know it succeeded, and when it would stop and escalate.]

## 9. How to run
> Short. Someone else should be able to reproduce your results.

```bash
# 1. Install and pull the model
[commands]

# 2. Install the skill and tools into Hermes
[commands]

# 3. Run the evaluation
[commands]
```

## Repository contents

| Folder | Contents |
|---|---|
| `skill/` | SKILL.md, scripts/, references/ |
| `tools/` | Tool code |
| `config/` | Copy of my Hermes configuration, secrets removed |
| `eval/` | Test cases, checks, checker tests, and the notebook or scripts that run them |
| `traces/` | Saved runs (JSON or JSONL) |
