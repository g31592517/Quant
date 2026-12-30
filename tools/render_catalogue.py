"""Write docs/CATALOGUE.md from catalogue/strategies.toml. `--check` only compares."""
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "catalogue" / "strategies.toml", ROOT / "docs" / "CATALOGUE.md"

FIELDS = [  # key, heading: the 18 required entries plus source status and fidelity
    ("name", "Strategy"), ("category", "Category"), ("reference", "Reference"),
    ("source_read", "How far the source was read"), ("published", "Published study and findings"),
    ("hypothesis", "Hypothesis"), ("mathematics", "Mathematics"), ("trading_logic", "Trading logic"),
    ("data", "Data needed"), ("instruments", "Instruments"), ("fidelity", "Our version is"),
    ("data_status", "Data status"), ("implementation", "Implementation status"),
    ("backtest", "Backtest status"), ("metrics", "Our metrics"), ("strengths", "Strengths"),
    ("weaknesses", "Weaknesses"), ("works_when", "Works when"), ("struggles_when", "Struggles when"),
    ("limitations", "Limitations"), ("complements", "Possible complements"), ("notes", "Notes"),
]


def load():
    return tomllib.loads(SRC.read_text(encoding="utf-8"))["strategy"]


def render(items):
    out = ["# Research catalogue: 12 strategies", "",
           "Generated from `catalogue/strategies.toml` by `tools/render_catalogue.py`. Do not edit here.", "",
           "Published results belong to the authors' data and period. They are not expectations for this project. "
           "Our own results are in the last column.", "",
           "| Id | Strategy | Source read | Data status | Our backtest |", "|---|---|---|---|---|"]
    out += [f"| {s['id']} | {s['name']} | {s['source_read']} | {s['data_status']} | {s['metrics'] if s['backtest'] != 'none' else 'none yet'} |" for s in items]
    for s in items:
        out += ["", f"## {s['id']} {s['name']}", "", "| | |", "|---|---|"]
        out += [f"| {head} | {s[key]} |" for key, head in FIELDS[1:]]
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    text = render(load())
    if "--check" in sys.argv:
        sys.exit(0 if OUT.exists() and OUT.read_text(encoding="utf-8") == text else "docs/CATALOGUE.md is out of date")
    OUT.write_text(text, encoding="utf-8", newline="\n")
