# Financial Cost Intelligence

**Discovering remittance pricing patterns with interpretable data mining**

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](#quick-start) [![Technique](https://img.shields.io/badge/Method-K--Means-365b80)](#method) [![Data](https://img.shields.io/badge/Data-World%20Bank%20RPW-365b80)](https://datacatalog.worldbank.org/search/dataset/0037898/remittance-prices-worldwide)

Course project for **Z3003 Data Mining: Scaling to Large Data**, IIT Madras Zanzibar.  
**Faculty:** Prof. Innocent Nyalala and Prof. Mahendran Veeramani.

## Why this matters

International remittance prices vary considerably across transfer corridors, service providers and payment methods. This project studies **published historical price quotations** to identify interpretable high- and low-cost pricing profiles. Such segmentation may help fintech teams, banks and regulators prioritize *like-for-like* pricing reviews; it **does not prove overcharging**.

**Research question:** Can distinct pricing profiles be identified using transfer fees and foreign-exchange margins, and what distinguishes relatively expensive offers?

## Verified project results

These results come from the **preserved executed notebook** (`notebooks/remittance_analysis.ipynb`), not from a retrained model or a different execution.

| Measure | Result |
|---|---:|
| Post-2016 source worksheet rows | 204,469 |
| Records in 2022Q1–2025Q3 | 96,719 |
| Reproducibly sampled nonnegative-cost offers | 20,000 |
| Complete offers with fee and FX margin | 19,996 |
| Development / later-quarter validation | 18,653 / 1,343 |
| Selected clusters | 2 |
| Development silhouette | **0.700** |
| Later-quarter silhouette (2025Q3) | **0.753** |
| Mean cluster stability ARI | **0.992** |

### Two pricing profiles

| Profile | Development offers | Median transfer fee | Median FX margin | Median total cost |
|---|---:|---:|---:|---:|
| Cluster 0: lower-fee profile | 17,210 | 2.50% | 1.62% | 4.45% |
| Cluster 1: higher-fee profile | 1,443 | 15.49% | 1.50% | 17.50% |

Cluster labels are arbitrary. The small high-cost cluster is **primarily distinguished by transfer fees**, not FX margins. Compare offers only within comparable corridors, periods and service types. See [`docs/report.md`](docs/report.md) for analysis notes and limitations.

## Selected visuals

| Distribution of recorded prices | Cluster-count selection |
|---|---|
| ![Cost distributions](results/figures/distributions.png) | ![Silhouette and elbow](results/figures/k_selection.png) |

| Pricing groups in PCA projection | East African corridor costs |
|---|---|
| ![PCA projection](results/figures/cluster_pca.png) | ![East African corridors](results/figures/east_africa_corridors.png) |

Additional figures are under [`results/figures`](results/figures).

## Method

1. **Data quality:** inspect numeric and categorical fields, missingness, outliers, duplicate source observations, and negative reported total costs.
2. **Sampling:** use **2022Q1–2025Q3**; proportionally sample up to **20,000 offers**, stratified by **quarter × corridor**, with fixed seed 42.
3. **Features:** compute fee as a percentage of the transfer amount and use the published CC1 FX margin. *Total cost is not an independent clustering input*, because it combines those components.
4. **Time split:** use records before **2025Q3** for development and reserve **2025Q3** for temporal validation.
5. **Fit only on development:** 1st/99th percentile clipping limits, median imputation, **RobustScaler**, PCA and K-Means; use no future-period observations for parameter choices.
6. **Evaluation:** compare k=2–7 by development silhouette and inertia, include k=1/random-partition baselines, measure repeated-fit **ARI stability**, and report later-quarter silhouette using fixed centroids.
7. **Interpretation:** characterize fee and FX structure, analyze provider/payment segments and East African corridors while explicitly discussing confounding and uneven sample coverage.

**Data quality note:** Among the 96,719 in-window source offers, 887 have negative reported total costs due to negative FX margins. These are not automatically errors; they were excluded from the nonnegative-cost primary segmentation, with the exclusion recorded as a limitation. Source rows are not deduplicated merely because reduced selected fields coincide.

## Quick start

Requirements: Python 3.10+; CPU is sufficient.

```bash
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
```

**Option A — Original course analysis (authoritative)**

1. Download the [World Bank RPW complete dataset](https://datacatalog.worldbank.org/search/dataset/0037898/remittance-prices-worldwide).
2. Put `rpw_dataset_2011_2025_q3.xlsx` in the repository root.
3. Open `notebooks/remittance_analysis.ipynb` from the repository root, or set `DATA_PATH` explicitly.
4. Run all cells. The notebook includes EDA, statistical tests, worked Euclidean distance, PCA, K-Means and PDF generation.

**Option B — Modular pipeline (for reuse)**

Using the 19-column source extract described in [`data/README.md`](data/README.md):

```bash
python -m src.clustering --csv data/WorldBank_RPW_Core_2016_2025.csv --output results/replication
```

The modular script creates `k_search.csv`, `cluster_profiles.csv`, `replication_metrics.json` and two diagnostic figures. Use its output to verify reproducibility; if it differs from the archived results, investigate differences in input files, sampling, environment and sklearn version before citing it.

### Run tests

```bash
python -m pytest -q
```

## Repository layout

```text
financial-cost-intelligence/
├── notebooks/remittance_analysis.ipynb
├── src/{preprocessing,clustering,evaluation,visualization}.py
├── data/README.md
├── results/{cluster_profiles.csv,evaluation_metrics.csv,k_search.csv,figures/}
├── docs/report.md
├── tests/
├── .gitignore
├── requirements.txt
└── README.md
```

## Reproducibility and caveats

See [`docs/reproducibility.md`](docs/reproducibility.md) for a transparent comparison of the archived run and a separately tested modular reimplementation. **Do not combine their metrics in the same report.**

- The GitHub repository **does not redistribute the 49 MB source workbook**. Download it from the World Bank; see `data/README.md`.
- The archived notebook outputs and `results/` plots are from one **matching execution** with silhouette 0.700, holdout 0.753, stability ARI 0.992.
- Price observations are historical *service quotations*, not actual customer transactions or market shares.
- Reported pricing differences are descriptive; differences in corridor, quarter, payment mode, transfer speed and disclosure may explain part of the association.
- The notebook includes an AI/tool-use note. Verify this against your actual workflow and institution's acknowledgement requirements.

## Attribution

**Dataset:** World Bank, [Remittance Prices Worldwide](https://datacatalog.worldbank.org/search/dataset/0037898/remittance-prices-worldwide). Original source and methodology are credited in the notebook and report. Libraries: pandas, NumPy, SciPy, scikit-learn, matplotlib and ReportLab.
