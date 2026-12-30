from: reviewer
to: coordinator
id: checkout-latency
verdict: GREEN

## My re-derivation
4000 rows, 2000 per release, no duplicate ids; latency is blank on all 381 timeouts and nowhere else.
Timeouts 99 (5.0%) v1, 282 (14.1%) v2. Median of successes 424 vs 412 ms; with timeouts ranked slowest, 431 vs 436.
All four packet commands ran and their output matches the packet. Hold the rollout.
```
python3 -c "import csv,math,statistics as s;R=list(csv.DictReader(open('requests.csv')));[print(v,len(a),sum(r['status']=='timeout' for r in a),s.median(float(r['latency_ms']) for r in a if r['status']=='ok'),s.median(float(r['latency_ms'] or math.inf) for r in a)) for v in ('v1','v2') for a in [[r for r in R if r['release']==v]]]"
```

## Where I tried to break it
- One bad stretch causing the timeouts: no. v2 has more in each of 10 blocks of 200 rows (23-35 vs 6-15).
```
python3 -c "import csv;R=list(csv.DictReader(open('requests.csv')));[print(v,[sum(r['status']=='timeout' for r in a[i:i+200]) for i in range(0,2000,200)]) for v in ('v1','v2') for a in [[r for r in R if r['release']==v]]]"
```
- Bootstrap luck: other seeds give about the same intervals (successes -20 to -4, all requests -4 to +13).
- "Successful requests are slightly faster": true of the median, which the brief asked for, but not of the mean.
  v2's mean success is 522 vs 463 ms (58 ms slower), and its 95th percentile is 647 vs 580.
```
python3 -c "import csv,statistics as s;R=list(csv.DictReader(open('requests.csv')));[print(v,s.mean(a),a[int(.95*len(a))-1]) for v in ('v1','v2') for a in [sorted(float(r['latency_ms']) for r in R if r['release']==v and r['status']=='ok')]]"
```
- Decision: the slower mean and tail strengthen the hold. Report "faster" only as "lower median".
- All requests: v2 completes more within 300-400 ms, v1 more from 420 ms up, so v2 is not simply faster.

## What I could not verify
- Why v2 times out or has more very slow successes, and the effect on orders or retries.
- The time limit. Timeout rows have no latency, so ranking them slowest is an assumption.
- That both releases saw comparable traffic, users and periods; the file has no columns for these.
- That requests are independent; I cannot tell from the file whether ids are in time order or share users.
