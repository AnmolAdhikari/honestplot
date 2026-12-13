# honestplot

**Charts whose defaults cannot exaggerate.** Bars start at zero, uncertainty is shown, a cut axis is disclosed,
and Nepali digits, lakh/crore and Bikram Sambat dates are built in.

[![PyPI](https://img.shields.io/pypi/v/honestplot)](https://pypi.org/project/honestplot/)
[![CI](https://github.com/AnmolAdhikari/honestplot/actions/workflows/ci.yml/badge.svg)](https://github.com/AnmolAdhikari/honestplot/actions)
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/AnmolAdhikari/honestplot/blob/main/examples/quickstart.ipynb)

```bash
pip install honestplot             # add [nepali] for Bikram Sambat dates
```

```python
import honestplot as hp
hp.bar(df, x="school", y="score")                                   # from zero, with 95% intervals and n
hp.line(df, x="date", y="price", calendar="bs", nepali=True)        # बैशाख २०८३, साउन, कात्तिक ...
```

![A ranking chart, the same data with honestplot, and a Nepali chart on the Bikram Sambat calendar](https://raw.githubusercontent.com/AnmolAdhikari/honestplot/main/docs/example.png)

## The story

A district education office ranks its schools by average exam score. On the slide, Jumla's bar is a sliver next
to the others, and Jumla's head teacher spends the next month explaining. Two things made that chart lie:
its axis started at 48, so a gap of 7 points was drawn as a gap of 66 times its real size, and it showed an
average of **8 students** next to averages of 40 to 60 as if they were equally certain.

`honestplot.bar` draws the same data honestly: bars from zero, a 95% confidence interval on every average and
the number of rows behind it. Jumla's interval overlaps the others: the data do not show it is worse.

## What it does

| | |
|---|---|
| `hp.bar(df, x, y)` | Bars always start at zero (and include zero for negative values). One row per bar: the values. Several rows per bar: mean, 95% CI (Student's t) and n. Long names go horizontal automatically. `sort="desc"`, `highlight="Jumla"`. |
| `hp.line(df, x, y, by=...)` | Mean line with a shaded 95% band when there are several rows per x; one line per group, labelled at its end instead of a legend. A line may leave out zero to show change, but then the chart **says so**: a note ("y-axis starts at 54.8, not 0") and a break mark on the axis. `zero=True` always includes zero. |
| `calendar="bs"` | A date axis labelled with Bikram Sambat months: बैशाख २०८३, जेठ, असार ... or Baisakh 2083 (needs `pip install honestplot[nepali]`). |
| `nepali=True` | Nepali digits (१२,३४,५६७) with lakh/crore grouping, Nepali notes, and a bundled Noto Sans Devanagari font, so Nepali text renders on any computer, Google Colab included. |
| `hp.lie_factor(ax)` | Tufte's lie factor of any bar chart: 1.0 is honest; a chart of 98 vs 102 with the axis starting at 95 scores 32.7. |
| `hp.summarize(df, x, y)` | The numbers behind a chart: mean, 95% CI, n for each group. |
| `hp.lakh`, `hp.to_nepali_digits`, `hp.nepali_axis(ax)`, `hp.bs_axis(ax)` | The pieces, for your own matplotlib charts. |

Everything returns a matplotlib `Axes`, so you can keep styling it. Only pandas and matplotlib are required;
no scipy needed for the intervals.

## Part of *Statistics That Lie*

A free series of Python tools that catch numbers which are true but misleading, by
[Anmol Adhikari](https://github.com/AnmolAdhikari). honestplot is the partner of
[chartaudit](https://github.com/AnmolAdhikari/chartaudit): chartaudit catches misleading charts, honestplot makes
honest ones. For maps of Nepal, see [nepalmap](https://github.com/AnmolAdhikari/nepalmap).

MIT licence. The bundled Noto Sans Devanagari font is under the SIL Open Font License 1.1
(`src/honestplot/fonts/OFL.txt`).
