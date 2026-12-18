"""Summarize archived per-topic trec_eval scores. Python 3.8+, standard library."""
import csv
from decimal import Decimal
from pathlib import Path
from statistics import mean

def load(path):
    runs = {}
    with path.open(newline="", encoding="utf-8") as source:
        for row in csv.DictReader(source):
            topics = runs.setdefault(row["system"], {})
            key = row["topic"]
            scores = tuple(Decimal(row[k]) for k in ("ap", "p10"))
            if key in topics or not all(0 <= v <= 1 for v in scores):
                raise ValueError(f"Duplicate or invalid row: {row}")
            topics[key] = scores
    expected = {f"q{i}" for i in range(2, 8)}
    if any(set(topics) != expected for topics in runs.values()):
        raise ValueError("Expected q2 through q7 for each system")
    return runs

def main():
    runs = load(Path(__file__).with_name("metrics.csv"))
    print(f"{'Configuration':27} {'MAP':>8} {'P@10':>8}")
    for name, topics in runs.items():
        ap, precision = zip(*topics.values())
        print(f"{name:27} {mean(ap):8.5f} {mean(precision):8.5f}")
    for left, right in [("Original_System", "Boosts"), ("Semantic", "ExtraParameters+Semantic")]:
        print(f"\n{right} minus {left} (average precision)")
        changes = [runs[right][q][0] - runs[left][q][0] for q in sorted(runs[left])]
        for topic, delta in zip(sorted(runs[left]), changes):
            print(f"{topic} {delta:+.4f}")
        print(f"Mean {mean(changes):+.5f}   Improved {sum(d > 0 for d in changes)}/{len(changes)}")

if __name__ == "__main__":
    main()
