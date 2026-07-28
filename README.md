# API Monitoring Decision Agent

Autonomous AI agent that monitors multiple HTTP APIs simultaneously and makes intelligent decisions using an LLM as the decision layer, with deterministic rule-based fallback.

**This is NOT a chatbot.** The LLM returns only structured JSON decisions.

---

## Architecture

```
main.py
  └── Agent (agent_async.py)
        ├── observe()   → environment_async.py  — parallel HTTP checks
        ├── decide()    → decision/llm_decision.py  (fallback: rule-based)
        └── act()       → observability/logger.py + observability/db.py

eval/                   — metrics, ground truth, eval report
chaos/                  — injectable failure scenarios
api/                    — FastAPI REST API + web dashboard
static/index.html       — live monitoring dashboard
```

## Decision contract

**LLM input:**
```json
{ "ok_count": 3, "error_count": 0, "timeout_count": 0, "last_status": "OK", "latency_ms": 112.4 }
```

**LLM output (validated):**
```json
{ "decision": "IGNORE", "incident_type": "HEALTHY", "confidence": 0.95 }
```

Decisions: `RETRY` | `IGNORE` | `ALERT` | `ESCALATE`

If the LLM is unavailable, the agent falls back to deterministic rules automatically.

---

## Setup

### 1. Install dependencies

```bash
pip install httpx openai pyyaml fastapi uvicorn
```

### 2. Set OpenAI API key

**Windows:**
```powershell
setx OPENAI_API_KEY "sk-your-key"
```

**macOS / Linux:**
```bash
export OPENAI_API_KEY="sk-your-key"
```

If the key is missing or invalid → agent silently falls back to rule-based decisions.

---

## Run

### Loop mode (10 steps, then eval report)

```bash
python main.py
```

### API mode (FastAPI on port 8000 + live dashboard)

```bash
python main.py --mode api
```

Open **http://localhost:8000** in your browser.

### Chaos scenarios

```bash
python main.py --chaos flapping        # OK/ERROR alternating every step
python main.py --chaos degradation     # latency 100ms→2000ms, then TIMEOUT→ERROR
python main.py --chaos intermittent    # 30% random TIMEOUT
python main.py --chaos persistent      # ERROR for 5 steps, then OK
python main.py --chaos spike           # single ERROR at step 3

# Combine with API mode:
python main.py --mode api --chaos flapping
```

---

## API endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/` | Live dashboard (HTML) |
| `GET` | `/status` | Current agent state per endpoint |
| `GET` | `/history?n=20` | Last N decisions from SQLite |
| `GET` | `/metrics` | Accuracy, precision, recall, avg latency |
| `POST` | `/trigger` | Manually run one check cycle |

---

## Output files

| Path | Contents |
|------|----------|
| `logs/decisions.jsonl` | One JSON line per decision |
| `data/decisions.db` | SQLite — full decision history |
| `reports/eval_YYYY-MM-DD_HH-MM.txt` | Eval report after loop mode |

---

## Project status

See [PLAN.md](PLAN.md) for the full roadmap and completed phases.
