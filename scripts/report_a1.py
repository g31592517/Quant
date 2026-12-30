"""Write docs/results/A1_<block>.md. All 24 tests are listed."""
import sys

from scripts.report_a2 import main

HEAD = ("A1 time-series momentum", "Monthly decisions on daily bars, position held one month, emergency stop 10 daily volatilities away, 0.5 % risk to that stop, 100,000 USD per test, "
        "volumes not rounded, modelled broker costs. An adaptation, not a reproduction of Moskowitz, Ooi and Pedersen (2012).")

if __name__ == "__main__":
    main(sys.argv[1], "a1", HEAD)
