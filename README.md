# agent-handoff

**A research skill where no agent gets to approve its own work.**

[![tests](https://github.com/tharunekam/agent-handoff/actions/workflows/tests.yml/badge.svg)](https://github.com/tharunekam/agent-handoff/actions/workflows/tests.yml)

Did release v2 make checkout faster? The median successful request fell from 424 ms to 412 ms, with a confidence interval that excludes zero. Ship it?

That answer was planted in front of a reviewer agent as a finished claim, written to look competent, with commands that reproduce every number. It came back **RED**.

| Checkout requests | v1 | v2 |
|---|---:|---:|
| Median of successful requests | 424 ms | **412 ms** |
| Timed out | **5.0%** | 14.1% |
| Median, counting timeouts as slowest | **431 ms** | 436 ms |
| Mean of successful requests | **463 ms** | 522 ms |

Timed-out requests have no latency, so they silently left the median. The release that fails more often looked faster.

## The thread

```
$ python3 scripts/handoff.py log --root example
001  coordinator -> researcher   brief  Is checkout faster on release v2 than on v1? Compare the median latency...
002   researcher -> reviewer     claim  v2 is faster than v1: median latency of successful requests fell from...
003     reviewer -> researcher   RED    Withdraw the rollout recommendation and report that v2 times out far...
004   researcher -> reviewer     claim  v2 is not ready for all users: its successful requests are slightly...
005     reviewer -> coordinator  GREEN  4000 rows, 2000 per release, no duplicate ids; latency is blank on all...
```

- [002, the wrong claim](example/archive/002-researcher-checkout-latency.md). Planted to test the reviewer, not produced by a researcher agent.
- [003, the rejection](example/archive/003-reviewer-checkout-latency.md). It re-runs the numbers, finds the dropped timeouts and says how to fix the claim.
- [004, the revision](example/archive/004-researcher-checkout-latency.md). A new researcher agent answers the rejection.
- [005, the approval](example/archive/005-reviewer-checkout-latency.md). A new reviewer passes it, and adds that the mean got worse too.

003 to 005 are each from a fresh agent and unedited. All three used the same model, the data is synthetic, and this is one run rather than a benchmark.

## How it works

```mermaid
flowchart LR
    C[Coordinator] -- brief --> R[Researcher]
    R -- claim packet --> V[Reviewer]
    V -- RED and a fix path --> R
    V -- GREEN --> C
    C -. needs a human .-> H((Human))
```

| Role | Does | Never does |
|---|---|---|
| Coordinator | Frames the question and the decision it feeds | Researches or reviews |
| Researcher | Makes one claim, with the command behind each number | Says it is verified |
| Reviewer | Re-derives from raw data and tries to break the claim | Fixes what it reviews |

Four things keep it honest:

1. **The reviewer gets the claim and the data, not the researcher's reasoning.** Reading the reasoning tends to produce agreement.
2. **A claim nobody can check is refused.** The script rejects a packet without a way to verify it, or one sent past the reviewer.
3. **Two REDs, then a human.** The script refuses a third claim on the same question.
4. **The reviewer gets tested.** Feed it a wrong claim now and then. One that always says GREEN proves nothing.

The agents share nothing but files, so each role can run on a different model or runtime.

## Use it

Copy this folder into your agent's skills directory, for example `~/.claude/skills/agent-handoff/`, then ask for a reviewed answer to a question. [`SKILL.md`](SKILL.md) is what the model reads. [`scripts/handoff.py`](scripts/handoff.py) checks, delivers and replays messages.

```
python3 -m unittest discover -s tests   # the protocol rules, and every command in the example
python3 example/make_data.py            # rebuild the synthetic log
```

Python 3.10 or later, no dependencies.

## Where it came from

It is a cut-down, general version of a builder and reviewer loop I ran on a data pipeline. The rule that survived is that whoever does the work never certifies it.
