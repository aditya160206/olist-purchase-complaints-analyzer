import pandas as pd
from analysis import category_spikes
from ai import keyword_label

def test_spike_is_flagged():
    days = pd.date_range("2018-01-01", "2018-04-14")
    rows = [(d.date(), "toys", int(i % (2 if d >= pd.Timestamp("2018-04-01") else 10) == 0))
            for d in days for i in range(10)]
    df = pd.DataFrame(rows, columns=["date", "category", "bad_review"])
    assert category_spikes(df, "2018-04-14")["flag"].tolist() == [True]

def test_keyword_baseline():
    assert keyword_label("Ainda não recebi o produto") == "late_or_missing"
