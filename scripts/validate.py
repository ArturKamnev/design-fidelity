#!/usr/bin/env python3
"""Check every skills/*/SKILL.md against the Agent Skills spec (agentskills.io/specification)
and check that relative links inside the skill resolve. Exit 1 on any problem.

    python scripts/validate.py
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAME = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
ALLOWED = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
LINK = re.compile(r"\]\(([^)#\s]+)(#[^)\s]*)?\)")


def frontmatter(text):
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return None, text
    fm, cur = {}, None
    for line in m.group(1).splitlines():
        if not line.strip():
            continue
        if line.startswith("  ") and cur == "metadata":
            k, _, v = line.strip().partition(":")
            v = v.strip()
            if not (v.startswith('"') and v.endswith('"')) and not re.match(r"^[A-Za-z][\w .-]*$", v):
                print(f"  metadata.{k}: value should be a string ({v!r})")
            fm["metadata"][k.strip()] = v.strip('"')
            continue
        k, _, v = line.partition(":")
        cur = k.strip()
        fm[cur] = {} if cur == "metadata" else v.strip()
    return fm, text[m.end():]


def check(skill_md: Path) -> int:
    errs = []
    text = skill_md.read_text(encoding="utf-8")
    fm, body = frontmatter(text)
    d = skill_md.parent
    if fm is None:
        return print(f"{skill_md}: no YAML frontmatter") or 1
    name, desc = fm.get("name", ""), fm.get("description", "")
    if not NAME.match(name) or len(name) > 64:
        errs.append(f"name {name!r} breaks naming rules")
    if name != d.name:
        errs.append(f"name {name!r} != directory {d.name!r}")
    if not 1 <= len(desc) <= 1024:
        errs.append(f"description length {len(desc)} not in 1..1024")
    if "compatibility" in fm and not 1 <= len(fm["compatibility"]) <= 500:
        errs.append("compatibility length not in 1..500")
    if set(fm) - ALLOWED:
        errs.append(f"unknown frontmatter keys {sorted(set(fm) - ALLOWED)}")
    lines = text.count("\n") + 1
    if lines > 500:
        errs.append(f"SKILL.md has {lines} lines (spec: keep under 500)")
    words = len(body.split())
    for f in [skill_md, *d.rglob("*.md")]:
        for target, _ in LINK.findall(f.read_text(encoding="utf-8")):
            if "://" in target or target.startswith("mailto:"):
                continue
            if not (f.parent / target).resolve().exists():
                errs.append(f"{f.relative_to(d)}: broken link {target}")
    for e in errs:
        print(f"  ERROR {e}")
    print(f"{'OK ' if not errs else 'BAD'} {d.name}: {lines} lines, ~{int(words * 1.35)} tokens in body, "
          f"description {len(desc)} chars, {len(list(d.rglob('*')))} files")
    return 1 if errs else 0


if __name__ == "__main__":
    skills = sorted((ROOT / "skills").glob("*/SKILL.md"))
    if not skills:
        sys.exit("no skills found")
    sys.exit(max(check(s) for s in skills))
