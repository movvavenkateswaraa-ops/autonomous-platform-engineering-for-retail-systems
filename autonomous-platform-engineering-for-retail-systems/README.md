# Autonomous Platform Engineering for Retail Systems

A small, dependency-free Python base project. It simulates a retail platform
(POS, catalog, checkout, payments, inventory API, store stock) that suffers random
faults, and an autonomous agent that detects and fixes them without a human.

## Loop
observe (simulator.py) -> detect (monitor.py) -> remediate (agent.py)

| Incident | Automated action |
|---|---|
| service crashed | restart |
| high latency (memory leak) | restart |
| high error rate after deploy | rollback to previous version |
| overloaded (traffic spike) | scale out replicas |
| low stock | auto-reorder from supplier |

## Run
    python main.py                 # autonomous mode
    python main.py --no-agent      # monitor only, compare the difference
    python main.py --ticks 300 --seed 3 --fault-prob 0.2

Requires Python 3.10+.

## Extend
Add new runbooks in `agent.py`'s `handlers`, new checks in `monitor.py`, or swap the
simulator for real metrics (Prometheus, Datadog) and real actions (kubectl, CI/CD APIs).
An LLM can replace the rule-based `handlers` to diagnose unseen incidents.
