import argparse
from pathlib import Path
import json
import pandas as pd
import matplotlib.pyplot as plt
from statsmodels.graphics.tsaplots import plot_acf, plot_pacf
from statsmodels.tsa.seasonal import STL
from src.preprocessing import load_daily, training_series
from src.forecasting import stationarity, select_models
from src.evaluation import metrics


def run(path, horizon=30, d=None, start=None, end=None, output='results'):
    out = Path(output); figs = out/'figures'; figs.mkdir(parents=True, exist_ok=True)
    series = load_daily(path).loc[start:end]
    if len(series) < horizon+100: raise ValueError('Choose a longer study period.')
    train = training_series(series.iloc[:-horizon]); test = series.iloc[-horizon:]
    tests = []
    for i in range(3):
        s = train
        for _ in range(i): s = s.diff().dropna()
        tests.append({'d':i, **stationarity(s)})
    pd.DataFrame(tests).to_csv(out/'stationarity.csv',index=False)
    if d is None:
        d = next((r['d'] for r in tests if r['ADF_p']<.05 and r['KPSS_p']>=.05),None)
        if d is None: raise ValueError('Stationarity tests disagree; inspect plots and choose --d explicitly.')
    s = train
    for _ in range(d): s = s.diff().dropna()
    fig, axes = plt.subplots(2,1,figsize=(10,6)); plot_acf(s,lags=40,ax=axes[0]); plot_pacf(s,lags=40,ax=axes[1],method='ywm'); fig.tight_layout(); fig.savefig(figs/'acf_pacf.png'); plt.close(fig)
    ax=train.plot(figsize=(10,4),title='Training CO concentration'); ax.set_ylabel('mg/m³'); ax.figure.savefig(figs/'training_series.png'); plt.close(ax.figure)
    fig=STL(train,period=7,robust=True).fit().plot(); fig.savefig(figs/'weekly_stl.png'); plt.close(fig)
    fit, table, adequate=select_models(train,d); table.to_csv(out/'model_selection.csv',index=False)
    fig=fit.plot_diagnostics(figsize=(10,7)); fig.tight_layout(); fig.savefig(figs/'residual_diagnostics.png'); plt.close(fig)
    pred=fit.get_forecast(steps=horizon).summary_frame(alpha=.05)
    pred.index=test.index
    naive=pd.Series(train.iloc[-1],index=test.index)
    pd.DataFrame([{'model':'Naive',**metrics(test,naive)}, {'model':str(fit.model.order),**metrics(test,pred['mean'])}]).to_csv(out/'forecast_metrics.csv',index=False)
    pred.assign(actual=test,naive=naive).to_csv(out/'forecast.csv')
    fig,ax=plt.subplots(figsize=(10,4)); train.tail(90).plot(ax=ax,label='Training'); test.plot(ax=ax,label='Observed'); pred['mean'].plot(ax=ax,label='ARIMA'); ax.fill_between(test.index,pred['mean_ci_lower'].to_numpy(),pred['mean_ci_upper'].to_numpy(),alpha=.2,label='95% prediction interval'); ax.legend(); ax.set_ylabel('CO (mg/m³)'); fig.tight_layout(); fig.savefig(figs/'forecast.png'); plt.close(fig)
    summary={'order':fit.model.order,'diagnostics_passed':adequate,'train_days':len(train),'test_days':len(test),'test_observed':int(test.notna().sum()),'raw_daily_missing':int(series.isna().sum()),'train_start':str(train.index[0]),'test_end':str(test.index[-1])}
    (out/'run_summary.json').write_text(json.dumps(summary,indent=2)); (out/'model_summary.txt').write_text(str(fit.summary())); print(summary)

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('csv'); p.add_argument('--horizon',type=int,default=30); p.add_argument('--d',type=int,choices=[0,1,2]); p.add_argument('--start'); p.add_argument('--end'); p.add_argument('--output',default='results'); a=p.parse_args(); run(a.csv,a.horizon,a.d,a.start,a.end,a.output)
