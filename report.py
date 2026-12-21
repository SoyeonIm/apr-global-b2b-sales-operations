"""Build a single-page readable portfolio from independent synthetic scenarios."""
from pathlib import Path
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
rows=[]
for name,x in [('기준 운영',base),('거점 조율 2건',rec),('전량 조율 3건',full)]:
    rows.append([('<b>'+name+'</b>') if x==rec else name,n(x['allocated']),n(x['extra_cost_usd']),n(x['conditional_sales_usd']),n(x['conditional_contribution_usd']),p(x['contribution_pct'])])
flow_rows=[]
for key,name in [('100','일반 패드'),('001','PDRN 세럼'),('010','전용 패드')]:
    x=opts[key];flow_rows.append([name,n(x['selected_supply_units']),n(x['delta_units']),n(x['incremental_remaining_units'])])
business=f'''
<p class="lead">재고가 늘어도 필요한 상품이 필요한 시점에 공급된다는 보장은 없습니다. 해외 유통망 확대 이후에는 주문 수량만이 아니라 <b>상품별 적격 재고, 납기, 현지 판매 속도</b>를 함께 관리할 필요가 있습니다.</p>
<div class="metrics">{metric('94%','해외 매출 비중','2026년 3분기 연결 기준')}{metric('4,980억 원','재고자산','2026년 9월 말 연결 기준')}{metric('+201%','재고자산 증가','2025년 12월 말 대비')}</div>
<div class="split charts">
<figure><h3>연결 재고자산 추이</h3><figcaption>단위: 억 원 · 기말 잔액</figcaption>
{chartrow('2024년 말',1097,4980,'1,097')}{chartrow('2025년 말',1655,4980,'1,655')}{chartrow('2026년 9월',4980,4980,'4,980',True)}
</figure>
<figure><h3>미국 오프라인 유통 확대</h3><figcaption>입점 발표 기준 매장 수 · 약 / 이상</figcaption>
{chartrow('Ulta · 25.08',1400,3000,'1,400')}{chartrow('Target · 26.04',1500,3000,'1,500+')}{chartrow('Walmart · 26.06',3000,3000,'3,000')}{chartrow('Costco · 26.10',400,3000,'400+',True)}
</figure></div>
<p class="note">자료: <a href="https://apr.teamblog.io/3q26-earnings">APR 2026년 3분기 실적 발표</a> · <a href="https://cdn.financialreports.eu/financialreports/media/filings/16177/2026/RNS/16177_rns_2026-11-13_40d1f9a5-bc39-4298-a260-94ab61b33fb6.html">연결 분기보고서</a> · <a href="https://apr.teamblog.io/medicube-costco-us">미국 코스트코 입점 발표</a></p>
<p>코스트코는 전용 제로모공패드를 출시했습니다. 일반 제품과 전용 상품은 같은 브랜드라도 포장·바코드·납품 조건이 다를 수 있어 단순히 재고 총량만 보고 출고를 약속하기 어렵습니다. 재고자산 증가는 사업 확대와 함께 나타난 공개 수치이며, APR에 실제 과잉재고나 품절이 발생했다는 의미는 아닙니다.</p>
'''
market_focus=f''' 
<p>뉴질랜드의 두 리테일 채널에서 메디큐브의 동일 상품·용량을 조사하고, 표시가격과 다수 구매 프로모션을 구분해 비교했습니다.</p>
<p class="submeta">NZD · 상품 3종 · 2026.12.22 검색 수집본 기준</p>
{table(['상품 / 용량','Chemist Warehouse 표시가','Farmers 표시가','Farmers 2개 구매 평균'],[[e(x['product'])+'<small> '+e(x['size'])+'</small>','$'+x['chemist_nzd'],'$'+x['farmers_nzd'],'약 $'+x['farmers_two_unit_avg_nzd']] for x in market],'numeric')}
<p class="note">Farmers의 1개 구매 시 두 번째 상품 50% 할인 조건을 동일 상품 2개에 적용한 단순 계산(표시가 × 0.75)입니다. 실제 결제 반올림·적용조건 및 수집 시점별 가격은 달라질 수 있습니다. <a href="https://www.chemistwarehouse.co.nz/v1/shop-online/7633/category">Chemist Warehouse 상품 목록</a> · <a href="https://www.farmers.co.nz/brand/medicube?tracking=offers">Farmers 상품 목록</a></p>
<div class="split charts"><figure><h3>PDRN 세럼 30ml</h3><figcaption>NZD / 1개당</figcaption>{chartrow('CWH 표시가',36.99,60,'$36.99',True)}{chartrow('Farmers 표시가',55.99,60,'$55.99')}{chartrow('Farmers 2개 평균',41.99,60,'$41.99')}</figure><figure><h3>PDRN 겔 마스크 4매</h3><figcaption>NZD / 1팩당</figcaption>{chartrow('CWH 표시가',34.99,60,'$34.99')}{chartrow('Farmers 표시가',39.99,60,'$39.99')}{chartrow('Farmers 2개 평균',29.99,60,'$29.99',True)}</figure></div>
<p class="takeaway"><b>관찰:</b> CWH의 표시가격이 두 상품 모두 낮지만, Farmers의 2개 프로모션을 적용하면 겔 마스크의 단위가격은 오히려 낮아집니다. 채널별 판매 행사와 판매 단위를 함께 기록해야 발주량 변동을 해석하기 좋습니다. 가격만으로 실제 판매량이나 수익성을 판단하지 않았습니다.</p>
<div class="links"><a href="output/nz_retail_price_comparison.csv">리테일 가격 비교 데이터</a></div>
'''
experience=f''' 
<div class="experience"><div><h3>Chemist Warehouse · 리테일 재고 관점</h3><p>재무팀에서 매장·상품별 실적을 검토하고, 판매가 저조한 재고를 매니저 회의에서 확인하는 업무를 경험했습니다. 과잉재고와 품절은 전체 재고 수준과 별개로 관리해야 하는 문제였습니다.</p></div><div><h3>Innomotics · 공급 및 납기 관점</h3><p>B2B 주문 지원 중 재고 부족과 납기 지연이 발생하면 공장에 진행 일정을 확인하고, 주변 대리점의 가용 물량을 조율했습니다. 재고 수량만 확인하지 않고 공급 가능한 날짜까지 함께 검토했습니다.</p></div></div>
<p class="lead">두 경험을 바탕으로 매니저 회의에서 중요했던 판매 속도·과잉재고·품절을 비교할 수 있는 월간 분석표를 구성했습니다.</p>
<div class="flow"><div>거래처 주문<small>발주량·납기</small></div><span>→</span><div>가용재고 확인<small>SKU·입고일·기한</small></div><span>→</span><div>출고 조율<small>예외·서류·일정</small></div><span>→</span><div>현지 판매 확인<small>재고·판매·품절</small></div><span>→</span><div>다음 주문<small>보충·프로모션 검토</small></div></div>
<h3>매장 운영 회의 관점을 적용한 월간 재고 리뷰</h3>
<p class="submeta">가상 거래처 사례 · 최근 28일 판매량 및 기준일 보유재고</p>
<div class="split charts"><figure><h3>동일 SKU, 다른 재고 수준</h3><figcaption>PAD-STD · 가상 NZ 거래처</figcaption>{chartrow('Pharmacy',80,480,'80개')}{chartrow('Department',480,480,'480개',True)}<p class="note">Pharmacy는 7일 품절 이력이 있고 Department는 24주분 재고를 보유합니다. 계약·소유권이 허용되는 경우에만 재고 이동을 검토합니다.</p></figure>
<figure><h3>유통기한과 판매 속도</h3><figcaption>MASK-75 · 가상 거래처</figcaption>{chartrow('잔여 유통기한',95,112,'95일')}{chartrow('예상 소진일',112,112,'112일',True)}<p class="note">320개 보유, 28일 판매 80개로 현재 판매 속도가 유지될 경우 소진까지 112일이 필요합니다.</p></figure></div>
{table(['가상 거래처 / SKU','현재고','28일 판매','품절일','재고일수','과잉수량','분류'],[[e(x['channel'])+'<small> '+e(x['sku'])+'</small>',n(x['stock']),n(x['sold_28d']),n(x['oos_days']),n(x['doi_days']),n(x['excess_units']),e(x['risk'])] for x in d['retail']])}
<p class="note">수량: 개 · 재고일수 = 현재고 ÷ 최근 28일 일평균 판매. 과잉수량은 가상 목표 커버 8주 기준, —는 산정 보류입니다. PAD-CLUB은 장부와 실재고 차이 15개가 있어 재고 대사를 먼저 검토합니다.</p>
<p class="note">품절 기간의 판매량은 실제 수요를 충분히 나타내지 못할 수 있습니다. 무판매·장부 차이가 있는 경우 과잉재고 금액을 단정하지 않고 데이터를 확인합니다.</p>
'''
simulation=f'''
<p>공장과 거점에 무조건 추가 물량을 요청하는 대신, 주문 마감일 전에 실제로 배정할 수 있는 수량과 추가 비용을 비교했습니다.</p>
<p class="submeta">가상 시뮬레이션 · 16개 주문 라인 / 5개 SKU / 요청 9,370개 · 2026.12.22 기준</p>
<div class="metrics">{metric(p(rec['fill_rate']),'기한 내 수량 배정률',f'8,540 / 9,370개 · 기준 {p(base["fill_rate"])}')}{metric('+750개','기한 내 추가 배정','거점 재고 900개 조율')}{metric('USD '+n(rec['extra_cost_usd']),'추가 조달비','거점 조율 2건 가정')}</div>
<div class="split charts"><figure><h3>출고 마감일 내 배정률</h3><figcaption>요청 수량 대비 기한 내 확보 가능 수량</figcaption>{chartrow('기준 운영',base['fill_rate'],1,p(base['fill_rate']))}{chartrow('거점 2건',rec['fill_rate'],1,p(rec['fill_rate']),True)}{chartrow('전량 조율',full['fill_rate'],1,p(full['fill_rate']))}</figure><figure><h3>조율 물량과 추가 배정 효과</h3>{table(['상품','조율','증가','순잔량 증가'],flow_rows,'numeric')}<p class="note">단위: 개. PDRN 400개를 조율해도 기존 공급과 해당 마감일의 부족분을 고려하면 추가 배정은 250개이며, 나머지 150개는 기말 가용재고 증가분입니다. 전용 패드도 350개 중 증분 250개, 순잔량 100개입니다.</p></figure></div>
<h3>비용까지 고려한 대안 비교</h3>
{table(['대안','기한 내 배정(개)','추가비 USD','증분 매출 USD','증분 공헌 USD','공헌이익률'],rows,'numeric')}
<p class="note">가상 단가·변동비·추가 조달비 기준. 증분 매출 및 공헌은 추가 배정이 모두 판매 손실을 방지한다고 가정한 경우의 효과입니다.</p>
<p class="takeaway"><b>제안: 일반 패드와 PDRN 거점 재고 조율 우선.</b> 전용 패드 긴급 조달은 추가 배정 250개에 USD 1,200, 즉 개당 USD 4.80의 추가 비용이 발생합니다. 조건부 공헌은 USD 550(11.0%)으로, 예시 기준 20%를 밑돌아 분할 출고를 우선 협의합니다.</p>
<p class="note">추가 배정 중 실제 판매 손실을 방지하는 비율을 50%로 낮추면 제안안의 순공헌은 USD 250, 25%로 낮추면 USD -750입니다.</p>
'''
execution=f'''
<p>출고 예정일과 가용재고를 대조해 부족 수량을 계산하고, 서류 미확인이나 납기 위험 주문만 별도로 추출했습니다.</p>
<div class="metrics">{metric('5건','예외 주문 라인','16개 가상 주문 중')}{metric('830개','미배정 수량','부분 및 서류 보류 포함')}{metric('160개','서류 보류 수량','PO-007 / EU 디바이스')}</div>
{table(['주문 / 시장','SKU','출고마감','요청','배정','잔량','상태'],[[x['po']+' / '+x['market'],e(x['sku']),x['dispatch_deadline'][5:],n(x['requested']),n(x['allocated']),n(x['gap']),{'Partial':'부분 배정','Docs hold':'서류 보류','Shortage':'재고 부족'}[x['status']]] for x in risk])}
<p class="note">별도 가상 납품 이력의 ERP 출고량·ASN·수령량도 대조했습니다. 기한이 도래한 6개 주문에서는 수량 차이 2건과 수령 미확인 1건이 검출됐습니다. 기한 내 배정률은 실제 납품완료율과 구분했습니다.</p>
<div class="links"><a href="output/daily_order_control.csv">출고 관리표</a><a href="output/retail_inventory_risk.csv">거래처 재고 분석표</a><a href="output/delivery_reconciliation.csv">납품 이력 대사표</a><a href="output/decision_options.csv">대안 비교 데이터</a><a href="https://github.com/SoyeonIm/apr-global-b2b-sales-operations">전체 코드·가상 데이터</a></div>
<small class="disclosure">공개 기업·리테일 정보와 자체 구성한 가상 운영 데이터 기반. 전 직장 내부 자료는 포함하지 않았습니다.</small>
''' 
css='''
:root{--ink:#192a37;--navy:#164a70;--muted:#586a78;--line:#dce3e8;--soft:#f3f6f8}
*{box-sizing:border-box}body{margin:0;background:#f4f6f7;color:var(--ink);font:15px/1.75 "Noto Sans KR","Apple SD Gothic Neo","Malgun Gothic",Arial,sans-serif}main{max-width:1040px;background:white;margin:28px auto;padding:45px 54px 34px}
header{border-top:5px solid var(--navy);padding-top:21px;padding-bottom:23px;border-bottom:1px solid var(--line)}h1{font-size:clamp(28px,4.2vw,42px);line-height:1.22;letter-spacing:-.045em;margin:5px 0 12px}header p{color:var(--muted);font-size:14px;margin:0}.name{font-size:12px;color:var(--navy);font-weight:700;letter-spacing:.02em}
section{padding:28px 0 26px;border-bottom:1px solid var(--line)}section:last-of-type{border:0}h2{font-size:25px;line-height:1.35;letter-spacing:-.04em;margin:0 0 13px;color:var(--ink)}h3{font-size:16px;margin:15px 0 8px;line-height:1.5}p{margin:8px 0 12px}a{color:var(--navy);text-underline-offset:3px}a:focus-visible{outline:2px solid var(--navy)}.lead{font-size:16px;line-height:1.75}.metrics{border-top:1px solid var(--navy);border-bottom:1px solid var(--line);display:grid;grid-template-columns:repeat(3,1fr);margin:18px 0 23px;padding:14px 0}.metric{padding:0 16px;border-right:1px solid var(--line)}.metric:first-child{padding-left:0}.metric:last-child{border:0}.metric span,.metric small{display:block;font-size:12px;color:var(--muted);line-height:1.5}.metric strong{font-size:30px;color:var(--navy);font-variant-numeric:tabular-nums;line-height:1.35;display:block;margin:5px 0;letter-spacing:-.04em}.split,.experience{display:grid;grid-template-columns:1fr 1fr;gap:26px;align-items:start}.experience>div{border-top:2px solid var(--navy);padding-top:3px}.experience h3{margin-top:9px}.experience p{font-size:14px}.charts{gap:26px;margin:16px 0}figure{margin:0;min-width:0}figure h3{margin-top:0}figcaption{font-size:12px;color:var(--muted);margin-bottom:11px}.chartrow{display:grid;grid-template-columns:126px 1fr 61px;gap:9px;align-items:center;margin:10px 0;font-size:12px}.chartrow b{text-align:right;white-space:nowrap}.track{height:13px;background:#e7edf1}.track div{height:100%}.fill{background:#92a8b7}.selected{background:var(--navy)}.note,.submeta,.disclosure{color:var(--muted);font-size:12px;line-height:1.55}.table-wrap{overflow-x:auto;margin:9px 0 12px}table{border-collapse:collapse;width:100%;font-size:13px;line-height:1.5;font-variant-numeric:tabular-nums}th{background:var(--soft);font-size:12px;font-weight:700;text-align:left;white-space:nowrap;color:#3e5261}td,th{padding:10px 9px;border-bottom:1px solid var(--line);vertical-align:top}td:first-child{font-weight:600}td:not(:first-child){min-width:88px}.numeric td:not(:first-child),.numeric th:not(:first-child){text-align:right;white-space:nowrap;min-width:0}.flow{display:flex;align-items:center;gap:11px;border-block:1px solid var(--line);padding:13px 0;margin:17px 0;justify-content:space-between}.flow div{font-weight:700;flex:1;min-width:0}.flow small{display:block;font-size:11px;font-weight:400;color:var(--muted)}.flow>span{color:var(--muted)}.takeaway{background:var(--soft);border-left:3px solid var(--navy);padding:12px 15px;margin:17px 0}.takeaway p{margin:4px 0 0}.mail{border-left:2px solid var(--line);padding:10px 16px;font-size:13px}.mail p{margin:4px 0}.links{display:flex;gap:18px;flex-wrap:wrap;margin:18px 0;font-size:13px}.disclosure{display:block}footer{font-size:11px;color:var(--muted);margin-top:0}
@media(max-width:720px){main{margin:0;padding:22px 17px}.metrics{grid-template-columns:1fr;padding:0}.metric,.metric:first-child{padding:10px 0;border-right:none;border-bottom:1px solid var(--line)}.metric:last-child{border:0}.split,.experience{grid-template-columns:1fr;gap:14px}.chartrow{grid-template-columns:100px 1fr 55px}.flow{flex-wrap:wrap;gap:10px}.flow div{flex:1 0 40%}.flow>span{display:none}th,td{padding:8px 7px}.numeric{min-width:420px}h2{font-size:22px}section{padding:22px 0}.note{font-size:11.5px}}
@media print{@page{size:A4;margin:12mm}body{background:white;font-size:10pt}main{max-width:none;margin:0;padding:0}h1{font-size:25pt}h2{font-size:17pt}h3{font-size:12pt}.metrics,.charts,.experience,tr,.takeaway{break-inside:avoid}.metric strong{font-size:20pt}.table-wrap{overflow:visible}.links{display:none}section{padding:14px 0}table{font-size:8.5pt}th{font-size:8pt}.note,.submeta,.disclosure{font-size:8pt}}
'''
body=section('market','해외 유통 확대와 재고 운영 과제',business)+section('nz-market','뉴질랜드 리테일 가격·프로모션 조사',market_focus)+section('experience','거래처 재고 분석 및 관리',experience)+section('case','재고 부족·납기 대응 시뮬레이션',simulation)+section('execution','출고 예외 및 데이터 대사',execution)
html='<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>APR 해외 B2B 운영 전략 | 임소연</title><style>'+css+'</style></head><body><main><header><div class="name">임소연 · Soyeon Joy Im</div><h1>APR 해외 B2B 유통·재고 운영 분석</h1><p>해외 유통 리서치 · 거래처 재고 분석 · 주문 데이터 관리 · 2026.12</p></header>'+body+'</main></body></html>'
(ROOT/'index.html').write_text(html)
print('Generated',len(html),'characters')
