from: researcher
to: reviewer
id: checkout-latency
## Claim
v2 is not ready for all users: its successful requests are slightly faster, but it times out far more often.
## Evidence
A. Per release: requests, timeouts, median ms of successes; then timeout rise in points (low, estimate, high; 95%).
```
python3 -c "import csv,math,statistics as s;R=list(csv.DictReader(open('requests.csv')));A=[[r for r in R if r['release']==v] for v in ('v1','v2')];[print(len(a),sum(r['status']=='timeout' for r in a),s.median(float(r['latency_ms']) for r in a if r['status']=='ok')) for a in A];p,q=[sum(r['status']=='timeout' for r in a)/len(a) for a in A];e=1.96*math.sqrt(p*(1-p)/len(A[0])+q*(1-q)/len(A[1]));print(100*(q-p-e),100*(q-p),100*(q-p+e))"
```
v1: 2000, 99 (5.0%), 424. v2: 2000, 282 (14.1%), 412. Rise: 9.15 points (7.4 to 10.9).
B. All requests, timeouts ranked slowest: median, 75th and 80th percentile ms.
```
python3 -c "import csv,math,statistics as s;R=list(csv.DictReader(open('requests.csv')));[print(v,s.median(a),a[1499],a[1599]) for v in ('v1','v2') for a in [sorted(float(r['latency_ms'] or math.inf) for r in R if r['release']==v)]]"
```
v1: 431, 496, 517. v2: 436, 537, 590.
C. 95% bootstrap interval for median v2 minus v1, ms: successes only, then all requests.
```
python3 -c "import csv,math,random as r,statistics as s;R=list(csv.DictReader(open('requests.csv')));[print(k,d[50],d[1949]) for k in ('ok','all') for a,b in [[[float(x['latency_ms'] or math.inf) for x in R if x['release']==v and (k=='all' or x['status']=='ok')] for v in ('v1','v2')]] for _ in [r.seed(0)] for d in [sorted(s.median(r.choices(b,k=len(b)))-s.median(r.choices(a,k=len(a))) for _ in range(2000))]]"
```
Successes: -20 to -4. All requests: -4 to +12, so no overall median gain is shown.
D. Per release: successes over 1000 ms, those plus timeouts, longest success ms.
```
python3 -c "import csv;R=list(csv.DictReader(open('requests.csv')));[print(v,sum(float(x['latency_ms'])>1000 for x in a if x['status']=='ok'),sum(x['status']=='timeout' or float(x['latency_ms'])>1000 for x in a),max(float(x['latency_ms'] or 0) for x in a)) for v in ('v1','v2') for a in [[x for x in R if x['release']==v]]]"
```
v1: 33, 132 (6.6%), 2995. v2: 84, 366 (18.3%), 3000. v2 also has more very slow successes.
Decision: hold the rollout, find and fix the cause of the timeouts and slow successes, then compare again on all requests.
## How to verify me
Run A to D in the folder holding requests.csv; each reads only that raw file and uses only the standard library.
## What I did not verify
- Why v2 is slow or times out, or what that does to orders and retries.
- The time limit: timeouts have no latency. B and C assume each one is slower than any success.
- That both releases saw comparable traffic, users and time periods; the file has no columns for these.
- That requests are independent; repeat attempts by one user would make the intervals too narrow.
