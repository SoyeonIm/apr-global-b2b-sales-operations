"""Normalize and reconcile publicly observed retailer product identifiers."""
from pathlib import Path
import sqlite3
import re
from decimal import Decimal
import pandas as pd

ROOT=Path(__file__).parent
def gtin_valid(code):
    return len(code)==13 and code.isdigit() and (10-sum(int(c)*(3 if i%2 else 1) for i,c in enumerate(code[:-1]))%10)%10==int(code[-1])
def normalize_pack(value):
    """Canonical quantity/unit for stated retail pack sizes; never infer a missing size."""
    m=re.fullmatch(r'\s*(\d+(?:\.\d+)?)\s*(ml|g|ct|sheets|pads)\s*',value.lower())
    if not m:
        return ''
    amount,unit=m.groups()
    return f"{Decimal(amount).normalize():f} {'ct' if unit in ('sheets','pads') else unit}"

def reconcile():
    master=pd.read_csv(ROOT/'data/retailer_product_master.csv',dtype=str,keep_default_na=False)
    required=['product','market','retailer','identifier','identifier_type','source']
    assert not master[required].eq('').any().any()
    assert not master.duplicated(['market','retailer','identifier']).any()
    master['normalized_pack']=master['pack'].map(normalize_pack)
    master['valid_gtin']=master['identifier'].map(gtin_valid)
    assert master.valid_gtin.all()
    with sqlite3.connect(':memory:') as db:
        master.to_sql('retailer_master',db,index=False)
        pairs=pd.read_sql_query((ROOT/'reconcile.sql').read_text(),db)
    assert len(pairs)==3
    assert (pairs.pack_match=='규격 일치').sum()==2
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

def bundle_demand(bundle_units, standalone=None):
    """Expand bundle orders to their component units and add standalone units once."""
    rows, *_=bundle_review()
    standalone=standalone or {}
    if not isinstance(bundle_units,int) or bundle_units<0:
        raise ValueError('bundle_units must be a nonnegative integer')
    if any(not isinstance(v,int) or v<0 for v in standalone.values()):
        raise ValueError('standalone quantities must be nonnegative integers')
    return {r.component_tcin:bundle_units*int(r.qty)+standalone.get(r.component_tcin,0) for r in rows.itertuples()}


def complete_bundle_capacity(available):
    """Capacity for complete bundles, before any allocation or fulfillment policy."""
    rows,*_=bundle_review()
    if any(not isinstance(v,int) or v<0 for v in available.values()):
        raise ValueError('available quantities must be nonnegative integers')
    if any(r.component_tcin not in available for r in rows.itertuples()):
        raise ValueError('all component quantities required')
    return min(available[r.component_tcin]//int(r.qty) for r in rows.itertuples())


def money_round(value):
    """Round a monetary result to the currency's two decimal places."""
    from decimal import ROUND_HALF_UP
    return Decimal(value).quantize(Decimal('.01'), rounding=ROUND_HALF_UP)


def price_promo(regular, comparator):
    """Model second item 50% off, using the rounded order total for the unit average."""
    total = money_round(Decimal(regular)*Decimal('1.5'))
    avg = money_round(total/2)
    return total, avg, avg-Decimal(comparator), total-Decimal(comparator)


def cross_channel_audit():
    """Left-join all ten Target identifiers against the three collected NZ identifiers."""
    items = target_item_master()
    master, _ = reconcile()
    nz = master[master.market.eq('New Zealand')].copy()
    items['normalized_pack'] = items.pack.map(normalize_pack)
    with sqlite3.connect(':memory:') as db:
        items.to_sql('target_items',db,index=False)
        nz.to_sql('nz_items',db,index=False)
        audit=pd.read_sql_query((ROOT/'audit.sql').read_text(),db).fillna('')
    assert len(audit)==len(items)
    assert audit.upc.is_unique
    return audit
