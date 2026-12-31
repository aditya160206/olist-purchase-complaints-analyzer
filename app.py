import pandas as pd
import streamlit as st
import ai
from analysis import category_spikes

st.title("Post-Purchase Complaints Analysis")
st.caption("The dataset chosen is the Olist orders from Brazil, 2017-18. A bad review is recognised as having either 1 or 2 stars.")
df = pd.read_csv("orders.csv", parse_dates=["date"])
df["date"] = df["date"].dt.date
df["comment"] = df["comment"].fillna("")

end = st.date_input("Choose an end date for a 14-day bad review spike period", value=pd.Timestamp("2018-03-14").date(),
                    min_value=pd.Timestamp("2017-05-01").date(), max_value=df["date"].max())
spikes = category_spikes(df, end)
if spikes.empty:
    st.warning("Not enough orders in this period.")
    st.stop()
st.dataframe(spikes, hide_index=True)

category = st.selectbox("Choose an item category", spikes["category"])
start = (pd.Timestamp(end) - pd.Timedelta(days=13)).date()

# Late delivery rate: chosen 14 days compared with the 90 days before
history = df[df.category == category]
recent_late = history[history.date.between(start, end)]["late"].mean()
earlier_late = history[history.date.between(start - pd.Timedelta(days=90), start - pd.Timedelta(days=1))]["late"].mean()
st.metric("Late delivery rate (delivered orders)", f"{recent_late:.1%}",
          delta=f"{(recent_late - earlier_late) * 100:+.1f} points vs previous 90 days", delta_color="inverse")

# Weekly rates: weeks are counted backwards from the end date, so the last week is a full one
past = history[history.date <= end].copy()
days_back = (pd.Timestamp(end) - pd.to_datetime(past["date"])).dt.days
past["week_ending"] = pd.Timestamp(end) - pd.to_timedelta(days_back // 7 * 7, unit="D")
weekly = past.groupby("week_ending")[["bad_review", "late"]].mean().tail(16) * 100
st.subheader("Weekly bad review and late delivery rate (%)")
st.line_chart(weekly.rename(columns={"bad_review": "Bad reviews", "late": "Late deliveries"}))

bad = df[(df.category == category) & (df.bad_review == 1) & df.date.between(start, end)].copy()
bad = bad[bad.comment != ""]
st.write(f"{len(bad)} bad reviews with a written comment")

use_ai = st.checkbox("Use GEMINI API")
if st.button("Analyze reasons") and len(bad):
    comments = sorted(bad["comment"].unique().tolist())
    try:
        labels = ai.llm_labels(comments) if use_ai else {c: ai.keyword_label(c) for c in comments}
        bad["reason"] = bad["comment"].map(labels)
        counts = bad["reason"].value_counts()
        st.bar_chart(counts)
        table = bad[["date", "product", "reason", "comment"]]
        st.dataframe(table, hide_index=True)
        st.download_button("Download labelled complaints",
                           table.to_csv(index=False).encode("utf-8-sig"),
                           file_name=f"{category}_{end}_complaints.csv",
                           mime="text/csv", on_click="ignore")
        if use_ai:
            st.subheader("LLM remarks on the complaint data")
            st.caption("Written by Gemini from the labelled complaints table above")
            st.write(ai.ask(f"Write 3 short bullet points in English for a manager about {category}: "
                            f"main problem, evidence, next step. Use only these counts: {counts.to_dict()}"))
    except Exception as e:
        st.error(f"Failed: {e}")
