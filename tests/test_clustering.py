import numpy as np
import pandas as pd
from src.clustering import build_matrices
from src.evaluation import choose_k,describe_clusters


def test_no_validation_leakage():
    tr=pd.DataFrame({'fee_pct':[1.,2.,3.,4.],'fx_margin_pct':[1.,2.,2.,3.]})
    te=pd.DataFrame({'fee_pct':[1e8], 'fx_margin_pct':[1e8]})
    xtr,xte,b,imp,sc=build_matrices(tr,te)
    assert b['high']['fee_pct']<5
    assert xte.shape==(1,2)
    assert np.isfinite(xte).all()


def test_chooses_a_cluster_count_and_profiles():
    rng=np.random.default_rng(4)
    x=np.vstack([rng.normal([1,1],.1,size=(30,2)),rng.normal([6,6],.1,size=(30,2))])
    k,scores=choose_k(x,range(2,4))
    assert k==2
    assert len(scores)==2
    frame=pd.DataFrame({'fee_pct':x[:,0],'fx_margin_pct':x[:,1],
                         'total_cost_pct':x.sum(axis=1),'corridor':['A→B']*60,'provider':['p']*60})
    p=describe_clusters(frame,np.array([0]*30+[1]*30))
    assert p.observations.sum()==60
