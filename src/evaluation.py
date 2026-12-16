"""Model-independent clustering quality and stability measures."""
from __future__ import annotations
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score, adjusted_rand_score


def choose_k(X, ks=range(2,8), seed=42, max_silhouette_rows=2000):
    scores=[]
    for k in ks:
        model=KMeans(n_clusters=k,random_state=seed,n_init=10,max_iter=300).fit(X)
        s=silhouette_score(X,model.labels_,sample_size=min(len(X),max_silhouette_rows),random_state=seed)
        scores.append({'k':k,'silhouette':float(s),'inertia':float(model.inertia_)})
    ranking=pd.DataFrame(scores)
    best=int(ranking.loc[ranking.silhouette.idxmax(),'k'])
    return best,ranking


def score_holdout(X, labels,seed=42):
    if len(X)<100 or np.unique(labels).size<2:
        return float('nan')
    return float(silhouette_score(X,labels,sample_size=min(2000,len(X)),random_state=seed))


def stability_ari(X,final_model,k,seed=42):
    rng=np.random.default_rng(77)
    anchor_idx=rng.choice(len(X),size=min(2000,len(X)),replace=False)
    labels=final_model.predict(X[anchor_idx])
    ari=[]
    for i in range(5):
        idx=np.random.default_rng(100+i).choice(len(X),size=int(.8*len(X)),replace=False)
        alternative=KMeans(n_clusters=k,random_state=300+i,n_init=10).fit(X[idx])
        ari.append(float(adjusted_rand_score(labels,alternative.predict(X[anchor_idx]))))
    return ari


def baselines(X, labels):
    """k=1 and shuffled-label within-cluster sums of squared distances."""
    one=((X-X.mean(axis=0))**2).sum()
    shuffled=np.random.default_rng(42).permutation(labels)
    total=sum(((X[shuffled==c]-X[shuffled==c].mean(axis=0))**2).sum()
              for c in np.unique(shuffled) if np.any(shuffled==c))
    return {'k1_wcss':float(one),'random_partition_wcss':float(total)}


def describe_clusters(frame, labels):
    tmp=frame.copy()
    tmp['cluster']=labels
    summary=tmp.groupby('cluster').agg(observations=('cluster','size'),
        median_fee_pct=('fee_pct','median'),median_fx_margin_pct=('fx_margin_pct','median'),
        median_total_cost_pct=('total_cost_pct','median'),
        mean_total_cost_pct=('total_cost_pct','mean'),
        corridors=('corridor','nunique'),providers=('provider','nunique'))
    summary['share_pct']=(100*summary.observations/len(tmp)).round(2)
    return summary.reset_index()
