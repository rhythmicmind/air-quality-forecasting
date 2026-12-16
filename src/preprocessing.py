"""Data preparation matching the course notebook's pricing-segmentation protocol.

Input: post-2016 World Bank RPW CSV (or source-column extract).
Output: service-offer observations with directly observed cost components.
"""
from __future__ import annotations

import re
from pathlib import Path
import numpy as np
import pandas as pd

REQUIRED = {
    'period', 'source_name', 'destination_name', 'cc1_lcu_amount',
    'cc1_lcu_fee', 'cc1_fx_margin', 'cc1_total_cost'
}


def quarter_key(value: object) -> tuple[int | None, int | None]:
    """Read RPW strings such as '2025_3Q', '2025Q3' and 'Q3 2025'."""
    if pd.isna(value):
        return None, None
    s = str(value).strip().upper()
    for pattern in (r'(?<!\d)(20\d{2})[_\-/ ]+([1-4])Q\b',
                    r'(?<!\d)(20\d{2})\D*Q\s*([1-4])',
                    r'Q\s*([1-4])\D*(20\d{2})'):
        match = re.search(pattern, s)
        if match:
            if pattern.startswith('Q'):
                return int(match.group(2)), int(match.group(1))
            return int(match.group(1)), int(match.group(2))
    return None, None


def to_numeric(series: pd.Series) -> pd.Series:
    return pd.to_numeric(series.astype(str).str.replace(',', '', regex=False)
                         .str.replace('%', '', regex=False), errors='coerce')


def prepare_offers(raw: pd.DataFrame, start=(2022, 1), end=(2025, 3)) -> tuple[pd.DataFrame, dict]:
    """Retain first transfer amount (CC1); audit rather than silently discard negative totals.

    Returns nonnegative-cost records and a quality report. A negative FX margin
    may produce a negative total cost; these are not automatically data errors.
    """
    missing = REQUIRED.difference(raw.columns)
    if missing:
        raise ValueError(f'Missing RPW columns: {sorted(missing)}')
    raw = raw.copy()
    parsed = raw['period'].map(quarter_key)
    raw['year'] = [v[0] for v in parsed]
    raw['quarter'] = [v[1] for v in parsed]
    mask = (((raw.year > start[0]) | ((raw.year == start[0]) & (raw.quarter >= start[1]))) &
            ((raw.year < end[0]) | ((raw.year == end[0]) & (raw.quarter <= end[1]))))
    subset = raw.loc[mask].copy()
    if subset.empty:
        raise ValueError('No records in the required window (2022Q1–2025Q3).')
    out = pd.DataFrame(index=subset.index)
    out['year'] = subset.year.astype(int)
    out['quarter'] = subset.quarter.astype(int)
    out['period_id'] = out.year*4+out.quarter
    out['period'] = out.year.astype(str)+'Q'+out.quarter.astype(str)
    for output, field in [('source','source_name'),('destination','destination_name'),
                          ('provider','firm'),('provider_type','firm_type'),
                          ('payment','payment_instrument'),('speed','speed_actual')]:
        out[output] = subset[field].astype('string').str.strip().fillna('Unreported') if field in subset else 'Unreported'
    out['source_id'] = subset.id.astype(str) if 'id' in subset else subset.index.astype(str)
    out['amount_lcu'] = to_numeric(subset.cc1_lcu_amount)
    out['fee_lcu'] = to_numeric(subset.cc1_lcu_fee)
    out['fee_pct'] = 100*out.fee_lcu/out.amount_lcu.replace(0, np.nan)
    out['fx_margin_pct'] = to_numeric(subset.cc1_fx_margin)
    out['total_cost_pct'] = to_numeric(subset.cc1_total_cost)
    out['corridor'] = out.source.astype(str)+' → '+out.destination.astype(str)
    negative = out.total_cost_pct.lt(0)
    quality = {
        'raw_rows':len(raw), 'window_rows':len(out),
        'negative_total_cost_rows':int(negative.sum()),
        'negative_total_with_negative_fx_margin':int((negative & out.fx_margin_pct.lt(0)).sum()),
        'negative_fee_rows':int(out.fee_pct.lt(0).sum()),
        'missing_fee':int(out.fee_pct.isna().sum()),
        'missing_fx_margin':int(out.fx_margin_pct.isna().sum()),
        'projected_field_collisions':int(out.drop(columns=['source_id']).duplicated().sum()),
    }
    clean = out.loc[(out.fee_pct.isna() | out.fee_pct.ge(0)) &
                    (out.total_cost_pct.isna() | out.total_cost_pct.ge(0))].copy()
    return clean, quality


def stratified_sample(frame:pd.DataFrame, cap:int=20_000, seed:int=42) -> pd.DataFrame:
    """Proportional quarter×corridor sample with reproducible remainder allocation."""
    if len(frame) <= cap:
        return frame.sample(frac=1, random_state=seed).reset_index(drop=True)
    strata = frame.period.astype(str)+'|'+frame.corridor.astype(str)
    sizes = strata.value_counts().sort_index()
    exact = cap*sizes/len(frame)
    quotas = np.floor(exact).astype(int)
    remaining = cap-int(quotas.sum())
    if remaining:
        priority = (exact-quotas).sort_values(ascending=False)
        quotas.loc[priority.index[:remaining]] += 1
    rng = np.random.default_rng(seed)
    chunks = []
    for key,group in frame.groupby(strata,sort=True):
        n=int(quotas.loc[key])
        if n:
            chunks.append(group.sample(n=n,random_state=int(rng.integers(1,2**31-1))))
    return pd.concat(chunks,ignore_index=True).sample(frac=1,random_state=seed).reset_index(drop=True)


def load_csv(path:str|Path) -> pd.DataFrame:
    """Read the source extract. To run from Excel use the original Jupyter notebook."""
    return pd.read_csv(path,low_memory=False)
