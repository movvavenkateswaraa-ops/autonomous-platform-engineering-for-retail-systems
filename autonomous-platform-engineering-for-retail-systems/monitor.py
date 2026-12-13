"""Monitor: turns raw metrics into incidents using simple SLO thresholds."""
from dataclasses import dataclass

THRESHOLDS = {"latency_ms": 250.0, "error_rate": 5.0, "utilization": 0.85}
LOW_STOCK = 25


@dataclass
class Incident:
    kind: str          # crashed | high_errors | high_latency | overloaded | low_stock
    target: str        # service name or SKU
    detail: str
    version: str = ""


def detect(metrics: dict) -> list[Incident]:
    found = []
    for m in metrics["services"]:
        n = m["service"]
        if m["error_rate"] >= 100:
            found.append(Incident("crashed", n, "service not responding"))
        elif m["utilization"] > THRESHOLDS["utilization"]:
            found.append(Incident("overloaded", n, f"utilization {m['utilization']:.0%}"))
        elif m["error_rate"] > THRESHOLDS["error_rate"]:
            found.append(Incident("high_errors", n, f"error rate {m['error_rate']}%", m["version"]))
        elif m["latency_ms"] > THRESHOLDS["latency_ms"]:
            found.append(Incident("high_latency", n, f"latency {m['latency_ms']}ms"))
    for sku, qty in metrics["stock"].items():
        if qty < LOW_STOCK:
            found.append(Incident("low_stock", sku, f"only {qty} units left"))
    return found
