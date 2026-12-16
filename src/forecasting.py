"""Box–Jenkins identification, estimation and diagnostics."""
import itertools
import pandas as pd
from statsmodels.tsa.stattools import adfuller, kpss
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.stats.diagnostic import acorr_ljungbox


def stationarity(s):
    return {'ADF_p': adfuller(s, autolag='AIC')[1], 'KPSS_p': kpss(s, regression='c', nlags='auto')[1]}


def select_models(train, d, orders=None):
    orders = orders or [(p,d,q) for p,q in itertools.product(range(4), repeat=2)]
    rows, fits = [], {}
    for order in orders:
        try:
            fit = ARIMA(train, order=order).fit()
            if not fit.mle_retvals.get('converged', True):
                raise ValueError('Optimizer did not converge')
            resid = fit.resid.iloc[fit.loglikelihood_burn:]
            p,d,q = order
            lag = max(10,p+q+1)
            lb = acorr_ljungbox(resid, lags=[lag], model_df=p+q, return_df=True)
            rows.append(dict(order=str(order), AIC=fit.aic, BIC=fit.bic, Ljung_Box_p=lb.lb_pvalue.iloc[0], status='ok'))
            fits[str(order)] = fit
        except Exception as e:
            rows.append(dict(order=str(order), status=str(e)))
    table = pd.DataFrame(rows)
    if not fits:
        raise RuntimeError('No candidate converged.')
    table = table.sort_values('AIC', na_position='last')
    adequate = table[table.Ljung_Box_p > .05]
    chosen = (adequate if len(adequate) else table).iloc[0].order
    return fits[chosen], table, bool(len(adequate))
