import numpy as np
import pandas as pd


def make_bars(ohlc, start="2024-01-01", step_s=86400, spread=0.0):
    """Bars whose server time equals UTC; one trading day per bar when step_s is a day."""
    a = np.asarray(ohlc, float)
    t = int(pd.Timestamp(start).timestamp()) + np.arange(len(a)) * step_s
    return pd.DataFrame({"opened_at": t, "closed_at": t + step_s, "server_time": t, "open": a[:, 0], "high": a[:, 1],
                         "low": a[:, 2], "close": a[:, 3], "spread": spread,
                         "day": pd.to_datetime(t // 86400 * 86400, unit="s")})


def walk(rng, n, sigma=0.01, drift=0.0, start=1000.0):
    """Driftless geometric walk with exact Brownian-bridge extremes, so that a stop is a fair game."""
    x = np.concatenate([[0.0], np.cumsum(rng.normal(drift - sigma**2 / 2, sigma, n))])
    a, b = x[:-1], x[1:]
    ext = lambda s: (a + b + s * np.sqrt((a - b) ** 2 - 2 * sigma**2 * np.log(rng.random(n)))) / 2
    return start * np.exp(np.column_stack([a, ext(1), ext(-1), b]))


def daily_of(bars):
    return bars[["day", "open", "high", "low", "close", "closed_at"]].copy()
