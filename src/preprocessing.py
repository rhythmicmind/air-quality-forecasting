"""Prepare a single-station daily CO series."""
import pandas as pd


def load_daily(path, timestamp='Timestamp', pollutant='CO (mg/m3)', min_hours=18):
    df = pd.read_csv(path)
    df.columns = df.columns.str.strip()
    if 'Station Name' in df and df['Station Name'].dropna().nunique() > 1:
        raise ValueError('Input must contain a single station.')
    raw = df[timestamp].astype(str)
    iso = raw.str.match(r'^\d{4}-\d{2}-\d{2}')
    t = pd.to_datetime(raw, errors='coerce', format='mixed', dayfirst=True)
    t.loc[iso] = pd.to_datetime(raw.loc[iso], errors='coerce', format='mixed', dayfirst=False)
    x = pd.to_numeric(df[pollutant], errors='coerce').where(lambda v: v >= 0)
    s = pd.Series(x.values, index=t, name='CO_mg_m3').loc[t.notna().to_numpy()].sort_index()
    s = s.groupby(level=0).mean().resample('h').mean()
    daily = s.resample('D').mean().where(s.resample('D').count() >= min_hours)
    return daily


def training_series(s, max_gap=3):
    """Causal fill of short gaps only; reject remaining gaps."""
    s = s.ffill(limit=max_gap)
    first = s.first_valid_index()
    if first is None:
        raise ValueError('No usable training observations.')
    s = s.loc[first:]
    if s.isna().any():
        raise ValueError('Long gaps remain; select a continuous study period.')
    return s.asfreq('D')
