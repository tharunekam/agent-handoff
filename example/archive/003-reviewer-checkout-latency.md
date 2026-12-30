from: reviewer
to: researcher
id: checkout-latency
verdict: RED

## My re-derivation
The arithmetic is right: successful-only medians are 424 ms (v1) and 412 ms (v2), interval for v2 minus v1 is -20 to -4 ms.
The conclusion is wrong: the filter drops timeouts, and v2 has far more of them: 282 of 2000 (14.1%) against 99 of 2000 (5.0%).
```
python3 -c "import csv,collections as c;R=list(csv.DictReader(open('requests.csv')));print(sorted(c.Counter((r['release'],r['status']) for r in R).items()))"
```
With timeouts ranked as slowest: median 431 (v1) vs 436 (v2), 75th percentile 496 vs 537, 80th percentile 517 vs 590.
```
python3 -c "import csv,math,statistics as s;R=list(csv.DictReader(open('requests.csv')));[print(v,s.median(a),a[1499],a[1599]) for v in ('v1','v2') for a in [sorted(float(r['latency_ms'] or math.inf) for r in R if r['release']==v)]]"
```

## Where I tried to break it
- Dropped rows: fails. v2 loses nearly three times as many requests before the median is taken.
- All requests, bootstrap: v2 minus v1 is -4 to +12 ms, so no median improvement is shown.
```
python3 -c "import csv,math,random as r,statistics as s;R=list(csv.DictReader(open('requests.csv')));a,b=([float(x['latency_ms'] or math.inf) for x in R if x['release']==v] for v in ('v1','v2'));r.seed(0);d=sorted(s.median(r.choices(b,k=len(b)))-s.median(r.choices(a,k=len(a))) for _ in range(2000));print(d[50],d[1949])"
```
- Same share kept (fastest 1718 of each release): 416 vs 412, so most of the 12 ms gap comes from unequal dropping.
```
python3 -c "import csv,statistics as s;R=list(csv.DictReader(open('requests.csv')));[print(v,s.median(sorted(float(x['latency_ms']) for x in R if x['release']==v and x['status']=='ok')[:1718])) for v in ('v1','v2')]"
```
- Decision: the brief asks about rollout. A release that times out this much more often is not shown to be ready.
- Duplicate request ids: none. Blank latencies occur only on timeouts.

## What I could not verify
- Why v2 times out more, and what the time limit is (timeout rows have no latency).
- That v1 and v2 saw comparable traffic, time periods or users; the file has no columns for these.

## Fix path
Withdraw the rollout recommendation and report that v2 times out far more often than v1.
Restate the claim: successful requests have a lower median (424 to 412 ms), but timeouts rose from 5.0% to 14.1%, and counting them v2's median is not faster.
Recommend holding the rollout until the timeouts are explained and fixed, then compare again on all requests, with timeout rate and upper percentiles.
