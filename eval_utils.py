import os
import pandas as pd
import numpy as np
from datetime import date

GAIN_MAP = {"Exact": 1.0, "Partial": 0.5, "Irrelevant": 0.0}
RELEVANT_LABELS = ["Exact", "Partial"]

def ndcg_at_k(hits, q_labels, k=10):
    """nDCG@k for one query. Returns None if the query has no relevant products."""
    discounts = 1 / np.log2(np.arange(2, k + 2))
    label_map = dict(zip(q_labels["product_id"], q_labels["label"]))

    ideal = sorted([GAIN_MAP.get(l, 0.0) for l in q_labels["label"]], reverse=True)[:k]
    idcg = sum(g * d for g, d in zip(ideal, discounts))
    if idcg == 0:
        return None

    gains = [GAIN_MAP.get(label_map.get(int(h["_id"])), 0.0) for h in hits[:k]]
    return sum(g * d for g, d in zip(gains, discounts)) / idcg

def save_results(rows, name):
    """Save a list of result dicts to results/<name>.csv and return the DataFrame."""
    os.makedirs("results", exist_ok=True)
    df = pd.DataFrame(rows).round(3)
    df.to_csv(f"results/{name}.csv", index=False)
    return df

def rbo(list_a, list_b, p=0.9):
    
    k = min(len(list_a), len(list_b))
    if k == 0:
        return 0.0
    overlap, total = 0, 0.0
    seen_a, seen_b = set(), set()
    for d in range(1, k + 1):
        seen_a.add(list_a[d - 1])
        seen_b.add(list_b[d - 1])
        overlap = len(seen_a & seen_b)
        total += (overlap / d) * p ** d
    return (overlap / k) * p ** k + ((1 - p) / p) * total

def precision_at_k(hits, q_labels, k=1, relevant=RELEVANT_LABELS):
    """Precision@k for one query. Returns None if the query has no relevant products."""
    if not q_labels["label"].isin(relevant).any():
        return None
    label_map = dict(zip(q_labels["product_id"], q_labels["label"]))
    good = sum(1 for h in hits[:k] if label_map.get(int(h["_id"])) in relevant)
    return good / k

def save_run(query_ids, scores, name, metric, notebook):
    """Save per-query scores to results/runs/<today>/<notebook>/<name>.csv."""
    folder = f"results/runs/{date.today().isoformat()}/{notebook}"
    os.makedirs(folder, exist_ok=True)
    path = f"{folder}/{name}.csv"
    pd.DataFrame({"query_id": query_ids, metric: scores}).to_csv(path, index=False)
    print("saved", path)

def load_run(name, run_date, notebook):
    """Load per-query scores from results/runs/<run_date>/<notebook>/<name>.csv."""
    return pd.read_csv(f"results/runs/{run_date}/{notebook}/{name}.csv")