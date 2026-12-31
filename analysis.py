import sqlite3
import pandas as pd

def category_spikes(df, end, days=14, min_orders=50):
    """Compare each category's bad-review rate in the `days` up to `end` with the 90 days before."""
    end = pd.Timestamp(end)
    cut = end - pd.Timedelta(days=days - 1)
    start = cut - pd.Timedelta(days=90)
    con = sqlite3.connect(":memory:")
    df.assign(date=df["date"].astype(str)).to_sql("orders", con, index=False)
    out = pd.read_sql("""
        SELECT category,
               SUM(CASE WHEN date >= :cut THEN 1 ELSE 0 END) AS recent_orders,
               AVG(CASE WHEN date >= :cut THEN bad_review END) AS recent_rate,
               SUM(CASE WHEN date <  :cut THEN 1 ELSE 0 END) AS base_orders,
               AVG(CASE WHEN date <  :cut THEN bad_review END) AS base_rate
        FROM orders WHERE date BETWEEN :start AND :end GROUP BY category""",
        con, params={"cut": str(cut.date()), "start": str(start.date()), "end": str(end.date())})
    con.close()
    out = out[(out.recent_orders >= min_orders) & (out.base_orders >= min_orders)].copy()
    se = (out.base_rate * (1 - out.base_rate) / out.recent_orders) ** 0.5
    out["z_score"] = (out.recent_rate - out.base_rate) / se
    out["flag"] = (out.z_score > 3) & (out.recent_rate - out.base_rate > 0.05)
    return out.sort_values("z_score", ascending=False)
