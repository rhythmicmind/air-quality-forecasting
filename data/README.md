# RPW Data: download and provenance

**Source:** World Bank, [Remittance Prices Worldwide (RPW)](https://datacatalog.worldbank.org/search/dataset/0037898/remittance-prices-worldwide).

Dataset used in the original course analysis: complete RPW workbook covering 2011–2025 Q3, worksheet `Dataset (from Q2 2016)`. The analysis uses the first standardized transfer amount (CC1) and a 2022Q1–2025Q3 window.

## Reproduce the original course notebook

1. Download the World Bank RPW complete Excel workbook.
2. Place `rpw_dataset_2011_2025_q3.xlsx` at the repository root alongside `notebooks/`, or adjust `DATA_PATH` in the notebook to point to your downloaded workbook.
3. Open and run `notebooks/remittance_analysis.ipynb` top-to-bottom.
4. The notebook writes tables and plots to `rpw_outputs/`. The existing `results/` artifacts are retained from the matching original executed notebook and should not be mixed with outputs from later experimental runs.

## Run the modular CPU analysis

If you have `WorldBank_RPW_Core_2016_2025.csv` (the 19-column post-2016 source extract used for faster local analysis), place it in `data/` and run:

```bash
python -m src.clustering --csv data/WorldBank_RPW_Core_2016_2025.csv --output results/replication
```

The modular command is for reproducible experimentation; the preserved executed notebook is the authoritative source for the CV's reported figures. Do not use the 20,000-row `MiniProject_Data.csv` in place of the full source extract when reproducing the sampling step.

## Usage and interpretation

Cite the World Bank dataset. Follow its license/terms of use. The data represent *published service quotations*, not actual individual transfers or up-to-date consumer prices. Public dataset descriptions and provider names do not imply that any provider violated regulations.
