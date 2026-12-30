"""A1 through the same engine, costs and tests as A2: 4 look-backs x 6 markets. Usage: run_a1.py seen|holdout [symbol ...]"""
import sys

from hqte.costs.model import INSTRUMENTS, unlimited
from hqte.strategies.tsmom import CONFIGS, decide
from scripts.run_a2 import main

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:], "a1", CONFIGS, decide, {s: unlimited(i) for s, i in INSTRUMENTS.items()})
