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

For a new study, [Hyperliquid’s historical-data documentation](https://hyperliquid.gitbook.io/hyperliquid-docs/historical-data) describes fill archives and notes potential requester-paid transfer costs. Check costs and permissions before accessing them. [Alternative.me’s index API](https://alternative.me/crypto/fear-and-greed-index/#api) supports historical CSV with `https://api.alternative.me/fng/?limit=0&format=csv` and requires prominent attribution. These sources are candidates for a new dataset. The provenance of the notebook’s original files remains unverified.

## Run locally

Requires Python 3.10 or newer.

```bash
git clone https://github.com/gargdev07/Trader-Performance-vs-Market-Sentiment.git
cd Trader-Performance-vs-Market-Sentiment
python -m venv .venv
```

On Windows, deeply nested checkout paths can exceed the Jupyter installation path limit. In that case, create and activate a shorter environment path, such as `python -m venv "$env:LOCALAPPDATA\venvs\sentiment"` followed by `& "$env:LOCALAPPDATA\venvs\sentiment\Scripts\Activate.ps1"`.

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
python regime_summary.py
python -m unittest discover -v
```

It predicts the next observed day’s positive PnL using current-day features. Training labels precede the cutoff, and evaluation uses future observations from held-out accounts. This tests a different question from the notebook’s random split. The synthetic scores do not reproduce its results.

The synthetic example produced 1,593 training examples and 377 future held-out examples. Majority and standardized nearest-centroid accuracy were 0.469 and 0.488. These values illustrate the workflow and carry no evidence about real traders.

### Regime comparison

`regime_summary.py` calculates each account’s mean daily PnL difference between Greed and Fear, then averages those paired differences. It reports a paired standardized effect and a percentile bootstrap interval resampling accounts. Shared market dates can introduce dependence across accounts, so the interval is illustrative. The chart uses synthetic data only.

![Synthetic paired regime comparison](reports/synthetic-regime.svg)

Use `python regime_summary.py --csv authorized.csv` for a separately authorized file with `account,regime,pnl` columns. Only Fear and Greed rows enter this comparison.

For authorized data, supply an account-day CSV with `account,date,trades,volume,pnl` and an appropriate ISO date cutoff.

```bash
python research_validation.py --csv account_days.csv --cutoff 2024-03-01
```

## Validation and limitations

The automated tests cover the separate synthetic validation and regime comparison workflows. The notebook contains analysis code and visual outputs, but the repository does not include the raw inputs or a pinned data snapshot, so those outputs cannot be independently reproduced from this repository alone. Re-run all cells after adding authorized input data and inspect the assumptions and output before relying on a result.

The synthetic workflow demonstrates time-based, account-aware validation and paired effect estimation. Applying these methods to the original notebook requires verified inputs and documented data permissions.

## Ownership

The notebook and analysis are attributed to Dev Garg in this repository. The README describes analytical experiments, not a validated trading strategy or investment advice.
