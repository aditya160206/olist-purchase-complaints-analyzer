"""Joins the real Olist CSVs (put them in ./data) into one table, orders.csv."""
import pandas as pd

def read(name):
    df = pd.read_csv(f"data/{name}.csv")
    df.columns = df.columns.str.lower()
    return df

orders = read("olist_orders_dataset")
reviews = read("olist_order_reviews_dataset").drop_duplicates("order_id")
items = read("olist_order_items_dataset").drop_duplicates("order_id")  # first item of each order
products = read("olist_products_dataset")

df = (orders.merge(reviews, on="order_id").merge(items, on="order_id")
      .merge(products, on="product_id"))

def to_date(column):
    """Handles both 2018-03-14 and 14-03-2018 styles. Missing values stay empty."""
    text = df[column].astype("string")
    iso = text.str.match(r"\d{4}-").fillna(False).astype(bool)
    parsed = pd.to_datetime(text.where(iso), format="mixed")
    return parsed.fillna(pd.to_datetime(text.where(~iso), format="mixed", dayfirst=True)).dt.normalize()

dates = to_date("order_purchase_timestamp")
delivered = to_date("order_delivered_customer_date")
promised = to_date("order_estimated_delivery_date")
# 1 = arrived after the promised day, 0 = on time, empty = no delivery date
late = (delivered > promised).astype(float).where(delivered.notna() & promised.notna())

out = pd.DataFrame({
    "date": dates.dt.date,
    "category": df["product_category_name"].fillna("unknown"),
    "product": df["product_id"].str[:8],
    "bad_review": (df["review_score"] <= 2).astype(int),
    "late": late,
    "comment": df["review_comment_message"].fillna("").str.split().str.join(" "),
})
# The first and last months of the dataset are incomplete, so leave them out
out = out[(dates >= "2017-01-01") & (dates < "2018-08-21")]
out.sort_values("date").to_csv("orders.csv", index=False)
print(len(out), "real orders saved to orders.csv")
