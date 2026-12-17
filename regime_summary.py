"""Summarize paired account-level differences between two sentiment regimes."""
import argparse
import csv
import random
from collections import defaultdict
from pathlib import Path
from statistics import mean, stdev

from research_validation import synthetic_rows


def summarize(rows, draws=2000):
    groups = defaultdict(lambda: defaultdict(list))
    for row in rows:
        if row["regime"] in ("Fear", "Greed"):
            groups[row["account"]][row["regime"]].append(float(row["pnl"]))
    differences = [mean(g["Greed"]) - mean(g["Fear"]) for g in groups.values()
                   if g["Fear"] and g["Greed"]]
    if len(differences) < 2:
        raise ValueError("At least two accounts with both regimes are required")
    rng = random.Random(42)
    samples = sorted(mean(rng.choices(differences, k=len(differences))) for _ in range(draws))
    sd = stdev(differences)
    return len(differences), mean(differences), samples[int(.025 * draws)], samples[int(.975 * draws)], mean(differences) / sd if sd else None


def chart(result):
    n, estimate, low, high, effect = result
    bound = max(abs(low), abs(high), abs(estimate), 1) * 1.2
    x = lambda value: 320 + 230 * value / bound
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 180" role="img" aria-labelledby="t d">
<title id="t">Synthetic regime comparison</title>
<desc id="d">Mean paired account difference in daily PnL, Greed minus Fear, with a 95 percent bootstrap interval.</desc>
<rect width="640" height="180" rx="12" fill="#172638"/>
<g font-family="Arial, sans-serif" fill="#eef5fa">
<text x="24" y="30" font-size="17" font-weight="bold">Synthetic regime comparison</text>
<text x="24" y="53" font-size="12">{n} paired accounts · Greed minus Fear daily PnL</text>
<path d="M90 100H550" stroke="#71849a"/><path d="M320 72V120" stroke="#aab8c7" stroke-dasharray="4 4"/>
<path d="M{x(low):.1f} 100H{x(high):.1f}" stroke="#65e1d0" stroke-width="5" stroke-linecap="round"/>
<circle cx="{x(estimate):.1f}" cy="100" r="6" fill="#a8a4ff"/>
<text x="320" y="136" text-anchor="middle" font-size="11">0</text>
<text x="24" y="162" font-size="12">Mean {estimate:.2f} · 95% interval [{low:.2f}, {high:.2f}]</text>
</g></svg>'''


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", help="Authorized CSV with account,regime,pnl")
    parser.add_argument("--svg", help="Write a chart for the synthetic example")
    args = parser.parse_args()
    if args.csv:
        with open(args.csv, newline="", encoding="utf-8") as source:
            rows = list(csv.DictReader(source))
    else:
        rows = synthetic_rows()
    result = summarize(rows)
    print("Accounts, mean difference, interval bounds, paired standardized effect:", result)
    if args.svg:
        if args.csv:
            raise SystemExit("SVG export is limited to synthetic examples")
        Path(args.svg).write_text(chart(result), encoding="utf-8")
