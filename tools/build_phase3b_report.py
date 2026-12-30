"""Write PHASE3B_RISK_REPORT.md: the reports of Phase 3B, the risk profiles and the missing measurements in one file. Usage: python -m tools.build_phase3b_report"""
from tools.build_full_report import R, ROOT, body

OUT = ROOT / "PHASE3B_RISK_REPORT.md"
PARTS = [
    ("Part 1. Phase 3B: comparison and combinations", [("PHASE3B_REPORT.md", "Report and answers to the three questions")]),
    ("Part 2. Four risk profiles", [("RISK_PROFILES_REPORT.md", "Report")]),
    ("Part 3. Missing measurements", [("M5_MEASUREMENTS.md", "All measurements, and what is still not available")]),
    ("Part 4. Tables of Phase 3B", [("M5_CLASSES.md", "Final class of every rule and combination"), ("M5_BENCHMARK.md", "Results per year"), ("M5_REGIMES.md", "Results by market condition"), ("M5_PORTFOLIOS.md", "Correlations and portfolios")]),
    ("Part 5. Tables of the risk profiles", [("RISK_PROFILES_TABLES.md", "All tables")]),
]
ANCHOR = {R + f: "p-" + f[:-3].lower() for _, files in PARTS for f, _ in files}
INTRO = """# HQTE: Phase 3B, risk profiles and missing measurements

State of 30 December 2026. All reports of this work in one file, unchanged. Made by `tools/build_phase3b_report.py` from the single files in `docs/results/`.

## The result in short
- **No strategy and no combination of strategies has been shown to earn money after costs.** 0 of 17 portfolios are above zero. 4 of 28 pairs of strategies are, but all four contain our own volatility-jump rule and do worse than that rule alone.
- **That rule is not proven yet.** Its daily record from 1 January 2027 decides.
- **No market condition with a confirmed strength** was found for any strategy.
- **Accounts of 10 to 50 USD are too small for the broker's normal volumes:** none of 13,272 signals fits, in any of the four risk profiles. On a cent account 5 to 33 % would fit; that is a scenario, the contracts were not verified.
- **A risk profile does not make a losing strategy win.** It sets how fast it loses and when it is stopped.
- **Missing measurements:** all calculated, except those that need data which do not exist here, above all the real commission and slippage.

Everything is calculated on past data with modelled costs. No orders, no demo test.

"""


def render():
    toc, text = ["## Contents", ""], []
    for title, files in PARTS:
        toc += [f"**{title}**", "", *(f"- [{name}](#{ANCHOR[R + f]})" for f, name in files), ""]
        text.append(f"\n---\n\n# {title}\n")
        text += [f'<a id="{ANCHOR[R + f]}"></a>\n\n{body(R + f, ANCHOR)}\n\n*Source: `{R + f}`*\n' for f, _ in files]
    return INTRO + "\n".join(toc) + "\n".join(text)


if __name__ == "__main__":
    OUT.write_text(render(), encoding="utf-8", newline="\n")
    print(OUT.name, len(OUT.read_text(encoding="utf-8").splitlines()), "lines", round(OUT.stat().st_size / 1024), "KB")
