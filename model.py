"""Time-phased shipment allocation. No external dependencies."""
import json, math, csv
from pathlib import Path
from collections import defaultdict
from datetime import date,timedelta
ROOT=Path(__file__).parent

def simulate(data, scenario):
    products={p['sku']:p for p in data['products']}
    lots=defaultdict(list)
    for sku,p in products.items():
        lots[sku].append({'day':0,'remaining':p['opening']-p['reserve'],'source':'Opening ATP'})
    extra_cost=0
    for s in data['supply']:
        if s['optional'] and not scenario['extra']: continue
        day=s['day']+(0 if s['optional'] else scenario['regular_delay'])
        lots[s['sku']].append({'day':day,'remaining':s['qty'],'source':s['source']})
        if s['optional']: extra_cost+=s['cost']
    for v in lots.values(): v.sort(key=lambda x:x['day'])
    rows=[]
    for order in sorted(data['orders'],key=lambda o:(o['due'],o['priority'],o['id'])):
        qty=math.ceil(order['qty']*scenario['demand_factor'])
        doc_ok=order['docs'] or (scenario['docs_release_day'] is not None and scenario['docs_release_day']<=order['due'])
        remaining=qty
        sources=[]
        if doc_ok:
            for lot in lots[order['sku']]:
                if lot['day']>order['due'] or not remaining: break
                taken=min(remaining,lot['remaining'])
                if taken:
                    lot['remaining']-=taken; remaining-=taken; sources.append(f"{lot['source']}: {taken}")
        state='Ready' if not remaining else ('Docs hold' if not doc_ok else ('Partial' if remaining<qty else 'Shortage'))
        action={'Ready':'Confirm dispatch slot','Docs hold':'Request document owner; do not release','Partial':'Confirm split shipment / revised ETA with buyer','Shortage':'Check factory ETA and eligible regional stock'}[state]
        rows.append({**order,'qty':qty,'allocated':qty-remaining,'unfilled':remaining,'status':state,'sources':'; '.join(sources),'action':action})
    inventory=[]
    for sku,p in products.items():
        alloc=sum(r['allocated'] for r in rows if r['sku']==sku)
        total_supply=p['reserve']+alloc+sum(l['remaining'] for l in lots[sku])
        remaining_12=sum(l['remaining'] for l in lots[sku] if l['day']<=12)
        future=sum(l['remaining'] for l in lots[sku] if l['day']>12)
        unfilled=sum(r['unfilled'] for r in rows if r['sku']==sku)
        horizon_demand=math.ceil(p['weekly_demand']*scenario['demand_factor']*p['lead_days']/7)
        # Remaining on-hand excludes protected reserve, plus late supply within model horizon beyond day 12.
        inbound_within_lead=sum(l['remaining'] for l in lots[sku] if 12<l['day']<=12+p['lead_days'])
        recommendation=max(0,horizon_demand+unfilled-remaining_12-inbound_within_lead)
        inventory.append({'sku':sku,'name':p['name'],'pack':p['pack'],'opening':p['opening'],'reserve':p['reserve'],'supply':total_supply,'allocated':alloc,'end_available':remaining_12,'future_supply':future,'unfilled':unfilled,'coverage_weeks':round(remaining_12/(p['weekly_demand']*scenario['demand_factor']),2),'replenish':recommendation})
    total=sum(r['qty'] for r in rows); allocated=sum(r['allocated'] for r in rows)
    metrics={'requested':total,'allocated':allocated,'unfilled':total-allocated,'fill_rate':allocated/total,'full_lines':sum(r['status']=='Ready' for r in rows),'total_lines':len(rows),'doc_holds':sum(r['status']=='Docs hold' for r in rows),'incremental_cost_usd':extra_cost}
    return {'key':scenario['key'],'label':scenario['label'],'metrics':metrics,'orders':rows,'inventory':inventory}

def build():
    data=json.loads((ROOT/'data/scenario.json').read_text())
    results=[simulate(data,s) for s in data['scenarios']]
    out=ROOT/'output';out.mkdir(exist_ok=True)
    (out/'results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2))
    for r in results:
        for section in ('orders','inventory'):
            with (out/f"{r['key']}_{section}.csv").open('w',newline='',encoding='utf-8-sig') as f:
                writer=csv.DictWriter(f,fieldnames=r[section][0].keys());writer.writeheader();writer.writerows(r[section])
    return results

if __name__=='__main__':
    for r in build():print(r['key'],r['metrics'])
