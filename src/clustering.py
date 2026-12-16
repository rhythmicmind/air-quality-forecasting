"""Run a CPU-based replication of RPW remittance pricing segmentation.

Run: python -m src.clustering --csv data/WorldBank_RPW_Core_2016_2025.csv
The executed notebook remains the authoritative record for the published CV metrics.
"""
from __future__ import annotations
import argparse, json
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import RobustScaler
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from .preprocessing import prepare_offers, stratified_sample, load_csv
from .evaluation import choose_k,score_holdout,stability_ari,baselines,describe_clusters
from .visualization import plot_cost_distributions,plot_k_selection

FEATURES=['fee_pct','fx_margin_pct']


def build_matrices(train:pd.DataFrame,test:pd.DataFrame):
    """Quantile caps, median imputer and RobustScaler fitted on development data only."""
    bounds_lo=train[FEATURES].quantile(.01)
    bounds_hi=train[FEATURES].quantile(.99)
    def capped(rows):return rows[FEATURES].clip(lower=bounds_lo,upper=bounds_hi,axis=1)
    imputer=SimpleImputer(strategy='median').fit(capped(train))
    scaler=RobustScaler().fit(imputer.transform(capped(train)))
    Xtr=scaler.transform(imputer.transform(capped(train)))
    Xte=scaler.transform(imputer.transform(capped(test)))
    return Xtr,Xte,{'low':bounds_lo.to_dict(),'high':bounds_hi.to_dict()},imputer,scaler


def run(csv_path,output='results',max_rows=20000,seed=42):
    output=Path(output);(output/'figures').mkdir(parents=True,exist_ok=True)
    raw=load_csv(csv_path)
    filtered,quality=prepare_offers(raw)
    sample=stratified_sample(filtered,cap=max_rows,seed=seed)
    model_data=sample.dropna(subset=FEATURES).copy()
    if len(model_data)<300:raise ValueError('At least 300 complete pricing offers are required.')
    latest=model_data.period_id.max()
    train=model_data[model_data.period_id<latest].copy()
    test=model_data[model_data.period_id==latest].copy()
    if len(train)<300 or len(test)<30:raise ValueError('Insufficient development or holdout observations')
    Xtr,Xte,bounds,imputer,scaler=build_matrices(train,test)
    k,search=choose_k(Xtr,seed=seed)
    model=KMeans(n_clusters=k,random_state=seed,n_init=20).fit(Xtr)
    train['cluster']=model.labels_;test['cluster']=model.predict(Xte)
    stability=stability_ari(Xtr,model,k,seed=seed)
    validation=score_holdout(Xte,test.cluster.values,seed=seed)
    baseline=baselines(Xtr,model.labels_)
    profile=describe_clusters(train,model.labels_)
    # PCA is visualization/description, fitted on development data only.
    pca=PCA().fit(Xtr)
    search.to_csv(output/'k_search.csv',index=False)
    profile.to_csv(output/'cluster_profiles.csv',index=False)
    plot_cost_distributions(sample,output/'figures/distributions.png')
    plot_k_selection(search,k,output/'figures/k_selection.png')
    metrics={'source_rows':len(raw),'analysis_window_rows':quality['window_rows'],
             'sample_rows':len(sample),'modeled_rows':len(model_data),
             'development_rows':len(train),'holdout_rows':len(test),
             'holdout_quarter':test.period.iloc[0], 'selected_k':k,
             'development_silhouette':float(search.set_index('k').loc[k,'silhouette']),
             'holdout_silhouette':validation,'mean_stability_ari':float(np.mean(stability)),
             'pca_explained_variance_ratio':pca.explained_variance_ratio_.tolist(),
             'quality':quality,'baselines':baseline,
             'model_features':FEATURES}
    (output/'replication_metrics.json').write_text(json.dumps(metrics,indent=2))
    return metrics


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--csv',required=True,help='Source CSV extract (not a 20k-row sampled output)')
    p.add_argument('--output',default='results/replication')
    a=p.parse_args()
    print(json.dumps(run(a.csv,a.output),indent=2))

if __name__=='__main__':main()
