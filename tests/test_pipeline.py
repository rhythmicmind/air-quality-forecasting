import numpy as np
import pandas as pd
from src.preprocessing import load_daily, training_series
from src.evaluation import metrics


def test_daily(tmp_path):
    p=tmp_path/'data.csv'; pd.DataFrame({'Timestamp':pd.date_range('2023-01-01',periods=48,freq='h').strftime('%Y-%m-%d %H:%M:%S'),'CO (mg/m3)':np.ones(48)}).to_csv(p,index=False)
    assert load_daily(p).tolist()==[1.,1.]


def test_metrics():
    assert metrics(pd.Series([1.,2.,np.nan]),pd.Series([2.,2.,5.]))['MAE']==.5


def test_causal_fill():
    s=pd.Series([1.,np.nan,3.],index=pd.date_range('2023-01-01',periods=3)); assert training_series(s).tolist()==[1.,1.,3.]
