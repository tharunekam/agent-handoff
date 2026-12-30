from: researcher
to: reviewer
id: checkout-latency

## Claim
v2 is not shown to be faster than v1: its 12 ms lower median on successful requests (412 vs 424) comes with 2.85x the timeout rate (14.1% vs 4.95%), and with timeouts ranked as slowest the order flips (v2 436, v1 431).

## Evidence
A. Per release: rows, timeouts, median of ok, median of all rows with timeout = infinity
```
python3 -c "import csv,statistics as s;R=list(csv.DictReader(open('requests.csv')));[print(v,len(a),sum(r['status']=='timeout' for r in a),s.median(float(r['latency_ms']) for r in a if r['status']=='ok'),s.median(float(r['latency_ms'] or 'inf') for r in a)) for v in ('v1','v2') for a in [[r for r in R if r['release']==v]]]"
```
v1 2000 99 424.0 431.0 / v2 2000 282 412.0 436.0

B. 95% bootstrap interval for v2 minus v1 median, ok only then all rows (takes a few seconds)
```
python3 -c "import csv,random as r,statistics as s;R=list(csv.DictReader(open('requests.csv')));a,b=([float(x['latency_ms'] or 'inf') for x in R if x['release']==v] for v in ('v1','v2'));r.seed(0);m=lambda x:s.median(i for i in x if i<1e9);D=[(m(q)-m(p),s.median(q)-s.median(p)) for p,q in ((r.choices(a,k=2000),r.choices(b,k=2000)) for _ in range(4000))];[print(d[100],d[3899]) for d in map(sorted,zip(*D))]"
```
ok only: -20.0 to -4.0 / all rows: -4.5 to 12.5 (includes zero)

C. Selection check: drop v1's slowest so it keeps as many requests as v2 has successes (1718)
```
python3 -c "import csv,statistics as s;print(s.median(sorted(float(r['latency_ms'] or 'inf') for r in csv.DictReader(open('requests.csv')) if r['release']=='v1')[:1718]))"
```
416.0, so unequal dropping can account for about 8 of the 12 ms gap (4 ms remains).

For the decision: these data do not support a v2 rollout on speed, and the higher timeout rate argues against rolling out until explained.

## How to verify me
Run A, B and C from the folder holding requests.csv; each reads only that file.

## What I did not verify
- That timeouts are slower than every success. No latency is recorded for them; the cutoff (perhaps 3000 ms, the largest ok value) is assumed.
- That v1 and v2 saw comparable traffic, time periods, regions or cart sizes. The file has no columns for these.
- That v2 causes the extra timeouts, or how rows were sampled and logged.
- That requests are independent (B assumes it; retries or user clusters cannot be identified).
