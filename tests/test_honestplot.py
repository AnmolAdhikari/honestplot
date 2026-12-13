import math
import warnings

import matplotlib
import numpy as np
import pandas as pd
import pytest

matplotlib.use("Agg")
import matplotlib.pyplot as plt

import honestplot as hp


@pytest.fixture(autouse=True)
def _close():
    yield
    plt.close("all")


def test_t95_matches_scipy():
    pytest.importorskip("scipy")
    from scipy import stats
    for df in (1, 2, 5, 9, 17, 33, 45, 75, 150, 300, 750, 5000):
        assert abs(hp.t95(df) - stats.t.ppf(0.975, df)) < 0.002


def test_summarize_ci():
    df = pd.DataFrame({"g": ["a"] * 4 + ["b"], "y": [1.0, 2.0, 3.0, 4.0, 10.0]})
    s = hp.summarize(df, "g", "y").set_index("g")
    half = hp.t95(3) * np.std([1, 2, 3, 4], ddof=1) / 2
    assert s.loc["a", "mean"] == 2.5 and math.isclose(s.loc["a", "high"] - 2.5, half)
    assert s.loc["b", "count"] == 1 and math.isnan(s.loc["b", "low"])


def test_bar_starts_at_zero_and_is_honest():
    ax = hp.bar({"Us": 98, "Them": 102})
    assert ax.get_ylim()[0] == 0 and hp.lie_factor(ax) == 1.0


def test_lie_factor_catches_a_truncated_axis():
    _, ax = plt.subplots()
    ax.bar(["a", "b"], [98, 102])
    ax.set_ylim(95, 103)
    assert hp.lie_factor(ax) > 30


def test_bar_negative_values_include_zero():
    ax = hp.bar(pd.Series({"x": -5, "y": 3}), horizontal=False)
    lo, hi = ax.get_ylim()
    assert lo < -5 and hi > 3


def test_bar_groups_get_ci_and_counts():
    df = pd.DataFrame({"school": ["A"] * 10 + ["B"] * 5, "score": list(range(10)) + [5, 6, 7, 8, 9]})
    ax = hp.bar(df, "school", "score", sort="desc")
    texts = [t.get_text() for t in ax.texts]
    assert any("(n=10)" in t for t in texts) and any("(n=5)" in t for t in texts)
    assert any(c.__class__.__name__ == "LineCollection" for c in ax.collections)     # error bars
    with pytest.raises(ValueError):
        hp.bar(df, "school", "score", sort="up")


def test_bar_horizontal_for_long_names_and_highlight():
    ax = hp.bar({"Kathmandu Metropolitan": 5, "Pokhara Metropolitan": 3}, highlight="Pokhara Metropolitan")
    assert ax.get_xlim()[0] == 0 and len({p.get_facecolor() for p in ax.patches}) == 2


def test_line_discloses_a_cut_axis():
    df = pd.DataFrame({"year": [2019, 2020, 2021, 2022], "v": [100.0, 101.0, 103.0, 104.0]})
    ax = hp.line(df, "year", "v")
    assert ax.get_ylim()[0] > 0
    assert any("not 0" in t.get_text() for t in ax.texts)
    ax2 = hp.line(df, "year", "v", zero=True)
    assert ax2.get_ylim()[0] == 0 and not any("not 0" in t.get_text() for t in ax2.texts)


def test_line_by_group_with_band():
    df = pd.DataFrame({"x": [1, 1, 2, 2, 1, 1, 2, 2], "y": [1, 2, 3, 4, 2, 3, 5, 6], "g": ["a"] * 4 + ["b"] * 4})
    ax = hp.line(df, "x", "y", by="g")
    assert {t.get_text() for t in ax.texts} >= {"a", "b"} and len(ax.collections) == 2


def test_nepali_digits_and_lakh():
    assert hp.to_nepali_digits("12,34,567.5") == "१२,३४,५६७.५"
    assert hp.lakh(12345678) == "1,23,45,678"
    with warnings.catch_warnings():
        warnings.simplefilter("error")                 # no missing-glyph warnings: the bundled font works
        ax = hp.bar({"काठमाडौं": 1234567, "पोखरा": 456789}, nepali=True, title="जनसंख्या")
        ax.figure.canvas.draw()
    assert any("१२,३४,५६७" in t.get_text() for t in ax.texts)


def test_bikram_sambat_axis():
    pytest.importorskip("nepali_datetime")
    assert hp.ad_to_bs(__import__("datetime").date(2026, 4, 14)) == (2083, 1, 1)
    df = pd.DataFrame({"date": pd.date_range("2025-04-14", "2026-04-13", freq="W"), "v": range(52)})
    ax = hp.line(df, "date", "v", calendar="bs", nepali=True)
    labels = [t.get_text() for t in ax.get_xticklabels()]
    assert labels[0] == "बैशाख २०८२" and all(lbl for lbl in labels)
    ax = hp.line(df, "date", "v", calendar="bs")
    assert ax.get_xticklabels()[0].get_text() == "Baisakh 2082"


def test_nepali_font_with_matplotlib_defaults():
    with matplotlib.rc_context(matplotlib.rcParamsDefault):
        matplotlib.use("Agg")
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            ax = hp.bar({"काठमाडौं": 5, "Pokhara": 3}, nepali=True, title="जनसंख्या 2026")
            ax.figure.canvas.draw()
        assert matplotlib.rcParams["font.family"][-1] == "Noto Sans Devanagari"
