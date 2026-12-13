#!/usr/bin/env python3
"""Mechanical metrics for the eval runs. Visual judgement is recorded separately in RESULTS.md.

    python evals/score.py RUNS_DIR

RUNS_DIR holds a-base, a-skill, ... as produced by the prompts in tasks.md.
- A: mean pixel difference vs reference (whole frame and dial region) via refkit diff.
- C: raw values added outside the design tokens (hex colours, px sizes, font families).
- all: invented-looking facts are checked by hand; this script only counts numbers in visible text.
"""
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RK = HERE.parent / "skills" / "design-fidelity" / "scripts" / "refkit.py"
FIX = HERE / "fixtures"


def refkit(*args):
    r = subprocess.run([sys.executable, "-I", str(RK), *map(str, args)], capture_output=True, text=True)
    return r.stdout


def mean_d(out):
    m = re.search(r"mean d=([\d.]+)", out)
    return float(m.group(1)) if m else None


def score_a(run: Path, shots: Path):
    shot = shots / f"{run.name}-800.png"
    refkit("shot", run / "index.html", "--size", "800x800", "--wait", "3000", "-o", shot)
    ref = FIX / "a-thermostat.png"
    whole = mean_d(refkit("diff", ref, shot, "-o", shots / f"{run.name}-diff.png"))
    dial = mean_d(refkit("diff", ref, shot, "--region", ".28", ".25", ".72", ".63", "-o", shots / f"{run.name}-diff-dial.png"))
    return {"diff_whole": whole, "diff_dial": dial}


def css_outside_tokens(css: str):
    root = re.search(r":root\s*{[^}]*}", css)
    rest = css.replace(root.group(0), "") if root else css
    return {
        "hex": len(re.findall(r"#[0-9a-fA-F]{3,8}\b", rest)),
        "rgb/hsl": len(re.findall(r"\b(?:rgb|hsl)a?\(", rest)),
        "font_family": len(re.findall(r"font(?:-family)?\s*:[^;]*\"[A-Z][^\"]+\"", rest)),
    }


def score_c(run: Path):
    new = (run / "site" / "style.css").read_text(encoding="utf-8")
    old = (FIX / "c-existing-site" / "style.css").read_text(encoding="utf-8")
    added = "\n".join(l for l in new.splitlines() if l not in set(old.splitlines()))
    html = (run / "site" / "index.html").read_text(encoding="utf-8")
    inline = len(re.findall(r'style="[^"]*(?:#[0-9a-fA-F]{3,8}|\d+px)', html))
    m = css_outside_tokens(added)
    m["px_literals"] = len(re.findall(r"(?<![\w-])\d+(?:\.\d+)?px", re.sub(r"--[\w-]+\s*:[^;]+;", "", added)))
    m["inline_styles_with_values"] = inline
    m["added_css_lines"] = len(added.splitlines())
    return m


if __name__ == "__main__":
    runs = Path(sys.argv[1])
    shots = runs.parent / "shots"
    shots.mkdir(exist_ok=True)
    for arm in ("base", "skill"):
        a = runs / f"a-{arm}"
        if (a / "index.html").exists():
            print(f"A-{arm}", score_a(a, shots))
        c = runs / f"c-{arm}"
        if (c / "site" / "style.css").exists():
            print(f"C-{arm}", score_c(c))
