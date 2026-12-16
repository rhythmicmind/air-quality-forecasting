# Financial Cost Intelligence — concise technical report

**Author:** Sri Advaita Varakavi, IIT Madras Zanzibar  
**Course:** Z3003 Data Mining: Scaling to Large Data  
**Faculty:** Prof. Innocent Nyalala and Prof. Mahendran Veeramani  
**Data:** World Bank Remittance Prices Worldwide (RPW), first transfer amount (CC1).

## Question and unit of analysis

**Question:** Can we identify distinct fee/FX-margin profiles among historical remittance service quotations?  
**Unit:** One published service offer for a sending–receiving corridor and survey quarter. This is **not** an observed customer transfer.

## Source and sampling

- Full post-2016 worksheet: **204,469 rows**.
- Window 2022Q1–2025Q3: **96,719 rows**.
- **887** negative-total-cost quotes identified, all with negative FX margins. Those were excluded from the nonnegative-cost clustering analysis, not labeled data errors.
- Up to **20,000** stratified offers selected by **quarter and corridor**; **19,996** had observed fee and FX margin.
- **18,653** development offers; **1,343** later-quarter offers from **2025Q3** reserved for validation.
- Missing cost components were not replaced by false zeros. The analytical dataset keeps distinct offer IDs even when selected attributes repeat.

## Data understanding and EDA

### Cost distributions

![CC1 cost distributions](../results/figures/distributions.png)

**Observation:** Costs are skewed; some services have substantially higher fees than the typical offer.  
**Inference:** Median and quantile summaries are more representative than means alone.  
**Limitation:** Extreme values are capped **for visual display**; analytical exclusions and model clipping are separately documented.

### Variation across survey quarters

![Quarterly bands](../results/figures/quarterly_cost_bands.png)

**Observation:** Median prices and interquartile ranges vary by quarter.  
**Inference:** Comparisons between providers should account for the survey period.  
**Limitation:** Repeated provider/corridor observations are not independent transactions.

### Providers and payment methods

![Provider-payment analysis](../results/figures/provider_payment_costs.png)

**Observation:** Median prices differ across reported service segments.  
**Inference:** Provider type and payment channel are useful descriptive variables for pricing analysis.  
**Limitation:** Corridor and service mix are plausible confounders; a segment average is not proof of a causal pricing effect.

### Corridors and matched-quarter reviews

![Corridor comparison](../results/figures/corridor_cost_comparison.png)

**Observation:** The same broad market contains high- and low-cost corridors.  
**Inference:** Pricing comparisons are more informative when conducted within the same corridor and quarter. The report found **31** corridor-quarter groups with at least three offers in each cluster and **46** corridor-quarter-payment groups with at least two per cluster.  
**Limitation:** Matching does not control for every service attribute, and does not demonstrate provider misconduct.

### East African corridors

![East African comparison](../results/figures/east_africa_corridors.png)

**Observation:** There were **1,467** East African observations in the development sample.  
**Inference:** Regional comparisons are possible for sufficiently represented corridors.  
**Limitation:** Do not generalize tiny corridor samples, and do not infer transfer volume or market share.

## Relationship tests

The notebook includes **Spearman correlation** for skewed numeric cost components and a **chi-square test** for categorical variables. Correlations between a component of total cost and the total are partly mechanical, because reported total cost is computed from fee and FX margin. **Corridor** is a plausible confounder when interpreting group differences.

## Modeling decisions

Features: **CC1 fee percentage** and **CC1 FX margin percentage**. Total cost is retained as an interpretation variable, not a redundant third clustering input. Bounds, median imputation, robust scaling, PCA and K-Means are fitted using development data only. The notebook shows Euclidean distance for two real offers and evaluates k=2–7.

![PCA variance](../results/figures/pca_scree.png)

![Cluster selection](../results/figures/k_selection.png)

## Results

| Metric | Result |
|---|---:|
| Chosen k | 2 |
| Development silhouette | 0.700 |
| Later-quarter silhouette | 0.753 |
| Mean stability ARI | 0.992 |

| Cluster | Development offers | Median fee % | Median FX % | Median total cost % |
|---|---:|---:|---:|---:|
| 0 | 17,210 | 2.50 | 1.62 | 4.45 |
| 1 | 1,443 | 15.49 | 1.50 | 17.50 |

![PCA projection of clusters](../results/figures/cluster_pca.png)

**Observation:** The smaller cluster (7.74% of development offers) has notably higher transfer fees; typical FX margins are comparatively similar across clusters.  
**Inference:** Cluster 1 is a **high-fee pricing profile**, not independently established overcharging.  
**Limitations:** Unreported FX margins, negative-total-cost exclusions, stratified sampling and historical time coverage affect external validity.

## Practical implications

1. Review relatively expensive quotations **within the same corridor and quarter**.
2. Where possible, compare the same payment method, speed and disclosure quality.
3. Flag opaque or incomplete price quotations for transparency follow-up rather than assuming a zero FX spread.
4. For 1,000× more data, partition by quarter and corridor, sample strategically and consider **MiniBatchKMeans**.

## Source and reproducibility

- World Bank, [Remittance Prices Worldwide](https://datacatalog.worldbank.org/search/dataset/0037898/remittance-prices-worldwide).
- Source notebook: [`notebooks/remittance_analysis.ipynb`](../notebooks/remittance_analysis.ipynb) (executed outputs preserved).
- Machine-readable metrics: [`results/evaluation_metrics.csv`](../results/evaluation_metrics.csv); cluster profiles: [`results/cluster_profiles.csv`](../results/cluster_profiles.csv).

*This markdown report summarizes the course analysis; the full notebook holds the formulas, tables, code and audit trail. All findings concern historical quotations.*
