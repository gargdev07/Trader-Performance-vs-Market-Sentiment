"""A separate, reproducible account-day validation example."""
import argparse
import csv
import hashlib
import random
from collections import defaultdict
from datetime import date, timedelta
from statistics import mean, pstdev


def synthetic_rows():
    rng = random.Random(42)
    return [
        {"account": f"synthetic-{a}", "date": str(date(2024, 1, 1) + timedelta(days=d)),
         "trades": rng.randint(1, 30), "volume": round(rng.uniform(100, 5000), 2),
         "regime": "Fear" if d % 14 < 7 else "Greed",
         "pnl": round(rng.gauss(0, 120), 2)}
        for a in range(40) for d in range(90)
    ]


def held_out(account):
    return int(hashlib.sha256(account.encode()).hexdigest()[:8], 16) % 4 == 0


def split_examples(rows, cutoff):
    """Predict the next observed day's positive PnL from current-day features."""
    grouped = defaultdict(list)
    seen = set()
    for row in rows:
        account, day = str(row["account"]), date.fromisoformat(str(row["date"]))
        if (account, day) in seen:
            raise ValueError("Duplicate account-day")
        seen.add((account, day))
        grouped[account].append((day, float(row["trades"]), float(row["volume"]), float(row["pnl"])))
    train, test = [], []
    for account, days in grouped.items():
        days.sort()
        for current, following in zip(days, days[1:]):
            day, trades, volume, pnl = current
            target_day, _, _, target_pnl = following
            example = (account, day, target_day, (trades, volume, pnl), int(target_pnl > 0))
            if not held_out(account) and target_day < cutoff:
                train.append(example)
            elif held_out(account) and day >= cutoff:
                test.append(example)
    return train, test


def evaluate(train, test):
    """Compare a majority baseline with standardized nearest centroids."""
    labels = [e[4] for e in train]
    majority = int(sum(labels) > len(labels) / 2)
    columns = list(zip(*(e[3] for e in train)))
    scales = [pstdev(col) or 1 for col in columns]
    centroids = [
        [mean(e[3][i] for e in train if e[4] == label) for i in range(len(columns))]
        for label in (0, 1)
    ]
    def predict(features):
        distances = [sum(((v - c) / s) ** 2 for v, c, s in zip(features, centroid, scales))
                     for centroid in centroids]
        return int(distances[1] < distances[0])
    return (
        sum(e[4] == majority for e in test) / len(test),
        sum(e[4] == predict(e[3]) for e in test) / len(test),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", help="Authorized account-day CSV with account,date,trades,volume,pnl")
    parser.add_argument("--cutoff", default="2024-03-01")
    args = parser.parse_args()
    if args.csv:
        with open(args.csv, newline="", encoding="utf-8") as source:
            rows = list(csv.DictReader(source))
    else:
        rows = synthetic_rows()
    train, test = split_examples(rows, date.fromisoformat(args.cutoff))
    if not train or not test or len({e[4] for e in train}) < 2:
        raise SystemExit("Insufficient train or test examples")
    print(f"Training examples: {len(train)}; future unseen-account examples: {len(test)}")
    baseline, centroid = evaluate(train, test)
    print(f"Majority baseline accuracy: {baseline:.3f}")
    print(f"Standardized nearest-centroid accuracy: {centroid:.3f}")
    if not args.csv:
        print("Synthetic demonstration only. These scores do not reproduce the notebook.")


if __name__ == "__main__":
    main()
