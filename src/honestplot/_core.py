"""Charts whose defaults cannot exaggerate: bars from zero, uncertainty shown, cut axes disclosed."""
from __future__ import annotations

import math
import warnings

from ._nepali import bs_axis, lakh, nepali_axis, to_nepali_digits, use_nepali_font
from ._stats import summarize

INK, SUB, GRID = "#0f172a", "#475569", "#e2e8f0"
PALETTE = ["#2563eb", "#e8590c", "#0f766e", "#be123c", "#7c3aed", "#a16207", "#4d7c0f", "#be185d"]


def _style(ax, value_axis="y"):
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color("#94a3b8")
    ax.tick_params(colors=SUB, labelsize=9.5)
    ax.grid(axis=value_axis, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def _fmt_value(v, nepali, fmt):
    if fmt is not None:
        s = fmt.format(v)
    elif abs(v) >= 1000 and nepali:
        s = lakh(v, 0 if float(v).is_integer() else 1)
    elif abs(v) >= 1000:
        s = f"{v:,.0f}" if float(v).is_integer() else f"{v:,.1f}"
    else:
        s = f"{v:.3g}" if abs(v) < 100 else f"{v:.0f}"
    return to_nepali_digits(s) if nepali else s


def _finish(ax, title, subtitle, source, nepali, value_axis):
    if title:
        ax.set_title(title, loc="left", fontsize=13, fontweight="bold", color=INK,
                     pad=22 if subtitle else 8)
    if subtitle:
        ax.text(0, 1.02, subtitle, transform=ax.transAxes, fontsize=9.5, color=SUB, va="bottom")
    if source:
        ax.annotate(source, (0, 0), xycoords="figure fraction", xytext=(6, 4), textcoords="offset points",
                    fontsize=7.5, color="#64748b")
    if nepali:
        nepali_axis(ax, value_axis)


def bar(data, x=None, y=None, *, ci=True, sort=None, horizontal=None, labels=True, color=None, highlight=None,
        title=None, subtitle=None, source=None, xlabel=None, ylabel=None, nepali=False, fmt=None, ax=None):
    """A bar chart that cannot mislead: the value axis always starts at zero.

    With one row per bar, the bars show the values. With several rows per bar, they show the mean, a 95%
    confidence interval and the count, so a difference within the noise looks like one.

    data:   a DataFrame (``x`` = category column, ``y`` = value column), a Series or a dict.
    sort:   "desc", "asc" or None (keep the data's order).
    horizontal: lay bars sideways; by default when category names are long.
    highlight: one category (or a list) to colour; the rest are grey.
    nepali: Nepali digits (and lakh/crore grouping) and a Devanagari font.
    """
    import matplotlib.pyplot as plt
    import pandas as pd

    if isinstance(data, dict):
        data = pd.Series(data)
    if isinstance(data, pd.Series):
        data = pd.DataFrame({"_x": data.index, "_y": data.values})
        x, y = "_x", "_y"
        ylabel = ylabel if ylabel is not None else (data.columns.name or None)
    if y is None:
        raise ValueError("give y=, the column with the values")
    if nepali:
        use_nepali_font()
    s = summarize(data, x, y)
    repeated = (s["count"] > 1).any()
    if sort in ("desc", "asc"):
        s = s.sort_values("mean", ascending=sort == "asc")
    elif sort is not None:
        raise ValueError('sort must be "desc", "asc" or None')
    cats = [str(c) for c in s[x]]
    if horizontal is None:
        horizontal = max(len(c) for c in cats) > 10 or len(cats) > 12
    if ax is None:
        _, ax = plt.subplots(figsize=(8, max(3, 0.38 * len(cats) + 1.2)) if horizontal else (8, 4.5))
    hl = {str(h) for h in ([highlight] if isinstance(highlight, (str, int)) else (highlight or []))}
    base = color or PALETTE[0]
    colors = [(base if str(c) in hl else "#cbd5e1") if hl else base for c in cats]
    pos = list(range(len(cats)))
    vals = list(s["mean"])
    err = None
    if ci and repeated:
        lo = [0 if math.isnan(lw) else m - lw for m, lw in zip(s["mean"], s["low"], strict=True)]
        hi = [0 if math.isnan(h) else h - m for m, h in zip(s["mean"], s["high"], strict=True)]
        err = [lo, hi]
    if horizontal:
        pos = pos[::-1]
        ax.barh(pos, vals, color=colors, xerr=err, error_kw={"ecolor": INK, "capsize": 3, "lw": 1}, height=0.68)
        ax.set_yticks(pos)
        ax.set_yticklabels(cats)
        lo_, hi_ = ax.get_xlim()
        ax.set_xlim(min(0, lo_), max(0, hi_))
        value_axis = "x"
    else:
        ax.bar(pos, vals, color=colors, yerr=err, error_kw={"ecolor": INK, "capsize": 3, "lw": 1}, width=0.68)
        ax.set_xticks(pos)
        ax.set_xticklabels(cats)
        lo_, hi_ = ax.get_ylim()
        ax.set_ylim(min(0, lo_), max(0, hi_))
        value_axis = "y"
    if labels:
        top = [h if err is not None else 0 for h in (err[1] if err is not None else [0] * len(vals))]
        span = abs(ax.get_xlim()[1] - ax.get_xlim()[0]) if horizontal else abs(ax.get_ylim()[1] - ax.get_ylim()[0])
        for p, v, t, n in zip(pos, vals, top, s["count"], strict=True):
            txt = _fmt_value(v, nepali, fmt) + (f"  (n={n})" if repeated and not nepali else
                                                (f"  (n={to_nepali_digits(n)})" if repeated else ""))
            off = (t + span * 0.01) * (1 if v >= 0 else -1)
            if horizontal:
                ax.text(v + off, p, txt, va="center", ha="left" if v >= 0 else "right", fontsize=9, color=INK)
            else:
                ax.text(p, v + off, txt, ha="center", va="bottom" if v >= 0 else "top", fontsize=9, color=INK)
        if horizontal:
            ax.set_xlim(right=ax.get_xlim()[1] + span * 0.12)
        else:
            ax.set_ylim(top=ax.get_ylim()[1] + span * 0.06)
    _style(ax, value_axis)
    (ax.set_xlabel if horizontal else ax.set_ylabel)(ylabel if ylabel is not None else ("" if y == "_y" else y))
    (ax.set_ylabel if horizontal else ax.set_xlabel)(xlabel if xlabel is not None else ("" if x == "_x" else x))
    if repeated and ci:
        subtitle = (subtitle + " · " if subtitle else "") + ("औसत र ९५% विश्वास अन्तराल" if nepali
                                                           else "mean and 95% confidence interval")
    _finish(ax, title, subtitle, source, nepali, value_axis)
    return ax


def line(data, x, y, *, by=None, ci=True, zero=None, calendar=None, title=None, subtitle=None, source=None,
         xlabel=None, ylabel=None, nepali=False, markers=None, ax=None):
    """A line chart that shows its uncertainty and says when its axis does not start at zero.

    Several rows per ``x`` give the mean with a shaded 95% confidence band. ``by`` draws one line per group,
    labelled at its end (no legend to decode). A line chart may leave out zero to show change, but then the
    chart says so in a note and with a break mark on the axis, so nobody mistakes a small change for a big
    one. ``zero=True`` always includes zero.

    calendar: "bs" labels a date axis with Bikram Sambat months (needs nepali-datetime).
    """
    import matplotlib.pyplot as plt

    if nepali:
        use_nepali_font()
    if ax is None:
        _, ax = plt.subplots(figsize=(8, 4.5))
    s = summarize(data, x, y, by)
    groups = [None] if by is None else list(dict.fromkeys(s[by]))
    for i, g in enumerate(groups):
        d = s if g is None else s[s[by] == g]
        d = d.sort_values(x)
        col = PALETTE[i % len(PALETTE)]
        mk = markers if markers is not None else len(d) <= 24
        ax.plot(d[x], d["mean"], color=col, lw=2, marker="o" if mk else None, ms=4)
        if ci and (d["count"] > 1).any():
            ax.fill_between(d[x], d["low"], d["high"], color=col, alpha=0.18, lw=0)
        if g is not None:
            ax.annotate(str(g), (d[x].iloc[-1], d["mean"].iloc[-1]), xytext=(6, 0), textcoords="offset points",
                        va="center", fontsize=9.5, color=col, fontweight="bold")
    lo, hi = ax.get_ylim()
    data_lo = min(s["low"].min(), s["mean"].min()) if s["low"].notna().any() else s["mean"].min()
    if zero or (zero is None and data_lo >= 0 and data_lo < 0.25 * hi):
        ax.set_ylim(0 if data_lo >= 0 else lo, hi)
    elif lo > 0 or hi < 0:
        cut = lo if lo > 0 else hi
        shown = f"{cut:.3g}" if abs(cut) < 1000 else f"{cut:,.0f}"
        note = (f"y-अक्ष {to_nepali_digits(shown)} बाट सुरु हुन्छ, ० बाट होइन" if nepali
                else f"y-axis starts at {shown}, not 0")
        ax.text(0.0, 0.035, "≈", transform=ax.transAxes, fontsize=13, color=SUB, ha="center", va="center",
                clip_on=False, bbox={"facecolor": "white", "edgecolor": "none", "pad": 0})
        ax.text(0.01, 0.02, note, transform=ax.transAxes, fontsize=8.5, color=SUB, style="italic")
    _style(ax, "y")
    xs = s[x]
    if xs.dtype.kind in "iu" or (xs.dtype.kind == "f" and (xs.dropna() % 1 == 0).all()):
        from matplotlib.ticker import FuncFormatter, MaxNLocator
        ax.xaxis.set_major_locator(MaxNLocator(integer=True))
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: to_nepali_digits(f"{v:.0f}") if nepali else f"{v:.0f}"))
    ax.set_xlabel(xlabel if xlabel is not None else x)
    ax.set_ylabel(ylabel if ylabel is not None else y)
    if calendar == "bs":
        bs_axis(ax, nepali=nepali)
    elif calendar is not None:
        raise ValueError('calendar must be "bs" or None')
    if ci and (s["count"] > 1).any():
        subtitle = (subtitle + " · " if subtitle else "") + ("छाया: ९५% विश्वास अन्तराल" if nepali
                                                           else "shaded: 95% confidence interval")
    _finish(ax, title, subtitle, source, nepali, "y")
    if by is not None and len(groups) > len(PALETTE):
        warnings.warn(f"{len(groups)} lines share {len(PALETTE)} colours; consider fewer groups", stacklevel=2)
    return ax


def lie_factor(ax) -> float:
    """Tufte's lie factor of a bar chart: the size of the difference between the largest and smallest bar as
    drawn, divided by the size of the difference in the data. 1.0 is honest (Tufte: keep it within 0.95-1.05);
    honestplot's bars always give 1.0. A bar chart of 98 and 102 with the axis starting at 95 gives 32.7."""
    import numpy as np
    hs = [p.get_height() for p in ax.patches if p.get_height() > 0] or \
        [p.get_width() for p in ax.patches if p.get_width() > 0]
    if len(hs) < 2:
        return math.nan
    vertical = any(p.get_height() > 0 for p in ax.patches)
    base = ax.get_ylim()[0] if vertical else ax.get_xlim()[0]
    cut = max(0, base)
    real = max(hs) / min(hs) - 1
    if real == 0:
        return 1.0
    shown = (max(hs) - cut) / (min(hs) - cut) - 1
    return float(np.round(shown / real, 3))
