"""Step 1: python evaluate.py make   Step 2: fill true_reason by hand.   Step 3: python evaluate.py score"""
import sys
import pandas as pd
import ai

if sys.argv[1:] == ["make"]:
    df = pd.read_csv("orders.csv")
    pool = df[(df.bad_review == 1) & df.comment.notna()].drop_duplicates("comment")
    pool.sample(100, random_state=1)[["comment"]].assign(true_reason="").to_csv(
        "labelled.csv", index=False, encoding="utf-8-sig", mode="x")  # "x" never overwrites your labels
else:
    d = pd.read_csv("labelled.csv", encoding="utf-8-sig").dropna()
    llm = ai.llm_labels(d.comment.tolist())
    print("Comments scored:", len(d))
    print("Keyword accuracy:", (d.comment.map(ai.keyword_label) == d.true_reason).mean())
    print("AI accuracy:", (d.comment.map(llm) == d.true_reason).mean())
