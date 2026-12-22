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


def target_item_master():
    data=pd.read_csv(ROOT/'data/target_item_master.csv',dtype=str,keep_default_na=False)
    assert not data.eq('').any().any()
    for col in ['product','tcin','upc','dpci']:
        assert data[col].is_unique
    assert data.upc.map(gtin_valid).all()
    return data


def bundle_review():
    from decimal import Decimal
    items=target_item_master()
    components=pd.read_csv(ROOT/'data/target_bundle_components.csv',dtype=str,keep_default_na=False)
    assert not components.duplicated(['bundle_tcin','component_tcin']).any()
    with sqlite3.connect(':memory:') as db:
        items.to_sql('items',db,index=False)
        components.to_sql('components',db,index=False)
        rows=pd.read_sql_query('SELECT c.*, i.product,i.pack,i.upc,i.price_usd,i.source AS item_source FROM components c JOIN items i ON c.component_tcin=i.tcin ORDER BY c.rowid',db)
    assert len(rows)==len(components)==4
    assert rows.bundle_tcin.nunique()==1
    assert rows.qty.eq('1').all()
    total=sum(Decimal(r.price_usd)*int(r.qty) for r in rows.itertuples())
    assert total==Decimal(rows.separate_total_usd.iloc[0])
    bundle=Decimal(rows.bundle_price_usd.iloc[0])
    return rows, total, bundle, total-bundle
