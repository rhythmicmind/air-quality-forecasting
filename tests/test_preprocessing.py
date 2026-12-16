import pandas as pd
from src.preprocessing import quarter_key, prepare_offers, stratified_sample


def fixture():
    return pd.DataFrame({
        'id':[11,12,13,14], 'period':['2022_1Q','2022_2Q','2025_3Q','2025_3Q'],
        'source_name':['A','A','B','B'],'destination_name':['B','B','A','A'],
        'firm':['x','x','y','y'], 'firm_type':['Bank']*4,
        'payment_instrument':['Cash']*4,'speed_actual':['Same day']*4,
        'cc1_lcu_amount':[100,100,200,100], 'cc1_lcu_fee':[2,4,8,0],
        'cc1_fx_margin':[1,-6,2,0],'cc1_total_cost':[3,-2,6,0]})


def test_quarter_formats():
    assert quarter_key('2025_3Q')==(2025,3)
    assert quarter_key('2023Q4')==(2023,4)
    assert quarter_key('Q1 2022')==(2022,1)


def test_preserves_negative_audit_but_excludes_from_primary_model():
    clean,audit=prepare_offers(fixture())
    assert audit['negative_total_cost_rows']==1
    assert audit['negative_total_with_negative_fx_margin']==1
    assert len(clean)==3
    assert clean.fee_pct.tolist()==[2,4,0]
    assert clean.period.tolist()==['2022Q1','2025Q3','2025Q3']


def test_stratified_sample_size_is_reproducible():
    a,_=prepare_offers(fixture())
    b=stratified_sample(a,cap=2,seed=42)
    c=stratified_sample(a,cap=2,seed=42)
    assert len(b)==2
    pd.testing.assert_frame_equal(b,c)
