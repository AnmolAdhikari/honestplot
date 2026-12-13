"""honestplot: charts whose defaults cannot exaggerate, with Nepali digits and Bikram Sambat dates.

    import honestplot as hp
    hp.bar(df, x="school", y="score")            # from zero, with 95% confidence intervals
    hp.line(df, x="date", y="price", calendar="bs", nepali=True)

The partner of chartaudit: chartaudit catches misleading charts, honestplot makes honest ones.
"""
from ._core import bar, lie_factor, line
from ._nepali import (
           ad_to_bs,
           bs_axis,
           lakh,
           nepali_axis,
           to_nepali_digits,
           use_nepali_font,
)
from ._stats import summarize, t95

__version__ = "0.1.0"
__all__ = [
           "__version__",
           "ad_to_bs",
           "bar",
           "bs_axis",
           "lakh",
           "lie_factor",
           "line",
           "nepali_axis",
           "summarize",
           "t95",
           "to_nepali_digits",
           "use_nepali_font",
]
