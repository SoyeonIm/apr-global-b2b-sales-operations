"""Normalize listed NZ retail prices and multi-buy offers."""
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
import csv
ROOT=Path(__file__).parent

def market_rows():
    with (ROOT/'data/nz_retail_snapshot.csv').open() as f:
        rows=list(csv.DictReader(f))
    def money(x): return str(x.quantize(Decimal('0.01'),rounding=ROUND_HALF_UP))
    for r in rows:
        cw,far=Decimal(r['chemist_nzd']),Decimal(r['farmers_nzd'])
        assert r['farmers_promo']=='Buy 1 Get 1 Half Price'
        eff=far*Decimal('0.75')
        r['farmers_two_unit_avg_nzd']=money(eff)
        r['single_gap_nzd']=money(far-cw)
        r['two_unit_avg_gap_nzd']=money(eff-cw)
    with (ROOT/'output/nz_retail_price_comparison.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    return rows
if __name__=='__main__':market_rows()
