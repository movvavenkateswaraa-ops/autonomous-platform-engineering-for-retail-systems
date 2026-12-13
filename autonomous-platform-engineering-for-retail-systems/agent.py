"""Remediation agent: maps incidents to automated runbook actions and logs them."""
from monitor import Incident
from simulator import RetailPlatform


class RemediationAgent:
    def __init__(self, platform: RetailPlatform, reorder_qty: int = 100):
        self.p = platform
        self.reorder_qty = reorder_qty
        self.actions: list[str] = []
        self.handlers = {
            "crashed": self.restart,
            "high_latency": self.restart,       # leak / degradation -> restart clears it
            "high_errors": self.rollback,
            "overloaded": self.scale_out,
            "low_stock": self.reorder,
        }

    def handle(self, inc: Incident) -> str | None:
        handler = self.handlers.get(inc.kind)
        if not handler:
            return None
        msg = handler(inc)
        self.actions.append(msg)
        return msg

    def restart(self, inc):
        s = self.p.services[inc.target]
        s.fault, s.leak_level = None, 0.0
        s.restarts += 1
        return f"RESTART {inc.target} ({inc.detail})"

    def rollback(self, inc):
        s = self.p.services[inc.target]
        bad, s.version = s.version, s.prev_version
        s.fault = None
        return f"ROLLBACK {inc.target} {bad} -> {s.version} ({inc.detail})"

    def scale_out(self, inc):
        s = self.p.services[inc.target]
        s.replicas += 2
        s.fault = None if s.fault == "traffic_spike" else s.fault
        return f"SCALE {inc.target} to {s.replicas} replicas ({inc.detail})"

    def reorder(self, inc):
        if inc.target in self.p.pending_orders:
            return None
        self.p.pending_orders[inc.target] = self.reorder_qty
        return f"REORDER {self.reorder_qty} x {inc.target} ({inc.detail})"
