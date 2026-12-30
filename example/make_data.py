"""Write the synthetic request log used by the example. No real system or data is involved."""

import csv
import random
from pathlib import Path

TIMEOUT_MS = 3000

rng = random.Random(7)
rows = []
for release, typical, slow_share in (("v1", 420, 0.06), ("v2", 405, 0.19)):
    for i in range(2000):
        slow = rng.random() < slow_share
        latency = rng.gauss(3400 if slow else typical, 500 if slow else 90)
        timed_out = latency >= TIMEOUT_MS
        rows.append({"release": release, "request_id": f"{release}-{i:04d}",
                     "status": "timeout" if timed_out else "ok",
                     "latency_ms": "" if timed_out else round(max(latency, 40))})

with (Path(__file__).parent / "requests.csv").open("w", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
