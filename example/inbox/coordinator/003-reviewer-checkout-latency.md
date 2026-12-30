from: reviewer
to: coordinator
id: checkout-latency
verdict: GREEN

## My re-derivation
P: counts, timeout rate, ok median, timeouts-last median, median of fastest 1718 ok, max ok, ok p95, share of all rows done by 400/500/800 ms
```
python3 -c "
import csv,statistics as s
R=list(csv.DictReader(open('requests.csv')))
for v in ('v1','v2'):
    a=[r for r in R if r['release']==v];x=sorted(int(r['latency_ms']) for r in a if r['status']=='ok');n,k=len(a),len(x)
    print(v,n,n-k,(n-k)/n,s.median(x),s.median(x+[10**9]*(n-k)),s.median(x[:1718]),x[-1],x[int(.95*k)],[sum(i<=t for i in x)/n for t in (400,500,800)])
"
```
v1: 2000, 99, 4.95%, 424, 431, 416, 2995, 581, [.366, .7605, .934]
v2: 2000, 282, 14.1%, 412, 436, 412, 3000, 652, [.381, .693, .817]
Packet commands A, B, C reproduce every reported figure; B gives -20..-4 (ok) and -4.5..12.5 (all).

## Where I tried to break it
- Dropped or dirty rows: 4000 rows, 4000 unique ids, only ok/timeout; latency is blank on every timeout and no ok row. Holds.
```
python3 -c "import csv,collections as C;R=list(csv.DictReader(open('requests.csv')));print(C.Counter((r['release'],r['status'],r['latency_ms']=='') for r in R),len({r['request_id'] for r in R}))"
```
- Timeout gap as noise or one burst: two-proportion z is about 9.9; in row-order blocks of 200, v2 has 23-35 timeouts, v1 6-15. Holds.
```
python3 -c "import csv,math;R=list(csv.DictReader(open('requests.csv')));p=sum(r['status']=='timeout' for r in R)/4000;print((282-99)/2000/math.sqrt(p*(1-p)/1000));[print(v,[sum(r['status']=='timeout' for r in a[i:i+200]) for i in range(0,2000,200)]) for v in ('v1','v2') for a in [[r for r in R if r['release']==v]]]"
```
- "Order flips" as a v1 win: the all-rows interval includes zero, so it is not one. The claim says only "not shown to be faster", which is right.
- Literal question vs decision: on the brief's metric v2 IS lower (412 vs 424, interval excludes zero). The claim states this and rightly says it cannot carry a rollout.
- Is there a case for v2: it is slightly ahead by 400 ms, but behind by 500 ms and 800 ms, and its ok p95 is worse (652 vs 581). This strengthens the advice not to roll out.
- "About 8 of 12 ms" from unequal dropping: this is the most it can explain (it assumes the extra drops are v1's slowest), not a measured share. 4 ms remains.

## What I could not verify
- That timeouts are slower than every success; their durations are not recorded. The 3000 ms cutoff is an inference from the largest ok value.
- That v1 and v2 had comparable traffic, periods, regions or carts; no such columns. Row order is not known to be time order.
- That v2 causes the timeouts, how rows were sampled or logged, and whether requests are independent.
