"""Nepali digits and fonts, and Bikram Sambat (BS) dates on a time axis."""
from __future__ import annotations

import datetime as dt

DIGITS = str.maketrans("0123456789", "०१२३४५६७८९")
MONTHS_NE = ["बैशाख", "जेठ", "असार", "साउन", "भदौ", "असोज", "कात्तिक", "मंसिर", "पुस", "माघ", "फागुन", "चैत"]
MONTHS_EN = ["Baisakh", "Jestha", "Asar", "Shrawan", "Bhadra", "Asoj", "Kartik", "Mangsir", "Poush", "Magh",
             "Falgun", "Chaitra"]


def to_nepali_digits(s) -> str:
    """'12,345.5' -> '१२,३४५.५'"""
    return str(s).translate(DIGITS)


def lakh(x: float, decimals: int = 0) -> str:
    """Lakh/crore grouping: 1234567 -> '12,34,567'.

    >>> lakh(1234567), lakh(-1500.5, 1), lakh(999)
    ('12,34,567', '-1,500.5', '999')
    """
    sign = "-" if x < 0 else ""
    s = f"{abs(x):.{decimals}f}"
    whole, _, frac = s.partition(".")
    if len(whole) > 3:
        head, tail = whole[:-3], whole[-3:]
        groups = []
        while len(head) > 2:
            groups.insert(0, head[-2:])
            head = head[:-2]
        if head:
            groups.insert(0, head)
        whole = ",".join(groups + [tail])
    return sign + whole + ("." + frac if frac else "")


_REGISTERED = False


def use_nepali_font():
    """Make matplotlib draw Devanagari: registers the bundled Noto Sans Devanagari (SIL Open Font License) and
    puts it first, so Nepali text and digits render on any computer, Colab included. Latin letters fall back to
    the usual font. Returns the font name."""
    global _REGISTERED
    import matplotlib as mpl
    from matplotlib import font_manager as fm
    if not _REGISTERED:
        from importlib import resources
        for name in ("NotoSansDevanagari-Regular.ttf", "NotoSansDevanagari-Bold.ttf"):
            with resources.as_file(resources.files("honestplot") / "fonts" / name) as path:
                fm.fontManager.addfont(str(path))
        _REGISTERED = True
    fam = list(mpl.rcParams["font.family"])
    if fam and fam[0] in ("sans-serif", "serif", "monospace", "cursive", "fantasy"):
        latin = fm.findfont(fm.FontProperties(family=[fam[0]]), fallback_to_default=True)
        fam = [fm.FontProperties(fname=latin).get_name()]
    if "Noto Sans Devanagari" not in fam:        # Latin from the usual font, Devanagari from Noto
        mpl.rcParams["font.family"] = [f for f in fam if f != "Noto Sans Devanagari"] + ["Noto Sans Devanagari"]
    return "Noto Sans Devanagari"


def nepali_axis(ax, which="both", *, lakh_groups=True):
    """Write an axis's tick labels in Nepali digits (and lakh/crore grouping for numbers)."""
    from matplotlib.ticker import FuncFormatter

    def fmt(v, _):
        if lakh_groups and abs(v) >= 1000:
            s = lakh(v, 0 if float(v).is_integer() else 1)
        else:
            s = f"{v:g}"
        return to_nepali_digits(s)
    axes = [ax.xaxis, ax.yaxis] if which == "both" else [ax.xaxis if which == "x" else ax.yaxis]
    for a in axes:
        a.set_major_formatter(FuncFormatter(fmt))
    return ax


def ad_to_bs(d: dt.date):
    """(year, month, day) in Bikram Sambat for an AD date. Needs ``pip install nepali-datetime``."""
    try:
        import nepali_datetime as nd
    except ImportError as e:            # pragma: no cover
        raise ImportError("Bikram Sambat dates need nepali-datetime: pip install honestplot[nepali]") from e
    b = nd.date.from_datetime_date(d)
    return b.year, b.month, b.day


def bs_month_starts(start: dt.date, end: dt.date, max_ticks: int = 8):
    """AD dates of the first day of BS months between ``start`` and ``end``, thinned to at most ``max_ticks``."""
    y, m, _ = ad_to_bs(start)
    import nepali_datetime as nd
    out = []
    while True:
        d = nd.date(y, m, 1).to_datetime_date()
        if d > end:
            break
        if d >= start:
            out.append((d, y, m))
        m += 1
        if m > 12:
            y, m = y + 1, 1
    for step in (1, 2, 3, 4, 6, 12, 24, 60):
        if len(out[::step]) <= max_ticks:
            return out[::step], step
    return out[::120], 120


def bs_axis(ax, *, nepali=True, max_ticks=8):
    """Label a date x-axis with Bikram Sambat months: 'मंसिर २०८३' (or 'Mangsir 2083' with nepali=False)."""
    import matplotlib.dates as mdates
    lo, hi = ax.get_xlim()
    start, end = mdates.num2date(lo).date(), mdates.num2date(hi).date()
    ticks, step = bs_month_starts(start, end, max_ticks)
    names = MONTHS_NE if nepali else MONTHS_EN
    labels = []
    for i, (_, y, m) in enumerate(ticks):
        label = names[m - 1]
        if i == 0 or m == 1 or step >= 12:               # the year on the first tick and at each new year
            label += f" {y}"
        labels.append(to_nepali_digits(label) if nepali else label)
    ax.set_xticks([mdates.date2num(d) for d, _, _ in ticks])
    ax.set_xticklabels(labels)
    ax.set_xlim(lo, hi)
    return ax
