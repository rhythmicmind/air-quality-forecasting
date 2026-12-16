import numpy as np
import pandas as pd


def metrics(actual, predicted):
    paired = pd.concat([actual.rename('actual'), predicted.rename('predicted')], axis=1).dropna()
    if paired.empty:
        raise ValueError('No aligned observed test values.')
    e = paired.actual - paired.predicted
    return {'MAE': float(e.abs().mean()), 'RMSE': float(np.sqrt((e**2).mean())), 'n': len(e)}
