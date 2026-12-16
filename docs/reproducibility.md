# Reproducibility note

**The course notebook is the source of record for portfolio metrics.** Its saved execution reports **0.699565** development silhouette, **0.752895** holdout silhouette and **0.991791** mean stability ARI, with 18,653 development and 1,343 holdout records. The matching figures and result CSVs in `results/` were extracted from that notebook's **saved outputs**.

A modular reimplementation was tested in this build environment using the separately prepared 19-column CSV extract; it returned a **0.674469** development silhouette, **0.753563** holdout silhouette, **0.994871** mean ARI, and 18,658 development / 1,338 holdout records. These are **not** the same execution and should not be mixed with the original portfolio metrics. The 20,000-row quarter×corridor sample can depend on source representation, tie allocation and library environment; the precise reason for the observed difference has not been established.

To reproduce the **archived** run, start from the original World Bank Excel workbook and execute the preserved notebook, recording Python, pandas and scikit-learn versions. Run it from the repository root, ensuring that its data selection and outputs are examined before sharing results. The `src/` modules are a reusable implementation for future experiments, not a claim that all executions produce bit-for-bit-identical group assignments.

The `data/` directory intentionally does not redistribute the large World Bank workbook; obtain it from the [official data catalog](https://datacatalog.worldbank.org/search/dataset/0037898/remittance-prices-worldwide).
