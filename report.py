"""Generate the APR retail review from dated observed listing data."""
from pathlib import Path
from datetime import date
from decimal import Decimal
from html import escape
import csv

ROOT=Path(__file__).parent
AS_OF=date(2026,12,22)
def read(name):
    with (ROOT/'data'/name).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
def save(name,rows):
    with (ROOT/'output'/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def e(v):return escape(str(v),quote=True)
def money(v):return f'{Decimal(v):,.2f}' if v else '—'
def link(x,name):return f'<a href="{e(x)}" target="_blank" rel="noopener">{e(name)}</a>'
def table(head,rows,cls=''):
    return f'<div class="table-wrap"><table class="{cls}"><thead><tr>'+''.join(f'<th scope="col">{e(h)}</th>' for h in head)+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{c}</td>' for c in row)+'</tr>' for row in rows)+'</tbody></table></div>'
def bar(label,value,maxval,display,accent=False):
    return f'<div class="barrow"><span>{e(label)}</span><div class="track" aria-hidden="true"><div class="{"accent" if accent else ""}" style="width:{100*value/maxval:.2f}%"></div></div><b>{e(display)}</b></div>'
def section(title,content):
    return f'<section><h2>{title}</h2>{content}</section>'
def note(title,content):
    return f'<div class="insight"><b>{title}</b><p>{content}</p></div>'
def build():
    target=read('target_purchase_signals.csv'); expiry=read('retail_expiry_signals.csv'); nz=read('nz_retail_snapshot.csv')
    assert len({x['product'] for x in target})==len(target)
    for x in target:
        x['monthly_purchase_floor']=int(x['monthly_purchase_floor'])
        assert x['monthly_purchase_floor']>0
    target.sort(key=lambda x:x['monthly_purchase_floor'],reverse=True)
    for x in expiry:
        x['remaining_days']=(date.fromisoformat(x['expiry'])-AS_OF).days if x['expiry'] else ''
        x['discount_pct']=round(100*(1-Decimal(x['display_price'])/Decimal(x['regular_price'])),1) if x['regular_price'] else ''
    expiry.sort(key=lambda x:(x['remaining_days']=='',x['remaining_days'] or 0))
    for x in nz:
        x['farmers_pair_avg_nzd']=str((Decimal(x['farmers_nzd'])*Decimal('0.75')).quantize(Decimal('.01')))
        x['price_gap_nzd']=str(Decimal(x['farmers_pair_avg_nzd'])-Decimal(x['chemist_nzd']))
    save('target_purchase_review.csv',target);save('retail_expiry_review.csv',expiry);save('nz_price_review.csv',nz)
    return target,expiry,nz

t,r,nz=build()
by={x['product']:x for x in t}
p1=by['Zero Pore Pad']['monthly_purchase_floor'];p2=by['PDRN Pink Collagen Toning Gel Pads']['monthly_purchase_floor']
charts=''.join(bar(x['product'],x['monthly_purchase_floor'],max(y['monthly_purchase_floor'] for y in t),f"{x['monthly_purchase_floor']//1000:,}k+",x['category']=='Pad') for x in t)
demand=f'''
<p class="meta">미국 Target · 최근 한 달 구매 표시 건수 · 검색 수집 2026.12.22</p>
<div class="chart">{charts}</div>
{note('동일 규격 패드도 수요 신호에 차이','70매 규격의 Zero Pore Pad는 104k+, PDRN Pink Collagen Toning Gel Pads는 4k+로 표시됩니다. 공개 구매 하한의 비율은 '+str(p1//p2)+'배입니다. 같은 패드 카테고리라도 SKU별 판매 속도와 재고 소진을 별도로 확인할 필요가 있습니다.')}
{table(['비교 품목','판매가 (USD)','구매 표시','리뷰','주문 버튼'],[[e(x['product'])+'<small>'+e(x['pack'])+'</small>','$'+money(x['price_usd']),f"{x['monthly_purchase_floor']//1000}k+",e(x['rating'])+' / '+e(x['reviews'])+'건','장바구니 추가'] for x in t if x['category']=='Pad' or x['product']=='PDRN Pink Peptide Serum'])}
<p class="meta">구매 표시값의 +는 하한을 의미합니다. 마스크와 패드의 판매 단위는 구분해 해석합니다. 자료: {link(t[0]['source'],'Target 브랜드 목록')} · {link(by['PDRN Pink Collagen Toning Gel Pads']['source'],'토너·패드 목록')} · {link(by['PDRN Pink Peptide Serum']['source'],'기프트 목록')}</p>
'''
expiry_rows=[]
for x in r:
    s={'Add to cart':'구매 버튼','Sold out':'품절 표시','Unconfirmed':'미확인'}[x['display_status']]
    pri=' class="alert"' if x['display_status']=='Sold out' else ''
    remain=f"{x['remaining_days']}일" if x['remaining_days']!='' else '—'
    discount=f"{x['discount_pct']:.0f}%" if x['discount_pct']!='' else '—'
    price=(money(x['regular_price'])+' → ' if x['regular_price'] else '')+money(x['display_price'])
    expiry_rows.append([link(x['source'],x['product'])+'<small>'+e(x['retailer'])+' · '+e(x['market'])+'</small>',e(x['expiry'] or '미공개'),f'<span{pri}>{remain}</span>',e(x['currency'])+' '+price,discount,f'<span{pri}>{s}</span>'])
shelf=f'''
<p>매니저 미팅에서 저회전 상품과 품절 상품을 함께 검토했던 경험을 바탕으로, 메디큐브 판매처에서 확인 가능한 유통기한·재고 상태·할인 정보를 정리했습니다.</p>
<div class="mini-metrics"><div><small>최단 잔여 유통기한</small><strong>{min(x['remaining_days'] for x in r if x['remaining_days']!='')}일</strong><small>Kbeauty Canada</small></div><div><small>클리어런스 표시</small><strong>{sum(x['clearance']=='yes' for x in r)}개</strong><small>거래처별 상품 관측 건수</small></div><div><small>품절 표시</small><strong>{sum(x['display_status']=='Sold out' for x in r)}개</strong><small>Hyaluronic Multi Peptide Serum</small></div></div>
{table(['상품 / 판매처','유통기한','잔여일','표시 가격','할인','판매 상태'],expiry_rows,'expiry')}
{note('판매 상태와 유통기한을 함께 검토','Retinol Boosting Serum은 잔여 150일에 30% 할인, 같은 유통기한의 Hyaluronic Multi Peptide Serum은 품절로 표시됐습니다. One Day Exosome Shot 2000은 캐나다와 뉴질랜드 모두 30% 할인 사례가 관측됩니다. 상품별 잔량과 판매 속도를 함께 확인해야 할인과 추가 공급 필요성을 구분할 수 있습니다.')}
<p class="meta">잔여일 = 공개 유통기한 − 2026.12.22. HIKOCO는 유통기한 임박 할인 명시(약 2주 전 수집본), 판매 상태는 미확인.</p>
'''
price_rows=[]
for x in nz:
    avg=Decimal(x['farmers_pair_avg_nzd']);cw=Decimal(x['chemist_nzd'])
    price_rows.append([e(x['product'])+'<small>'+e(x['size'])+'</small>','$'+money(x['chemist_nzd']),'$'+money(x['farmers_nzd']),'$'+money(x['farmers_pair_avg_nzd']),('Farmers' if avg<cw else 'Chemist Warehouse')])
prices=f'''
<p class="meta">뉴질랜드 Chemist Warehouse 및 Farmers · NZD · 2026.12.22 수집</p>
{table(['상품 / 규격','Chemist Warehouse','Farmers 단품','Farmers 2개 평균','2개 구매 시 저가'],price_rows,'price')}
{note('프로모션과 판매 단위를 반영한 재고 리뷰','PDRN Pink Collagen Gel Mask 4매는 Chemist Warehouse 단품 NZ$34.99보다 Farmers의 2개 구매 시 개당 NZ$29.99가 낮습니다. 거래처별 가격만 비교하는 대신 행사 기간, 판매 단위와 판매량을 함께 기록하면 재고 소진 속도 차이를 해석하는 데 도움이 됩니다.')}
<p class="meta">Farmers 2개 평균 = 동일 상품 2개 구매, 두 번째 50% 할인 적용. 자료: {link(nz[0]['chemist_source'],'Chemist Warehouse')} · {link(nz[0]['farmers_source'],'Farmers')}</p>
'''
review=f'''
{table(['구분','관측 결과','재고 리뷰 시 확인할 항목'],[
['판매 상위','Zero Pore Pad · 104k+','거래처별 판매량, 가용재고, 다음 입고일'],
['판매 신호 차이','PDRN Toning Gel Pads · 4k+','판매 시작일, 주간 판매량, 재고일수'],
['소진 할인','Exosome Shot 2000 · NZ / CA 30%','배치별 잔량, 잔여 유통기한, 행사 전후 판매량'],
['품절','Hyaluronic Multi Peptide Serum · CA','품절 시작일, 미출고 주문, 입고 예정일'],
], 'review')}
<p>리테일러의 구매 표시·가격·품절·유통기한을 SKU 단위로 정리했습니다. 실제 재고일수와 과잉재고는 거래처의 보유수량 및 판매량을 확보한 뒤 계산할 수 있도록 관리 항목을 구분했습니다.</p>
<div class="downloads"><a href="output/target_purchase_review.csv">구매 신호 데이터 (CSV)</a><a href="output/retail_expiry_review.csv">유통기한·판매 상태 (CSV)</a><a href="output/nz_price_review.csv">NZ 가격 비교 (CSV)</a></div>
'''
css='''
:root{--navy:#153b52;--ink:#23323a;--sub:#586b75;--line:#dfe5e7;--pale:#f3f6f7;--red:#a04b32}*{box-sizing:border-box}body{margin:0;background:#f2f4f5;color:var(--ink);font:15px/1.7 "Noto Sans KR","Apple SD Gothic Neo","Malgun Gothic",Arial,sans-serif}main{max-width:1040px;margin:24px auto;background:#fff;padding:42px 52px}header{border-top:5px solid var(--navy);padding:19px 0 23px;border-bottom:1px solid var(--line)}h1{font-size:clamp(27px,4vw,40px);letter-spacing:-.04em;line-height:1.25;margin:6px 0 10px}header p{margin:0;color:var(--sub)}.author{font-size:13px;font-weight:700;color:var(--navy)}section{padding:25px 0;border-bottom:1px solid var(--line)}section:last-of-type{border:0}h2{font-size:23px;letter-spacing:-.035em;line-height:1.4;margin:0 0 12px}p{margin:8px 0 12px}.meta{font-size:12px;color:var(--sub);line-height:1.6}.chart{margin:20px 0}.barrow{display:grid;grid-template-columns:minmax(195px,38%) 1fr 55px;gap:10px;align-items:center;margin:11px 0;font-size:12px}.barrow b{white-space:nowrap;text-align:right}.track{height:13px;background:#eaf0f2}.track div{height:100%;background:#7897a9}.track .accent{background:var(--navy)}.insight{margin:15px 0;background:var(--pale);border-left:3px solid var(--navy);padding:12px 16px;font-size:14px}.insight p{margin:3px 0 0}.mini-metrics{display:grid;grid-template-columns:repeat(3,1fr);border-block:1px solid var(--line);margin:16px 0;padding:13px 0;gap:10px}.mini-metrics>div{padding:0 12px;border-right:1px solid var(--line)}.mini-metrics>div:last-child{border:0}.mini-metrics strong{font-size:29px;display:block;line-height:1.4;color:var(--navy)}small{display:block;color:var(--sub);font-size:11px;line-height:1.5}.table-wrap{overflow-x:auto;margin:13px 0}table{width:100%;border-collapse:collapse;font-size:12.5px;line-height:1.55;font-variant-numeric:tabular-nums}th{text-align:left;background:var(--pale);color:var(--navy);white-space:nowrap}td,th{padding:10px 9px;border-bottom:1px solid var(--line);vertical-align:top}td:first-child{font-weight:600;min-width:180px}td:not(:first-child){white-space:nowrap}.review td{white-space:normal!important}.review td:first-child{min-width:85px}.alert{color:var(--red);font-weight:700}a{color:var(--navy);text-underline-offset:3px}.downloads{display:flex;flex-wrap:wrap;gap:14px;font-size:12px;margin-top:16px}footer{border-top:1px solid var(--line);padding-top:13px;color:var(--sub);font-size:12px}@media(max-width:720px){main{margin:0;padding:22px 17px}.barrow{grid-template-columns:minmax(128px,43%) 1fr 43px;font-size:10.5px;gap:6px}.mini-metrics{gap:5px}.mini-metrics>div{padding:0 5px}.mini-metrics strong{font-size:22px}.mini-metrics small{font-size:10px}table{min-width:590px}table.review{min-width:480px}h2{font-size:21px}}@media print{body{background:white}main{margin:0;padding:0;max-width:none}.barrow,.insight,tr,.mini-metrics{break-inside:avoid}.table-wrap{overflow:visible}}
'''
html='<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>메디큐브 해외 유통 상품 리뷰 | 임소연</title><style>'+css+'</style></head><body><main><header><div class="author">임소연 · Soyeon Joy Im</div><h1>메디큐브 해외 유통 상품 리뷰</h1><p>2026년 12월 | 미국·캐나다·뉴질랜드 리테일 데이터 분석</p><p class="meta">Chemist Warehouse 매장별 판매·재고 검토 경험을 바탕으로, 해외 거래처의 상품 데이터를 정리하고 확인이 필요한 항목을 선별했습니다.</p></header>'+section('미국 Target · 상품별 구매 동향',demand)+section('캐나다·뉴질랜드 · 유통기한 및 재고 신호',shelf)+section('뉴질랜드 · 판매 행사와 가격 비교',prices)+section('거래처별 재고 리뷰 항목',review)+'<footer><a href="https://github.com/SoyeonIm/apr-global-b2b-sales-operations">GitHub 프로젝트</a></footer></main></body></html>'
(ROOT/'index.html').write_text(html,encoding='utf-8')
print('Built report:',len(t),'Target products,',len(r),'expiry/availability observations,',len(nz),'NZ comparisons')
