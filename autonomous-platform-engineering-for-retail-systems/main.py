"""Run the autonomous platform-engineering loop: observe -> detect -> remediate."""
import argparse

from agent import RemediationAgent
from monitor import detect
from simulator import RetailPlatform


def run(ticks: int, seed: int, autonomous: bool, fault_prob: float):
    platform = RetailPlatform(seed=seed, fault_prob=fault_prob)
    agent = RemediationAgent(platform)
    incident_ticks = 0
    total_incidents = 0
    for _ in range(ticks):
        platform.tick()
        incidents = detect(platform.collect_metrics())
        if incidents:
            incident_ticks += 1
            total_incidents += len(incidents)
        for inc in incidents:
            if autonomous:
                msg = agent.handle(inc)
                if msg:
                    print(f"[t={platform.time:03d}] {inc.kind.upper():<13} {inc.target:<14} -> {msg}")
            else:
                print(f"[t={platform.time:03d}] {inc.kind.upper():<13} {inc.target:<14} {inc.detail} (manual fix needed)")
    uptime = 100 * (1 - incident_ticks / ticks)
    print("\n=== Summary ===")
    print(f"Mode: {'autonomous' if autonomous else 'monitor-only'} | ticks: {ticks}")
    print(f"Incident detections: {total_incidents} | healthy ticks: {uptime:.1f}%")
    print(f"Automated actions taken: {len(agent.actions)}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Autonomous Platform Engineering for Retail Systems")
    ap.add_argument("--ticks", type=int, default=100)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--fault-prob", type=float, default=0.10)
    ap.add_argument("--no-agent", action="store_true", help="monitor only, no auto-remediation")
    a = ap.parse_args()
    run(a.ticks, a.seed, not a.no_agent, a.fault_prob)
