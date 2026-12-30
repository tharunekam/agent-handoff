# agent-handoff

A skill for research that one agent should not sign off alone. A coordinator frames the question, a researcher makes a claim, and a reviewer re-derives it from the raw data. They share nothing but files, so each role can be a different model or runtime.

```
coordinator ── brief ──▶ researcher ── claim packet ──▶ reviewer
     ▲                        ▲                             │
     │                        └───────── RED + fix path ────┤
     └─────────────────────── GREEN ────────────────────────┘
```

| File | What it is |
|---|---|
| [`SKILL.md`](SKILL.md) | Roles, message formats and the review standard. This is what the model loads. |
| [`scripts/handoff.py`](scripts/handoff.py) | Checks and delivers messages. Refuses a claim with no way to verify it, or one sent straight past the reviewer. |
| [`example/`](example/) | A real run on synthetic data: brief, claim and verdict. |

## The example

The brief asks whether release v2 made checkout faster. The obvious answer is yes: the median successful request drops from 424 ms to 412 ms.

The [claim](example/archive/002-researcher-checkout-latency.md) shows why that is the wrong call. v2 times out nearly three times as often, and timed-out requests have no latency, so they leave the median. Count them as slowest and the order flips. The [verdict](example/archive/003-reviewer-checkout-latency.md) reproduces the numbers from the raw file, tries to break them, and passes the claim.

Both messages are the agents' own output. The reviewer passed it on the first round, so this run shows no RED.

## Use it

Copy this folder into your agent's skills directory, for example `~/.claude/skills/agent-handoff/`, then ask for a reviewed answer to a question.

```
python3 -m unittest discover -s tests
python3 example/make_data.py          # rebuild the synthetic log
```

Python 3.10 or later, no dependencies.

## Where it came from

It is a cut-down, general version of a builder and reviewer loop I ran on a data pipeline. The rule that survived is that whoever does the work never certifies it.
