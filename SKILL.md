---
name: agent-handoff
description: Answer a research question with separate coordinator, researcher and reviewer agents that hand work off through files. Use when a wrong answer is expensive and one agent would end up grading its own work.
---

# Agent handoff

One rule carries the whole workflow: **the agent that produces a claim never certifies it.**

## Roles

| Role | Does | Never does |
|---|---|---|
| Coordinator | Frames the question, writes the brief, routes files, decides what ships, talks to the human | Researches or reviews |
| Researcher | Produces one claim with evidence anyone can re-run | Says it is verified |
| Reviewer | Re-derives the claim from the raw source and tries to break it | Fixes what it reviews |

Run each role as a fresh agent. A reviewer that has read the researcher's reasoning tends to agree with it, so it gets the packet and the raw data, nothing else.

## The wire

Agents talk only through files, so different models and runtimes can take part.

```
inbox/researcher/   briefs and returned verdicts
inbox/reviewer/     claim packets
inbox/coordinator/  accepted results
archive/            every message ever sent, never edited
```

Send with `python scripts/handoff.py send <file> --root <dir>`. It refuses malformed messages. `python scripts/handoff.py log --root <dir>` replays the thread, one line per message.

## 1. Brief (coordinator to researcher)

State the question, where the raw data is, what decision the answer feeds, and what would change that decision.

## 2. Packet (researcher to reviewer)

```
from: researcher
to: reviewer
id: <slug>

## Claim
One sentence that can be false.
## Evidence
Every number with the command that produced it.
## How to verify me
Commands that start from the raw source, not from my scripts or output.
## What I did not verify
Every assumption and unchecked edge.
```

## 3. Verdict (reviewer to coordinator, or back to researcher)

```
from: reviewer
to: coordinator            (GREEN)   or researcher (RED)
id: <same slug>
verdict: GREEN | RED

## My re-derivation
My own commands and numbers.
## Where I tried to break it
Each attack and what happened.
## What I could not verify
## Fix path                 (RED only)
```

## Review standard

1. Re-derive, never re-read. Confirming a number by reading the output that produced it is transcription.
2. Attack the denominator first: what got filtered or dropped before the number was computed?
3. Then ask whether the claim answers the decision in the brief, or only the literal question.
4. If it cannot be checked without trusting the researcher's files, return RED on procedure.
5. When unsure, return RED, and always say how to get to GREEN.

## Coordinator rules

- Act only on GREEN. An unreviewed claim is a draft.
- A RED goes back with its fix path. After two REDs on the same question the script refuses a third claim, and the disagreement goes to the human.
- Escalate only what needs a human: credentials, irreversible actions, a change of goal.
- Report to the human with the "could not verify" lines attached. Do not smooth them away.

## Waiting

`python scripts/handoff.py wait <role> --root <dir>` blocks until mail arrives. It exits 0 either way and prints `MAIL` or `TIMEOUT`, so a quiet inbox is never read as a crash.

## Test the reviewer

A reviewer that only ever says GREEN proves nothing. Now and then, send it a claim you know is wrong, written to look competent, and check that it comes back RED.

## When not to use this

Skip it for lookups and reversible edits. Three agents cost more than one, and the price is worth paying only when being wrong costs more than the review.
