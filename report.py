"""Build a single-page readable portfolio from independent synthetic scenarios."""
from pathlib import Path
import json
from html import escape as e
from ops_control import build
from retail_market import market_rows
ROOT=Path(__file__).parent
d=build();rec=d['recommended'];opts={x['option_id']:x for x in d['options']};base=opts['000'];full=opts['111'];club=opts['010']
risk=[x for x in d['orders'] if x['gap']]
market=market_rows()
def n(x): return '—' if x is None else f'{x:,.0f}'
def p(x): return '—' if x is None else f'{100*x:.1f}%'
def table(headers,rows,cls=''):
    return '<div class="table-wrap"><table class="'+cls+'"><thead><tr>'+''.join('<th scope="col">'+e(h)+'</th>' for h in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(v)+'</td>' for v in row)+'</tr>' for row in rows)+'</tbody></table></div>'
def chartrow(label,value,max_value,display,highlight=False):
    return f'<div class="chartrow"><span>{label}</span><div class="track"><div class="{"selected" if highlight else "fill"}" style="width:{value/max_value*100:.2f}%"></div></div><b>{display}</b></div>'
def metric(value,label,detail):return f'<div class="metric"><span>{label}</span><strong>{value}</strong><small>{detail}</small></div>'
def section(id,title,body):return f'<section id="{id}" aria-labelledby="{id}-title"><h2 id="{id}-title">{title}</h2>{body}</section>'
# Market research: retail listings and public company filings.
business=f'''
<div class="split charts">
<figure><h3>연결 재고자산 변화</h3><figcaption>단위: 억 원 · 기말 잔액</figcaption>
{chartrow('2024년 말',1097,4980,'1,097')}{chartrow('2025년 말',1655,4980,'1,655')}{chartrow('2026년 9월',4980,4980,'4,980',True)}
</figure>
<figure><h3>미국 주요 리테일 입점 규모</h3><figcaption>입점 발표 당시 매장 수</figcaption>
{chartrow('Ulta · 25.08',1400,3000,'1,400')}{chartrow('Target · 26.04',1500,3000,'1,500+')}{chartrow('Walmart · 26.06',3000,3000,'3,000')}{chartrow('Costco · 26.10',400,3000,'400+',True)}
</figure>
</div>
<p>2026년 3분기 해외 매출 비중은 <b>94%</b>, 9월 말 연결 재고자산은 전년 말 대비 약 <b>201% 증가</b>했습니다. 코스트코 전용 기획 상품 출시 사례는 동일 브랜드에서도 유통채널별 상품 구성이 달라질 수 있음을 보여줍니다.</p>
<h3>뉴질랜드 리테일 가격 비교</h3>
<p class="submeta">2026.12.22 검색 수집본 · NZD</p>
{table(['상품 / 용량','Chemist Warehouse','Farmers','Farmers 2개 구매 평균'],[[e(x['product'])+'<small>'+e(x['size'])+'</small>','$'+x['chemist_nzd'],'$'+x['farmers_nzd'],'약 $'+x['farmers_two_unit_avg_nzd']] for x in market],'numeric')}
<p class="observation"><b>관찰</b> 겔 마스크는 단품 가격만 보면 Chemist Warehouse가 저렴하지만, Farmers의 두 번째 상품 50% 할인 조건을 적용하면 개당 가격이 약 NZ$29.99로 역전됩니다. 거래처별 판매 행사와 판매 단위는 재고 데이터를 해석할 때 함께 고려할 정보입니다.</p>
<p class="source">자료: <a href="https://apr.teamblog.io/3q26-earnings">APR 실적 발표</a> · <a href="https://cdn.financialreports.eu/financialreports/media/filings/16177/2026/RNS/16177_rns_2026-11-13_40d1f9a5-bc39-4298-a260-94ab61b33fb6.html">분기보고서</a> · <a href="https://apr.teamblog.io/medicube-costco-us">입점 발표</a> · <a href="https://www.chemistwarehouse.co.nz/v1/shop-online/7633/category">Chemist Warehouse</a> · <a href="https://www.farmers.co.nz/brand/medicube?tracking=offers">Farmers</a></p>
'''
# Retail analysis: show a small, relevant slice of the computed report.
retail=[x for x in d['retail'] if (x['channel'],x['sku']) in {('NZ Pharmacy','PAD-STD'),('NZ Department','PAD-STD'),('NZ Pharmacy','PDRN-30'),('US Beauty','MASK-75'),('US Club','PAD-CLUB')}]
def retail_label(x):
    if not x['reconciled']:return '재고 대사 필요'
    if x['oos_days']>=5:return '품절 이력'
    if x['shelf_risk']:return '유통기한 위험'
    if x['excess_units']:return '과잉재고'
    return '정상 검토'
