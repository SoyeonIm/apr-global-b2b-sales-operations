"""Normalize and reconcile publicly observed retailer product identifiers."""
from pathlib import Path
import sqlite3
import pandas as pd

ROOT=Path(__file__).parent
def gtin_valid(code):
    return len(code)==13 and code.isdigit() and (10-sum(int(c)*(3 if i%2 else 1) for i,c in enumerate(code[:-1]))%10)%10==int(code[-1])
def reconcile():
    master=pd.read_csv(ROOT/'data/retailer_product_master.csv',dtype=str,keep_default_na=False)
    required=['product','market','retailer','identifier','identifier_type','source']
    assert not master[required].eq('').any().any()
    assert not master.duplicated(['market','retailer','identifier']).any()
    master['valid_gtin']=master['identifier'].map(gtin_valid)
    assert master.valid_gtin.all()
    with sqlite3.connect(':memory:') as db:
        master.to_sql('retailer_master',db,index=False)
        pairs=pd.read_sql_query((ROOT/'reconcile.sql').read_text(),db)
    assert len(pairs)==3
    return master,pairs

def profile():
    # Use explicit strings for identifiers; numeric conversion is confined to metrics.
    p=pd.read_csv(ROOT/'data/target_purchase_signals.csv',dtype={'product':str})
    inv=pd.read_csv(ROOT/'data/retail_expiry_signals.csv',dtype=str,keep_default_na=False)
    nz=pd.read_csv(ROOT/'data/nz_retail_snapshot.csv',dtype=str,keep_default_na=False)
    assert p['product'].is_unique and (p.monthly_purchase_floor>0).all()
    assert not inv.duplicated(['retailer','product']).any()
    assert not nz.duplicated(['product','size']).any()
    return {'purchase_rows':len(p),'expiry_rows':len(inv),'price_rows':len(nz),'clearance_rows':int(inv.clearance.eq('yes').sum()),'sold_out_rows':int(inv.display_status.eq('Sold out').sum())}
