"""Synthetic retailer snapshot; independent of the shipment allocation model."""
import csv, math
from pathlib import Path
ROOT=Path(__file__).parent

def evaluate(row):
    x={**row}
    for k in ('stock','received_28d','sold_28d','oos_days','target_weeks','opening_stock','adjustment_28d'):
        x[k]=int(x[k])
    for k in ('remaining_shelf_days','min_receipt_shelf_days'):
        x[k]=int(x[k]) if x[k] else None
    x['unit_cost_usd']=float(x['unit_cost_usd'])
    stock,sold=x['stock'],x['sold_28d']
    available=x['opening_stock']+x['received_28d']+x['adjustment_28d']
    x['book_stock']=available-sold
    x['stock_variance']=stock-x['book_stock']
    x['reconciled']=x['stock_variance']==0
    x['doi_days']=round(stock/(sold/28),1) if sold else None
    x['demand_censored']=x['oos_days']>0
    weekly=sold/4
    x['sell_through_pct']=round(100*sold/available,1) if available>0 and x['reconciled'] else None
    x['weeks_cover']=round(stock/weekly,1) if weekly else None
    x['excess_units']=max(0,stock-math.ceil(weekly*x['target_weeks']))
    x['excess_value_usd']=round(x['excess_units']*x['unit_cost_usd'],2)
    x['days_to_sell']=math.ceil(stock/(sold/28)) if sold else None
    expiry=x['remaining_shelf_days']
    x['shelf_risk']=bool(expiry is not None and stock>0 and (not sold or x['days_to_sell']>=expiry))
    x['receipt_shelf_risk']=bool(expiry is not None and x['min_receipt_shelf_days'] is not None and expiry<x['min_receipt_shelf_days'])
    risk=[]
    if x['oos_days']>=5: risk.append('반복 품절')
    if stock and not sold: risk.append('무판매')
    if x['excess_units']>0: risk.append('과잉재고')
    if x['shelf_risk'] or x['receipt_shelf_risk']: risk.append('잔여 유통기한')
    x['risk']=' · '.join(risk) or '정상 검토'
    if not x['reconciled']:
        x['risk']='재고 대사 불일치 · '+x['risk']
        x['action']='ERP/POS 재고·반품·조정 대사 후 재판정'
        x['excess_units']=None
        x['excess_value_usd']=None
        x['weeks_cover']=None
        x['doi_days']=None
        return x
    if x['demand_censored']:
        # Sales while out of stock cannot establish a reliable excess policy.
        x['excess_units']=None
        x['excess_value_usd']=None
    if not sold:
        # Launch status and data completeness need confirmation before excess valuation.
        x['excess_units']=None
        x['excess_value_usd']=None
    if x['shelf_risk'] or x['receipt_shelf_risk']:
        x['action']='배치·기한 확인, 적격 채널 및 판매 가능 여부 검토'
    elif not sold and stock:
        x['action']='판매 개시·진열·데이터 확인 후 추가 발주 보류 검토'
    elif x['oos_days']>=5:
        x['action']='품절 손실 확인, 동일 SKU 거점 이동 또는 재주문 검토'
    elif (x['excess_units'] or 0)>0:
        x['action']='추가 발주 조정, 진열·프로모션 또는 이동 검토'
    else:
        x['action']='정상 재주문 모니터링'
    return x

def build():
    with (ROOT/'data/retail_inventory.csv').open() as f: rows=[evaluate(r) for r in csv.DictReader(f)]
    with (ROOT/'output/retail_inventory_risk.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    return rows

if __name__=='__main__':
    for r in build(): print(r['channel'],r['sku'],r['risk'],r['excess_units'],r['weeks_cover'])
