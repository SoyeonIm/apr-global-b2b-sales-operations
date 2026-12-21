"""Reproducible operational controls. All transactional observations are fictitious."""
from pathlib import Path
import csv,json
from datetime import date,timedelta
from model import build as build_allocation,simulate
from retail_inventory import build as build_retail
ROOT=Path(__file__).parent

def load():
    return json.loads((ROOT/'data/control_config.json').read_text())

def write_csv(name,rows):
    with (ROOT/'output'/name).open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def analyze_delivery(rows,as_of):
    result=[]
    for x in rows:
        x=dict(x)
        for key in ('ordered','erp_shipped','asn_qty','receipt_closed','docs_ok'): x[key]=int(x[key])
        x['received']=int(x['received']) if x['received'] else None
        due=date.fromisoformat(x['promised_receipt']); actual=date.fromisoformat(x['actual_receipt']) if x['actual_receipt'] else None
        assert not actual or actual<=as_of
        x['due_in_period']=due<=as_of
        x['receipt_proven']=bool(x['receipt_closed'] and actual and x['received'] is not None)
        x['asn_variance']=x['erp_shipped']-x['asn_qty']
        x['receipt_variance']=x['asn_qty']-x['received'] if x['receipt_proven'] else None
        x['otif']= (bool(actual<=due and x['received']>=x['ordered']) if x['receipt_proven'] else None) if x['due_in_period'] else None
        x['issue']='; '.join(v for v in ['ERP/ASN 차이' if x['asn_variance'] else '', 'ASN/수령 차이' if x['receipt_variance'] else '', '수령확인 미결' if x['due_in_period'] and not x['receipt_proven'] else '', '서류 오류' if not x['docs_ok'] else '', '납기 지연' if x['receipt_proven'] and actual>due else ''] if v) or '정상'
        result.append(x)
    due=[x for x in result if x['due_in_period']]
    known=[x for x in due if x['receipt_proven']]
    return result, {'due_lines':len(due),'verified_lines':len(known),'otif_pass':sum(x['otif'] is True for x in due),'otif_conservative':sum(x['otif'] is True for x in due)/len(due), 'pending_receipt':len(due)-len(known),'reconciliation_exceptions':sum(bool(x['asn_variance'] or x['receipt_variance']) for x in due),'document_errors':sum(not x['docs_ok'] for x in due)}

def decision_options(d,config):
    """Enumerate eligible incremental supply plans; not a claim of real freight rates."""
    import itertools,copy
    baseline=simulate(d,d['scenarios'][0])
    options=[s for s in d['supply'] if s['optional']]
    base=baseline['metrics']['allocated']; base_by={o['id']:o['allocated'] for o in baseline['orders']}
    out=[]
    for mask in itertools.product((False,True),repeat=len(options)):
        work=copy.deepcopy(d)
        selected=[x for x,on in zip(options,mask) if on]
        work['supply']=[s for s in d['supply'] if not s['optional']]+selected
        res=simulate(work,d['scenarios'][1])
        delta=res['metrics']['allocated']-base
        incremental_sales=sum((o['allocated']-base_by[o['id']])*config['products'][o['sku']]['net_price'] for o in res['orders'])
        contribution_before=sum((o['allocated']-base_by[o['id']])*(config['products'][o['sku']]['net_price']-config['products'][o['sku']]['normal_variable_cost']) for o in res['orders'])
        cost=res['metrics']['incremental_cost_usd'];contrib=contribution_before-cost
        out.append({'option_id':''.join('1' if x else '0' for x in mask),'actions':' + '.join(f"{s['sku']} {s['qty']} ({s['source']})" for s in selected) or '기준 운영','allocated':res['metrics']['allocated'],'fill_rate':res['metrics']['fill_rate'],'full_lines':res['metrics']['full_lines'],'unfilled':res['metrics']['unfilled'],'delta_units':delta,'selected_supply_units':sum(x['qty'] for x in selected),'incremental_remaining_units':sum(x['qty'] for x in selected)-delta,'conditional_sales_usd':round(incremental_sales,2),'extra_cost_usd':cost,'cost_per_incremental_unit_usd':round(cost/delta,2) if delta else None,'conditional_contribution_usd':round(contrib,2),'contribution_pct':round(contrib/incremental_sales,4) if incremental_sales else None,'break_even_loss_fraction':round(cost/contribution_before,4) if contribution_before>0 else None,'guardrail_pass':bool(incremental_sales and contrib/incremental_sales>=config['control']['minimum_contribution_pct'])})
    return sorted(out,key=lambda r:(not r['guardrail_pass'],-r['allocated'],r['extra_cost_usd']))

