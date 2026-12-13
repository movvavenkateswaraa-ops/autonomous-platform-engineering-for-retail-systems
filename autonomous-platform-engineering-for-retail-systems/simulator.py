"""Simulated retail platform: microservices + store inventory with random faults."""
import random
from dataclasses import dataclass, field

FAULTS = ["crash", "memory_leak", "bad_deploy", "traffic_spike"]


@dataclass
class Service:
    name: str
    base_latency_ms: float = 80.0
    replicas: int = 2
    version: str = "v1"
    prev_version: str = "v1"
    base_load: float = 120.0          # requests/sec
    fault: str | None = None
    leak_level: float = 0.0
    load: float = 0.0
    restarts: int = 0

    CAPACITY_PER_REPLICA = 100.0

    def tick(self, rng: random.Random):
        self.load = self.base_load * rng.uniform(0.9, 1.1)
        if self.fault == "traffic_spike":
            self.load *= 3
        if self.fault == "memory_leak":
            self.leak_level += 0.15

    def metrics(self) -> dict:
        if self.fault == "crash":
            return {"service": self.name, "latency_ms": 0.0, "error_rate": 100.0,
                    "utilization": 0.0, "replicas": self.replicas, "version": self.version}
        util = self.load / (self.replicas * self.CAPACITY_PER_REPLICA)
        latency = self.base_latency_ms * (1 + max(0.0, util - 0.7) * 4) * (1 + self.leak_level)
        errors = 0.5 + max(0.0, util - 1.0) * 20
        if self.fault == "bad_deploy":
            errors += 15
        return {"service": self.name, "latency_ms": round(latency, 1),
                "error_rate": round(errors, 2), "utilization": round(util, 2),
                "replicas": self.replicas, "version": self.version}


class RetailPlatform:
    SERVICES = ["pos", "catalog", "checkout", "payments", "inventory-api"]
    SKUS = {"milk": 60, "bread": 80, "coffee": 50, "rice": 120, "soap": 40}

    def __init__(self, seed: int = 7, fault_prob: float = 0.10):
        self.rng = random.Random(seed)
        self.fault_prob = fault_prob
        self.time = 0
        self.services = {n: Service(n) for n in self.SERVICES}
        self.stock = dict(self.SKUS)
        self.pending_orders: dict[str, int] = {}

    def tick(self):
        self.time += 1
        if self.rng.random() < self.fault_prob:
            svc = self.rng.choice(list(self.services.values()))
            if svc.fault is None:
                svc.fault = self.rng.choice(FAULTS)
                if svc.fault == "bad_deploy":
                    svc.prev_version, svc.version = svc.version, f"v{int(svc.version[1:]) + 1}"
        for svc in self.services.values():
            svc.tick(self.rng)
        for sku in self.stock:                       # simulate store sales
            self.stock[sku] = max(0, self.stock[sku] - self.rng.randint(0, 12))
        for sku, qty in list(self.pending_orders.items()):   # supplier delivery
            self.stock[sku] += qty
            del self.pending_orders[sku]

    def collect_metrics(self) -> dict:
        return {"time": self.time,
                "services": [s.metrics() for s in self.services.values()],
                "stock": dict(self.stock)}
