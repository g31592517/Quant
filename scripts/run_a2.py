"""A2: 4 configurations x 6 markets. Usage: run_a2.py seen | holdout [symbol ...]

seen    = all data up to 31 December 2025
holdout = 2026, opened once, after the results of `seen` are committed
Writes results/a2_<block>_<symbol>.json. Costs: base, free, and the sensitivity set.
"""
import json
import sys
from pathlib import Path

import pandas as pd

from hqte.backtest.engine import run
from hqte.costs.model import FREE, INSTRUMENTS, Costs
from hqte.data.load import load, manifest
from hqte.experiments import commit, log
from hqte.stats.metrics import bootstrap_mean, equity_metrics, newey_west, trade_metrics
from hqte.strategies.trend import CONFIGS, atr, decide

SETS = {"base": Costs(), "free": FREE, "spread x1.5": Costs(1.5), "spread x2": Costs(2), "spread x3": Costs(3),
        "slip 0.5": Costs(slippage_spreads=0.5), "slip 1": Costs(slippage_spreads=1), "swap x1.5": Costs(swap_x=1.5),
        "commission 7": Costs(commission_per_lot=7), "today's fees in all years": Costs(scale_to_price=False)}
ts = lambda x: int(pd.Timestamp(x).timestamp())
BLOCKS = {"seen": (None, ts("2026-01-01")), "holdout": (ts("2026-01-01"), None)}


def segments(tr, d):
    """Regimes use data up to the decision only: ATR/close against its past year, and distance from the 100-day mean in ATR."""
    if tr.empty:
        return {}
    v = atr(d, 20) / d.close
    vol = v.rolling(250, min_periods=60).rank(pct=True)
    trend = ((d.close - d.close.rolling(100).mean()).abs() / atr(d, 20)).values
    x = tr.merge(pd.DataFrame({"decided_at": d.closed_at, "vol": vol, "trend": trend}), on="decided_at", how="left")
    keys = {"direction": x.direction.map({1: "long", -1: "short"}), "year": pd.to_datetime(x.opened_at, unit="s").dt.year.astype(str),
            "volatility": pd.cut(x.vol, [0, 1 / 3, 2 / 3, 1], labels=["low", "middle", "high"]).astype(str),
            "regime": x.trend.map(lambda q: "unknown" if q != q else "trending" if q >= 3 else "range")}
    return {k: {g: {"trades": len(y), "r": y.r.mean(), "gross_r": (y.gross / y.risk_usd).mean(), "net": y.net.sum(), "wins": int((y.net > 0).sum())}
                for g, y in x.groupby(s)} for k, s in keys.items()}


def main(block, symbols, tag="a2", configs=CONFIGS, decide=decide, instruments=INSTRUMENTS):
    start, end = BLOCKS[block]
    code = commit()
    Path("results").mkdir(exist_ok=True)
    for s in symbols or list(instruments):
        h1, d = load(s)
        ids = [dict(id=f"{tag.upper()}|{c.hash}|{s}|{block}", strategy=f"{tag.upper()}.{c.rule}", config=c.name, symbol=s, block=block, code=code,
                    data=manifest()["symbols"][s]["sha256"][:12]) for c in configs]
        log([{**i, "status": "started"} for i in ids])
        res = []
        for c, i in zip(configs, ids):
            dec = decide(d, c)
            runs = {k: run(h1, dec, instruments[s], v, strategy_id=c.strategy_id, config_hash=c.hash, start=start, end=end) for k, v in SETS.items()}
            b, f = runs["base"], runs["free"]
            ret = lambda r: r.daily.pct_change().fillna(r.daily.iloc[0] / 1e5 - 1)
            row = {**i, "from": str(b.daily.index[0].date()), "to": str(b.daily.index[-1].date()), "refused": b.refused,
                   "trades": trade_metrics(b.trades), "equity": equity_metrics(b.daily, 1e5), "test_net": newey_west(ret(b)), "test_free": newey_west(ret(f)),
                   "r_interval": bootstrap_mean(b.trades.r if len(b.trades) else []), "segments": segments(b.trades, d),
                   "costs": {k: {"net": r.trades.net.sum() if len(r.trades) else 0.0, "r": r.trades.r.mean() if len(r.trades) else None, "trades": len(r.trades)} for k, r in runs.items()},
                   "daily": {str(k.date()): round(v, 8) for k, v in ret(b).items()}}
            res.append(row)
            b.trades.to_csv(f"results/{tag}_{block}_{s}_{c.hash}.csv", index=False, float_format="%.6g")
        Path(f"results/{tag}_{block}_{s}.json").write_text(json.dumps(res, default=float), encoding="utf-8")
        log([{**i, "status": "done", "trades": r["trades"]["trades"], "net": r["trades"].get("net"), "expectancy_r": r["trades"].get("expectancy_r"), "t": r["test_net"]["t"]}
             for i, r in zip(ids, res)])
        print(s, "done", res[0]["from"], res[0]["to"], [r["trades"]["trades"] for r in res], flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
