"""Means with 95% confidence intervals, without needing scipy."""
from __future__ import annotations

import math

# two-sided 95% critical values of Student's t
_T = {1: 12.7062, 2: 4.3027, 3: 3.1824, 4: 2.7764, 5: 2.5706, 6: 2.4469, 7: 2.3646, 8: 2.306, 9: 2.2622,
      10: 2.2281, 11: 2.201, 12: 2.1788, 13: 2.1604, 14: 2.1448, 15: 2.1314, 16: 2.1199, 17: 2.1098, 18: 2.1009,
      19: 2.093, 20: 2.086, 21: 2.0796, 22: 2.0739, 23: 2.0687, 24: 2.0639, 25: 2.0595, 26: 2.0555, 27: 2.0518,
      28: 2.0484, 29: 2.0452, 30: 2.0423, 40: 2.0211, 50: 2.0086, 60: 2.0003, 80: 1.9901, 100: 1.984,
      120: 1.9799, 200: 1.9719, 500: 1.9647, 1000: 1.9623}


def t95(df: int) -> float:
    """Two-sided 95% critical value of Student's t with ``df`` degrees of freedom.

    >>> t95(10), t95(45), round(t95(10**6), 3)
    (2.2281, 2.0142, 1.96)
    """
    if df < 1:
        return math.nan
    if df in _T:
        return _T[df]
    if df > 1000:
        return 1.96
    keys = sorted(_T)
    hi = next(k for k in keys if k > df)
    lo = max(k for k in keys if k < df)
    w = (1 / df - 1 / hi) / (1 / lo - 1 / hi)                  # interpolate in 1/df
    return round(_T[hi] + w * (_T[lo] - _T[hi]), 4)


def summarize(df, x, y, by=None):
    """Mean, 95% CI and count of ``y`` for each value of ``x`` (and ``by``)."""
    keys = [x] + ([by] if by is not None else [])
    g = df.dropna(subset=[y]).groupby(keys, sort=False, observed=True)[y]
    out = g.agg(["mean", "std", "count"]).reset_index()
    half = [t95(int(n) - 1) * s / math.sqrt(n) if n >= 2 and not math.isnan(s) else math.nan
            for s, n in zip(out["std"], out["count"], strict=True)]
    out["low"] = out["mean"] - half
    out["high"] = out["mean"] + half
    return out.drop(columns="std")