def build():
    cfg=load(); as_of=date.fromisoformat(cfg['as_of'])
    scenarios=build_allocation(); retail=build_retail()
    with (ROOT/'data/delivery_history.csv').open() as f: delivery,delivery_kpi=analyze_delivery(list(csv.DictReader(f)),as_of)
    data=json.loads((ROOT/'data/scenario.json').read_text())
    opts=decision_options(data,cfg)
    chosen=next(r for r in opts if r['guardrail_pass'])
    selections=[s for s,on in zip([s for s in data['supply'] if s['optional']],chosen['option_id']) if on=='1']
    ready_data={**data,'supply':[s for s in data['supply'] if not s['optional']]+selections}
    recommended=simulate(ready_data,data['scenarios'][1])
    order_control=[]
    for x in recommended['orders']:
        deadline=as_of+timedelta(days=x['due']);route=cfg['route_days'][x['market']]
        delivery_commit=deadline+timedelta(days=sum(route.values()))
        owner='인허가 담당' if x['status']=='Docs hold' else 'SCM / 영업지원' if x['unfilled'] else '물류 / 영업지원'
        action='12.22 미회신 시 출고 홀드 유지, 물류와 차기 선적 슬롯 협의 후 바이어 일정 재안내' if x['status']=='Docs hold' else '공장 ETA·적격 거점 재확인, 분할 출고 동의 요청' if x['unfilled'] else '서류·출고 슬롯 최종 확인 후 바이어 안내'
        order_control.append({'po':x['id'],'market':x['market'],'buyer':x['buyer'],'sku':x['sku'],'requested':x['qty'],'allocated':x['allocated'],'gap':x['unfilled'],'status':x['status'],'dispatch_deadline':deadline.isoformat(),'assumed_transit_days':sum(route.values()),'illustrative_receipt_commitment':delivery_commit.isoformat(),'root_cause_hypothesis': '필수 문서 미확인' if x['status']=='Docs hold' else '가용재고/입고일 불일치 — 공급처 확인 필요' if x['unfilled'] else '없음','owner':owner,'action_due':(as_of+timedelta(days=0 if x['status']=='Docs hold' else min(1,x['due']))).isoformat(),'action':action,'approval_review':'인허가 담당 확인 후 물류 출고 해제' if x['status']=='Docs hold' else 'SCM·물류 적격성 확인, 영업팀장 비용 승인 검토' if x['unfilled'] else '물류 출고 조건 확인','unfilled_order_value_usd':round(x['unfilled']*cfg['products'][x['sku']]['net_price'],2)})
    sensitivity=[{'loss_fraction':f,'conditional_net_contribution_usd':round(f*(chosen['conditional_contribution_usd']+chosen['extra_cost_usd'])-chosen['extra_cost_usd'],2)} for f in (0.25,0.5,0.75,1.0)]
    output={'sensitivity':sensitivity,'as_of':cfg['as_of'],'config':cfg,'scenarios':[{k:v for k,v in s.items() if k!='orders' and k!='inventory'} for s in scenarios],'options':opts,'recommended':chosen,'orders':order_control,'delivery':delivery,'delivery_kpi':delivery_kpi,'retail':retail}
    for n,r in [('decision_options.csv',opts),('daily_order_control.csv',order_control),('delivery_reconciliation.csv',delivery)]:write_csv(n,r)
    (ROOT/'output/operations_review.json').write_text(json.dumps(output,ensure_ascii=False,indent=2))
    return output

if __name__=='__main__':
    r=build()
    print(r['recommended']);print(r['delivery_kpi'])
