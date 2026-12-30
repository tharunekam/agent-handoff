#!/usr/bin/env python3
"""Check, deliver, wait for and replay agent handoff messages. Standard library only."""

import argparse
import re
import sys
import time
from pathlib import Path

ROLES = ("coordinator", "researcher", "reviewer")
MAX_REDS = 2
PACKET = ("Claim", "Evidence", "How to verify me", "What I did not verify")
VERDICT = ("My re-derivation", "Where I tried to break it", "What I could not verify")


def parse(text: str) -> tuple[dict, dict]:
    """Header fields above the first section, then the body of each `## ` section."""
    head, *parts = re.split(r"^## +", text, flags=re.MULTILINE)
    fields = dict(re.findall(r"^(\w+):[ \t]*(\S+)", head, flags=re.MULTILINE))
    sections = {}
    for part in parts:
        title, _, body = part.partition("\n")
        sections[title.strip()] = body.strip()
    return fields, sections


def reds(slug: str, root: Path) -> int:
    past = (root / "archive").glob(f"*-reviewer-{slug}.md")
    return sum(parse(p.read_text())[0].get("verdict") == "RED" for p in past)


def problems(text: str, root: Path) -> list[str]:
    fields, sections = parse(text)
    found = [f"missing header '{k}'" for k in ("from", "to", "id") if k not in fields]
    if found:
        return found
    sender, to, slug = fields["from"], fields["to"], fields["id"]
    if sender not in ROLES or to not in ROLES:
        return [f"from and to must each be one of {', '.join(ROLES)}"]
    if not re.fullmatch(r"[a-z0-9-]+", slug):
        return ["id must use lowercase letters, digits and hyphens"]
    if sender == "coordinator":
        return [] if sections else ["a brief needs at least one section"]

    needed = list(PACKET if sender == "researcher" else VERDICT)
    if sender == "reviewer":
        verdict = fields.get("verdict")
        if verdict not in ("GREEN", "RED"):
            return ["verdict must be GREEN or RED"]
        if verdict == "RED":
            needed.append("Fix path")
        expected = "coordinator" if verdict == "GREEN" else "researcher"
        if to != expected:
            found.append(f"a {verdict} verdict goes to the {expected}")
        if not list((root / "archive").glob(f"*-researcher-{slug}.md")):
            found.append(f"no claim packet with id '{slug}' was ever sent")
    else:
        if to != "reviewer":
            found.append("a claim packet goes to the reviewer, never straight to the coordinator")
        if reds(slug, root) >= MAX_REDS:
            found.append(f"'{slug}' has had {MAX_REDS} RED verdicts, so it goes to the human")
    return found + [f"section '{name}' is missing or empty" for name in needed if not sections.get(name)]


def send(path: Path, root: Path) -> int:
    text = path.read_text()
    found = problems(text, root)
    if found:
        print("REFUSED\n" + "\n".join(f"- {p}" for p in found))
        return 1
    fields, _ = parse(text)
    archive = root / "archive"
    archive.mkdir(parents=True, exist_ok=True)
    number = len(list(archive.glob("*.md"))) + 1
    name = f"{number:03d}-{fields['from']}-{fields['id']}.md"
    inbox = root / "inbox" / fields["to"]
    inbox.mkdir(parents=True, exist_ok=True)
    (archive / name).write_text(text)
    (inbox / name).write_text(text)
    print(f"SENT {name} to {fields['to']}")
    return 0


def wait(role: str, root: Path, timeout: int) -> int:
    inbox = root / "inbox" / role
    deadline = time.monotonic() + timeout
    while True:
        mail = sorted(p.name for p in inbox.glob("*.md"))
        if mail:
            print("MAIL " + " ".join(mail))
            return 0
        if time.monotonic() >= deadline:
            print(f"TIMEOUT after {timeout}s")
            return 0
        time.sleep(min(5, max(0.1, deadline - time.monotonic())))


def log(root: Path) -> int:
    """Replay a thread, one line per message."""
    for path in sorted((root / "archive").glob("*.md")):
        fields, sections = parse(path.read_text())
        if fields["from"] == "coordinator":
            kind, gist = "brief", sections.get("Question", "")
        elif fields["from"] == "researcher":
            kind, gist = "claim", sections.get("Claim", "")
        else:
            kind = fields["verdict"]
            if kind == "RED":
                gist = sections.get("Fix path", "")
            else:  # the reviewer's conclusion: the last line before its first command
                lines = sections.get("My re-derivation", "").split("```")[0].strip().splitlines()
                gist = lines[-1] if lines else ""
        gist = " ".join(gist.split())
        gist = gist if len(gist) <= 50 else gist[:47].rsplit(" ", 1)[0] + "..."
        print(f"{path.name[:3]}  {fields['from']:>11} -> {fields['to']:<11}  {kind:<5}  {gist}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("check", "send"):
        sub = commands.add_parser(name)
        sub.add_argument("file", type=Path)
        sub.add_argument("--root", type=Path, default=Path("."))
    sub = commands.add_parser("log")
    sub.add_argument("--root", type=Path, default=Path("."))
    sub = commands.add_parser("wait")
    sub.add_argument("role", choices=ROLES)
    sub.add_argument("--root", type=Path, default=Path("."))
    sub.add_argument("--timeout", type=int, default=600)
    args = parser.parse_args()

    if args.command == "wait":
        return wait(args.role, args.root, args.timeout)
    if args.command == "log":
        return log(args.root)
    if args.command == "send":
        return send(args.file, args.root)
    found = problems(args.file.read_text(), args.root)
    print("\n".join(f"- {p}" for p in found) or "OK")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
