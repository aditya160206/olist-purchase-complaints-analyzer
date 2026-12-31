# Post-Purchase Complaints Analysis

When bad reviews jump, I want to know two things: which product category it is, and what customers are actually complaining about. This app answers both using real orders from Olist, a Brazilian marketplace (January 2017 to August 2018).

**[Live Dashboard](https://olist-llm-triage.streamlit.app/)**

## What it does

1. **Finds spikes.** For any end date, it compares each category’s bad-review rate (1 or 2 stars) over the last 14 days with the 90 days before.
2. **Shows delivery performance.** Late-delivery and bad-review rates are plotted week by week.
3. **Labels complaints.** Gemini reads the Portuguese comments and sorts them into late or missing, wrong or incomplete, defective or poor quality, not as described, or other.
4. **Exports the result** as a CSV.

A category is flagged when its z-score is above 3 **and** its rate is up by more than 5 percentage points. All rates are calculated in SQL and pandas, not by the LLM.

## Screenshots

### 1. Categories flagged for the 14 days ending 14 March 2018
![Table of flagged categories](docs/screen1.png)

### 2. Weekly rates for electronics
![Weekly bad-review and late-delivery rates](docs/screen2.png)

### 3. Complaint reasons for the same category
![Bar chart of complaint reasons](docs/screen3.png)

### 4. LLM remarks
![Description](docs/screen4.png)

### 5. CSV file downloaded from the 'Download labelled complaints' option
![Description](docs/screen5.png)

## Results

I hand-labelled by translating 100 portugese bad-review comments and compared two methods against my labels:

| Method | Accuracy |
| --- | --- |
| Keyword matching | 54% |
| Gemini | 88% |

In the 14 days ending 14 March 2018:

- Health and beauty had a bad-review rate of 29.6%, against 14.1% in the 90 days before.
- In electronics, 24.6% of delivered orders were late, 15 points more than before. 15 of the 20 written complaints were about late or missing orders.
- Many categories spiked at once, which suggests a shared cause such as delivery rather than a problem with particular products. I haven’t proved this.

## Run it locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

For Gemini labelling, set the `GEMINI_API_KEY` environment variable first. Without it, leave the box unticked to use keyword matching.

To rebuild `orders.csv`, download the dataset, put the orders, order reviews, order items and products CSVs in `data/`, and run `python prepare_data.py`. Tests run with `python -m pytest`.

## Limitations

- 100 comments labelled by one person is a small test to determing the LLM accuracy over the entire dataset.
- Only the first item of each order is counted.
- Orders with no delivery date are left out of the late-delivery rate.
- Testing many categories at once raises the chance of false alarms.
- The written summary only sees the label counts and can overstate what they show. Check it against the table.

## Data and credits

[Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce), licensed CC BY-NC-SA 4.0. I joined and filtered the files. This is a non-commercial learning project!
