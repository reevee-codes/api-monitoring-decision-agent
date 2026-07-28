# Chaos Engineering Scenarios

Each scenario is injected via `--chaos <value>`. All endpoints are affected equally.
Injection happens _after_ real HTTP checks, so real latency is replaced by the scenario value.

| Scenario | `--chaos` value | Pattern |
|---|---|---|
| None | `none` | No injection — real API responses pass through unchanged |
| Flapping | `flapping` | Alternates OK → ERROR → OK → ERROR every step |
| Gradual Degradation | `degradation` | Latency 100ms→2000ms; TIMEOUT after step 4, ERROR after step 7 |
| Intermittent Timeout | `intermittent` | 30% chance of TIMEOUT per check (seed=42, reproducible) |
| Persistent Error | `persistent` | ERROR for steps 1–5, then OK (configurable via `persistent_steps`) |
| Spike | `spike` | Single ERROR at step 3, all other steps OK |

## Usage

```bash
python main.py                        # no chaos
python main.py --chaos flapping
python main.py --chaos degradation
python main.py --chaos intermittent
python main.py --chaos persistent
python main.py --chaos spike
```

## What to look for in the eval report

- **Flapping** → agent should quickly reach ALERT then oscillate
- **Degradation** → expect RETRY → ALERT → ESCALATE progression
- **Intermittent** → LLM vs Rules disagreements (probabilistic vs deterministic)
- **Persistent** → measures time-to-ESCALATE (should be ≤ 3 steps)
- **Spike** → agent should not over-react; IGNORE/RETRY after the spike resolves