experience=f'''
<p>Chemist Warehouse 재무팀에서 매장·상품별 판매 실적과 저회전 재고를 검토한 경험을 바탕으로, 판매 속도와 보유재고를 비교했습니다.</p>
<p class="submeta">예시 데이터 · 최근 28일 판매량 · 수량: 개</p>
<div class="split charts">
<figure><h3>동일 상품의 거래처별 보유재고</h3><figcaption>PAD-STD · 수량(개)</figcaption>
{chartrow('NZ Pharmacy',80,480,'80')}{chartrow('NZ Department',480,480,'480',True)}
</figure>
<figure><h3>유통기한과 예상 소진일</h3><figcaption>MASK-75 · 일수</figcaption>
{chartrow('잔여 유통기한',95,112,'95일')}{chartrow('예상 소진일',112,112,'112일',True)}
</figure>
</div>
{table(['거래처 / 상품','보유','28일 판매','품절(일)','재고일수','분류'],[[e(x['channel'])+'<small>'+e(x['sku'])+'</small>',n(x['stock']),n(x['sold_28d']),n(x['oos_days']),n(x['doi_days']),retail_label(x)] for x in retail])}
<p class="observation"><b>관찰</b> 같은 일반 패드라도 한 거래처에는 7일 품절 이력이 있고 다른 거래처에는 168일분 재고가 있습니다. 판매가 느린 재고와 품절 상품을 함께 검토해야 하는 이유입니다.</p>
<p class="source">재고일수 = 현재고 ÷ 최근 28일 평균 일판매량. 무판매 또는 재고 차이 발생 시 산정 보류.</p>
<a class="file-link" href="output/retail_inventory_risk.csv">전체 재고 분석표 (CSV)</a>
'''
# Order analysis: compare initial allocation with a fictional regional replenishment option.
initial=json.loads((ROOT/'output/results.json').read_text())[0]
orders=[x for x in initial['orders'] if x['unfilled']]
labels={'Partial':'부분 배정','Docs hold':'서류 보류','Shortage':'재고 부족'}
order=f'''
<p>Innomotics에서 SAP를 활용한 주문 지원과 공장·대리점 납기 조율 경험을 바탕으로, 주문 수량과 출고 가능 수량을 비교해 예외 주문을 분류했습니다.</p>
<p class="submeta">예시 데이터 · 주문 16건 / 5개 SKU · 2026.12.22 기준</p>
<div class="metrics">
{metric('9,370개','요청 수량','16건 주문 합계')}
{metric(n(initial['metrics']['allocated'])+'개','기한 내 배정','요청 수량의 '+p(initial['metrics']['fill_rate']))}
{metric(n(initial['metrics']['unfilled'])+'개','미배정 수량',str(len(orders))+'건 주문')}
</div>
{table(['PO / 시장','상품','출고 마감','요청','배정','잔량','상태'],[[x['id']+'<small>'+e(x['buyer'])+'</small>',e(x['sku']),'D+'+str(x['due']),n(x['qty']),n(x['allocated']),n(x['unfilled']),labels[x['status']]] for x in orders[:4]])}
<p class="source">예외 7건 중 4건 발췌 · 서류 미확인 주문은 배정 제외.</p>
<h3>조율 전후 배정률 비교</h3>
<figure>{chartrow('기존 재고',base['fill_rate'],1,p(base['fill_rate']))}{chartrow('거점 재고 추가',rec['fill_rate'],1,p(rec['fill_rate']),True)}</figure>
<p class="observation"><b>관찰</b> 거점에서 900개를 추가 확보하는 조건을 적용하면 기한 내 배정량은 750개 증가합니다. 공급량과 실제 기한 내 배정량을 구분하면 납기 위험을 보다 정확하게 파악할 수 있습니다.</p>
<div class="links"><a href="output/baseline_orders.csv">초기 주문 관리표 (CSV)</a><a href="output/daily_order_control.csv">조율 후 주문 관리표 (CSV)</a></div>
'''
css='''
:root{--ink:#192a37;--navy:#164a70;--muted:#586a78;--line:#dce3e8;--soft:#f3f6f8}
*{box-sizing:border-box}body{margin:0;background:#f4f6f7;color:var(--ink);font:15px/1.75 "Noto Sans KR","Apple SD Gothic Neo","Malgun Gothic",Arial,sans-serif}main{max-width:1040px;background:white;margin:28px auto;padding:45px 54px 34px}
header{border-top:5px solid var(--navy);padding-top:21px;padding-bottom:23px;border-bottom:1px solid var(--line)}h1{font-size:clamp(28px,4.2vw,42px);line-height:1.22;letter-spacing:-.045em;margin:5px 0 12px}header p{color:var(--muted);font-size:14px;margin:0}.name{font-size:12px;color:var(--navy);font-weight:700;letter-spacing:.02em}
section{padding:28px 0 26px;border-bottom:1px solid var(--line)}section:last-of-type{border:0}h2{font-size:25px;line-height:1.35;letter-spacing:-.04em;margin:0 0 13px;color:var(--ink)}h3{font-size:16px;margin:15px 0 8px;line-height:1.5}p{margin:8px 0 12px}a{color:var(--navy);text-underline-offset:3px}a:focus-visible{outline:2px solid var(--navy)}.lead{font-size:16px;line-height:1.75}.metrics{border-top:1px solid var(--navy);border-bottom:1px solid var(--line);display:grid;grid-template-columns:repeat(3,1fr);margin:18px 0 23px;padding:14px 0}.metric{padding:0 16px;border-right:1px solid var(--line)}.metric:first-child{padding-left:0}.metric:last-child{border:0}.metric span,.metric small{display:block;font-size:12px;color:var(--muted);line-height:1.5}.metric strong{font-size:30px;color:var(--navy);font-variant-numeric:tabular-nums;line-height:1.35;display:block;margin:5px 0;letter-spacing:-.04em}.split,.experience{display:grid;grid-template-columns:1fr 1fr;gap:26px;align-items:start}.experience>div{border-top:2px solid var(--navy);padding-top:3px}.experience h3{margin-top:9px}.experience p{font-size:14px}.charts{gap:26px;margin:16px 0}figure{margin:0;min-width:0}figure h3{margin-top:0}figcaption{font-size:12px;color:var(--muted);margin-bottom:11px}.chartrow{display:grid;grid-template-columns:126px 1fr 61px;gap:9px;align-items:center;margin:10px 0;font-size:12px}.chartrow b{text-align:right;white-space:nowrap}.track{height:13px;background:#e7edf1}.track div{height:100%}.fill{background:#92a8b7}.selected{background:var(--navy)}.note,.submeta,.disclosure{color:var(--muted);font-size:12px;line-height:1.55}.table-wrap{overflow-x:auto;margin:9px 0 12px}table{border-collapse:collapse;width:100%;font-size:13px;line-height:1.5;font-variant-numeric:tabular-nums}th{background:var(--soft);font-size:12px;font-weight:700;text-align:left;white-space:nowrap;color:#3e5261}td,th{padding:10px 9px;border-bottom:1px solid var(--line);vertical-align:top}td:first-child{font-weight:600}td:not(:first-child){min-width:88px}.numeric td:not(:first-child),.numeric th:not(:first-child){text-align:right;white-space:nowrap;min-width:0}.flow{display:flex;align-items:center;gap:11px;border-block:1px solid var(--line);padding:13px 0;margin:17px 0;justify-content:space-between}.flow div{font-weight:700;flex:1;min-width:0}.flow small{display:block;font-size:11px;font-weight:400;color:var(--muted)}.flow>span{color:var(--muted)}.takeaway{background:var(--soft);border-left:3px solid var(--navy);padding:12px 15px;margin:17px 0}.takeaway p{margin:4px 0 0}.mail{border-left:2px solid var(--line);padding:10px 16px;font-size:13px}.mail p{margin:4px 0}.links{display:flex;gap:18px;flex-wrap:wrap;margin:18px 0;font-size:13px}.disclosure{display:block}footer{font-size:11px;color:var(--muted);margin-top:0}
@media(max-width:720px){main{margin:0;padding:22px 17px}.metrics{grid-template-columns:1fr;padding:0}.metric,.metric:first-child{padding:10px 0;border-right:none;border-bottom:1px solid var(--line)}.metric:last-child{border:0}.split,.experience{grid-template-columns:1fr;gap:14px}.chartrow{grid-template-columns:100px 1fr 55px}.flow{flex-wrap:wrap;gap:10px}.flow div{flex:1 0 40%}.flow>span{display:none}th,td{padding:8px 7px}.numeric{min-width:420px}h2{font-size:22px}section{padding:22px 0}.note{font-size:11.5px}}
@media print{@page{size:A4;margin:12mm}body{background:white;font-size:10pt}main{max-width:none;margin:0;padding:0}h1{font-size:25pt}h2{font-size:17pt}h3{font-size:12pt}.metrics,.charts,.experience,tr,.takeaway{break-inside:avoid}.metric strong{font-size:20pt}.table-wrap{overflow:visible}.links{display:none}section{padding:14px 0}table{font-size:8.5pt}th{font-size:8pt}.note,.submeta,.disclosure{font-size:8pt}}
'''
css+=''' 
.source{font-size:12px;color:#63717a;line-height:1.55}.observation{margin:13px 0 10px;padding:10px 0 10px 13px;border-left:2px solid #164a70;font-size:14px}.file-link{font-size:12px}.profile{font-size:14px;color:var(--muted);margin-top:10px}section{padding:25px 0}table{font-size:13px}td,th{padding:9px 8px}td small{display:block;color:#657784;font-size:11px}.footlinks{display:flex;flex-wrap:wrap;gap:16px;font-size:12px;border-top:1px solid var(--line);padding:20px 0 0;color:var(--muted)}.numeric td:first-child{min-width:168px}
@media(max-width:720px){.numeric{min-width:540px}.chartrow{grid-template-columns:114px 1fr 53px}table:not(.numeric){min-width:510px}.metrics{grid-template-columns:1fr 1fr 1fr;gap:8px;padding:10px 0}.metric,.metric:first-child{padding:0 5px;border-bottom:0}.metric strong{font-size:21px}.metric span,.metric small{font-size:10px}.metric:first-child{padding-left:0}}
'''
body=section('market','해외 유통 및 리테일 조사',business)+section('inventory','판매·재고 데이터 분석',experience)+section('orders','주문 및 납기 데이터 관리',order)
html='<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>APR 해외 B2B 운영 분석 | 임소연</title><style>'+css+'</style></head><body><main><header><div class="name">임소연 · Soyeon Joy Im</div><h1>APR 해외 B2B 유통·재고 분석</h1><p>해외 리테일 조사 · 재고 분석 · 주문 데이터 관리</p><p class="profile">뉴질랜드 리테일 재무 및 B2B 영업지원 경험을 바탕으로 구성한 프로젝트</p></header>'+body+'<div class="footlinks"><a href="output/nz_retail_price_comparison.csv">리테일 조사 데이터</a><a href="https://github.com/SoyeonIm/apr-global-b2b-sales-operations">GitHub 프로젝트</a></div></main></body></html>'
(ROOT/'index.html').write_text(html)
print('Generated',len(html),'characters')
