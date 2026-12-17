# Trader Performance vs Market Sentiment

An exploratory notebook that joins Hyperliquid trade records with the Bitcoin Fear & Greed Index and studies how activity and profitability measures vary across sentiment regimes.

## Questions explored

- How do trade frequency, traded volume, position size, and realized PnL vary by sentiment regime?
- Do daily activity measures differ between fear and greed observations?
- Can account-day features be grouped into descriptive behavioral clusters?
- How does a baseline classifier perform on profitability segments derived from the same analysis table?

## Analysis workflow

The notebook performs data quality checks, timestamp normalization, daily aggregation, feature construction, exploratory charts, a Mann–Whitney U comparison, four-cluster K-Means analysis, and a Random Forest classification experiment.

The cluster labels are heuristic descriptions assigned after clustering; they are not verified trader types. The classifier uses a random train/test split of account-day rows, so repeated accounts can appear in both partitions. Its report is exploratory and should not be read as out-of-time predictive validation. Association in this analysis does not establish that sentiment causes trader behavior or returns.

## Inputs and reproducibility

The notebook expects two CSV files at the repository root:

- `historical_data.csv` — execution-level trade records with account, direction, size, realized PnL, fees, and timestamp fields.
- `fear_greed_index.csv` — daily sentiment score and classification.

These input files are not included in the repository. Their source, collection period, licensing, and any filtering applied before analysis are not documented here yet. Obtain authorized copies, place them beside the notebook, and document their provenance before attempting to reproduce or publish results.

## Run locally

Requires Python 3.10 or newer.

```bash
git clone https://github.com/gargdev07/Trader-Performance-vs-Market-Sentiment.git
cd Trader-Performance-vs-Market-Sentiment
python -m venv .venv
```

Activate the environment, install dependencies, then launch the notebook:

```bash
python -m pip install -r requirements.txt
jupyter notebook Dev_Garg_Trader_Performance_vs_Market_Sentiment.ipynb
```

The analysis will not run from a clean clone until both input CSVs are supplied.

## Reproducible validation example

The separate example runs on deterministic synthetic account-day data with no private inputs.

```bash
python research_validation.py
python -m unittest discover -v
```

It predicts the next observed day’s positive PnL using current-day features. Training labels precede the cutoff, and evaluation uses future observations from held-out accounts. This tests a different question from the notebook’s random split. The synthetic scores do not reproduce its results.

For authorized data, supply an account-day CSV with `account,date,trades,volume,pnl` and an appropriate ISO date cutoff.

```bash
python research_validation.py --csv account_days.csv --cutoff 2024-03-01
```

## Validation and limitations

There is no automated test suite. The notebook contains analysis code and visual outputs, but the repository does not include the raw inputs or a pinned data snapshot, so those outputs cannot be independently reproduced from this repository alone. Re-run all cells after adding the authorized input data and inspect the assumptions and output before relying on a result.

Next improvements: document data provenance and licenses; add schema and quality checks for input files; use a time-based, account-aware validation design; record quantitative results with confidence intervals and effect sizes; and make the notebook runnable in a clean environment.

## Ownership

The notebook and analysis are attributed to Dev Garg in this repository. The README describes analytical experiments, not a validated trading strategy or investment advice.
