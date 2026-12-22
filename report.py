"""Generate the APR retail review from dated observed listing data."""
from pathlib import Path
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from html import escape
import csv
from analytics import reconcile, profile, target_item_master, bundle_review, money_round, price_promo, cross_channel_audit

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
        x['discount_pct']=(100*(1-Decimal(x['display_price'])/Decimal(x['regular_price']))).quantize(Decimal('.1'),rounding=ROUND_HALF_UP) if x['regular_price'] else ''
        x['expected_30pct_cad']=str(money_round(Decimal(x['regular_price'])*Decimal('.7'))) if x['regular_price'] else ''
        x['price_qc_delta_cad']=str(Decimal(x['display_price'])-Decimal(x['expected_30pct_cad'])) if x['expected_30pct_cad'] else ''
    expiry.sort(key=lambda x:(x['remaining_days']=='',x['remaining_days'] or 0))
    for x in nz:
        total,avg,gap,spend_gap=price_promo(x['farmers_nzd'],x['chemist_nzd'])
        x['farmers_pair_total_nzd']=str(total)
        x['farmers_pair_avg_nzd']=str(avg)
        x['price_gap_nzd']=str(gap)
        x['order_spend_gap_nzd']=str(spend_gap)
    save('target_purchase_review.csv',target);save('retail_expiry_review.csv',expiry);save('nz_price_review.csv',nz)
    return target,expiry,nz

t,r,nz=build()
master,pairs=reconcile()
summary=profile()
pairs=pairs.to_dict('records')
audit=cross_channel_audit()
audit.to_csv(ROOT/'output'/'item_master_audit.csv',index=False,encoding='utf-8-sig')
missing=audit[audit.status.eq('NO_NZ_RECORD')]
pack_gap=audit[audit.status.eq('PACK_FIELD_GAP')]
matched=audit[audit.status.eq('MATCHED')]

by={x['product']:x for x in t}
photos={x['product']:x['asset'] for x in read('product_images.csv')}
item_master={x['product']:x for x in target_item_master().to_dict('records')}
bundle_rows,separate_total,bundle_total,bundle_saving=bundle_review()
def product_cell(name,source=None,detail='',code=''):
    title=link(source,name) if source else e(name)
    picture=f'<img src="assets/products/{e(photos[name])}" alt="{e(name)}" width="58" height="58" loading="lazy">'
    return f'<div class="product-cell">{picture}<div>{title}'+(f'<small>{e(detail)}</small>' if detail else '')+(f'<small class="item-code">{e(code)}</small>' if code else '')+'</div></div>'

def state_label(s):
    return s
def purchase_cell(x):
    value=x['monthly_purchase_floor']
    return f'<div class="purchase-cell"><span class="bar" style="--value:{value/189000*100:.2f}%"></span><strong>{value//1000:,}k+</strong></div>'
def sortable_table(head,rows,cls='',id=''):
    # Numeric sort uses the supplied value, not string lexicographic order.
    cells=[]
    for i,row in enumerate(rows):
        cells.append('<tr>'+''.join(f'<td data-sort="{e(c[1])}">{c[0]}</td>' if isinstance(c,tuple) else f'<td>{c}</td>' for c in row)+'</tr>')
    return f'<div class="table-wrap"><table id="{id}" class="{cls}"><thead><tr>'+''.join(f'<th scope="col" aria-sort="none"><button type="button" data-col="{i}">{e(h)}<span aria-hidden="true"> ↕</span></button></th>' for i,h in enumerate(head))+'</tr></thead><tbody>'+''.join(cells)+'</tbody></table></div>'
def source_age(a):
    return {'today':'당일','yesterday':'1일 전','2 weeks ago':'약 2주 전','2 months ago':'약 2개월 전','last month':'약 1개월 전'}.get(a,a)
def callout(title,body):
    return f'<aside class="insight"><strong>{title}</strong><p>{body}</p></aside>'
# Inventory signals first: real retail clearance and expiry dates.
expiry_rows=[]
for x in r:
    remain=x['remaining_days']
    status=state_label(x['display_status'])
    age=source_age(x['source_age'])
    discount=f"{x['discount_pct']:.0f}%" if x['discount_pct']!='' else '—'
    price=(money(x['regular_price'])+' → ' if x['regular_price'] else '')+money(x['display_price'])
    if x['expected_30pct_cad']:
        price+=f'<small>30% 환산 {money(x["expected_30pct_cad"])} · Δ {Decimal(x["price_qc_delta_cad"]):+.2f}</small>'
    severity='warn' if remain<=180 else ''
    rem=f'<div class="shelf"><span class="shelf-track"><i style="width:{remain/365*100:.1f}%"></i></span><strong class="{severity}">{remain}일</strong></div>'
    flag=' class="warn"' if x['display_status']=='Sold out' else ''
    expiry_rows.append([product_cell(x['product'],x['source'],x['retailer']+' · '+x['pack']),
      e(x['expiry']),(rem,remain if remain!='' else 99999),e(x['currency'])+' '+price,discount,f'<span{flag}>{e(status)}</span>'])
inventory=f'''
<p class="meta">Kbeauty Canada · 5 SKU · 기준일 2026.12.22 · CAD</p>
{sortable_table(['상품 / 거래처','유통기한','잔여일','표시 가격','할인','판매 상태'],expiry_rows,'inventory','expiry-table')}
{callout('Clearance와 잔여 유통기한','Clearance 4종 중 3종은 잔여 258~288일입니다. Kbeauty Canada는 정기 할인과 Clearance 행사를 운영한다고 안내하므로, 일괄 30% 할인은 유통기한 단독으로 설명할 수 없습니다. 행사 유형·시작일과 Lot별 판매 속도를 확인해 소진 대상과 일반 행사 상품을 구분하는 것이 적절합니다.')}
<div class="qc-line"><b>Price QC</b> · 30% 할인 환산가(소수 둘째 자리 반올림)와 실제 표시가 대사: 4건 모두 CAD 0.01 차이. 실제 표시가를 보존했습니다. <a href="https://kbeauty.ca/pages/about-us" target="_blank" rel="noopener">판매처 행사 안내</a></div>
<p class="meta">잔여 Shelf life = 표시 유통기한 − 2026.12.22 · 180일은 분석용 구분 기준 (막대 최대 365일)</p>
'''
target_rows=[]
for x in t:
    item=item_master.get(x['product'])
    code=f"TCIN {item['tcin']} · UPC {item['upc']}" if item else ''
    target_rows.append([product_cell(x['product'],item['source'] if item else x['source'],x['pack'],code),e(x['category']),(purchase_cell(x),x['monthly_purchase_floor']),('$'+money(x['price_usd']),x['price_usd']),(e(x['rating'])+' / '+e(x['reviews'])+'건',x['reviews']),e(state_label(x['order_button']))])
demand=f'''
<p class="meta">미국 Target · 최근 한 달 구매 표시 하한 · USD</p>
<div class="table-controls"><label for="product-search">상품 검색</label><input id="product-search" placeholder="예: PDRN, Pad" autocomplete="off"><label for="category-filter">상품군</label><select id="category-filter"><option value="">전체</option>{''.join(f'<option>{e(c)}</option>' for c in sorted(set(x['category'] for x in t)))}</select><span id="result-count" aria-live="polite">10개 상품</span></div>
{sortable_table(['상품 / 규격','상품군','구매 표시','판매가','평점 / 리뷰','판매 상태'],target_rows,'target','purchase-table')}
{callout('판매 단위와 가격을 분리한 비교','Travel size Mask는 $4.99에 189k+로, 일반 규격과 가격대가 달라 별도로 해석했습니다. 동일 70매 Pad 두 제품은 $20.99와 $23.99, 구매 표시 104k+와 4k+로 구분됩니다. 구매 표시 하한의 차이는 26배이나 실제 판매량 비율로 환산하지 않고, 동일 규격 내 Sell-out 확인 우선순위로 사용했습니다.')}
<p class="meta">Source: <a href="https://www.target.com/b/medicube/-/N-q643leg6jg9" target="_blank" rel="noopener">Target 구매 표시</a> · 최근 한 달 구매 표시 하한(+) · 각 상품 판매 단위 기준</p>
'''
price_rows=[]
for x in nz:
    avg=Decimal(x['farmers_pair_avg_nzd']);cw=Decimal(x['chemist_nzd'])
    gap=avg-cw
    price_rows.append([product_cell(x['product'],detail=x['size']),link(x['chemist_source'],'$'+money(x['chemist_nzd'])),link(x['farmers_source'],'$'+money(x['farmers_nzd'])),'$'+money(x['farmers_pair_total_nzd']),'$'+money(x['farmers_pair_avg_nzd']),f'<strong class="{"warn" if gap<0 else ""}">{gap:+.2f}</strong>'])
prices=f'''
<p class="meta">뉴질랜드 Chemist Warehouse와 Farmers · 온라인 표시 가격 · 2026.12.22 · NZD</p>
{table(['상품 / 규격','Chemist Warehouse','Farmers 단품','Farmers 2개 계산가','개당 평균','가격 차이*'],price_rows,'price')}
{callout('단가 절감과 실제 구매 금액','3종 모두 단품 가격은 Chemist Warehouse가 낮습니다. Farmers의 두 번째 50% 할인 적용 후에는 Gel Mask만 개당 NZ$4.99 저렴해집니다. 다만 2개 구매 계산 총액은 NZ$59.99로, Chemist Warehouse 단품보다 NZ$25.00 높습니다. 따라서 개당 가격과 주문당 지출을 나눠 비교했습니다.')}
<p class="meta">* Farmers 2개 평균 − Chemist Warehouse 단품 가격. 동일 상품 2개 구매, 두 번째 50% 할인 적용. Decimal ROUND_HALF_UP: 총액 = 단품 × 1.5, 개당 평균 = 반올림된 총액 ÷ 2. 각 계산 단계 소수 둘째 자리 반올림.</p>
'''
sku_rows=[]
for x in pairs:
    nz_name=link(x['nz_source'],x['nz_retailer'])+'<small>'+e(x['nz_product'])+'</small>'
    pack_check=('<strong>규격 일치</strong><small>'+e(x['us_normalized_pack']+' = '+x['nz_normalized_pack'])+'</small>') if x['pack_match']=='규격 일치' else '규격 검증 보류'
    sku_rows.append([product_cell(x['us_product'],detail=x['us_pack']),f'<code>{e(x["gtin"])}</code><small>{e(x["match_type"])}</small>',link(x['us_source'],'Target · '+x['tcin']),nz_name,pack_check])
gap_products=' · '.join(e(v) for v in missing['product'])
purchase_gaps=[x['product'] for x in t if x['product'] not in item_master]
sku=f"""
<p>판매처별 상품 목록을 식별번호 기준으로 JOIN한 후, 수량·용량 표기를 표준화해 규격까지 일치하는 상품을 분리했습니다.</p>
{table(['상품 / 미국 규격','공개 식별번호','미국 판매처 코드','NZ 판매처','대사 결과'],sku_rows,'master')}
{callout('식별번호와 판매 규격의 이중 검증','3개의 식별번호 매칭 중 Zero Pore Pad(70 ct)·PDRN Serum(30 ml)은 규격도 일치합니다. Zero Pore Pad의 Mighty Ape 판매 페이지에는 상품 소재지가 뉴질랜드 외부로 표기되어, 판매 국가와 출고 거점을 별도 필드로 관리할 필요가 있음을 보여줍니다.')}
<h3>Reconciliation Log</h3>
<div class="audit-stats"><span><b>{len(audit)}</b> Target UPC</span><span><b>{len(matched)}</b> 규격 일치</span><span><b>{len(pack_gap)}</b> 규격 검증 보류</span><span><b>{len(missing)}</b> NZ 표본 내 대응 코드 없음</span></div>
{table(['예외 유형','대상','처리 기준'],[
['PACK FIELD GAP · 1건',e(pack_gap.iloc[0]['product'])+'<small>NZ 상품 규격 필드 공란</small>','식별번호 매칭만 유지 · 규격 일치 집계 제외'],
['NO NZ RECORD · 7건',gap_products,'수집한 NZ 식별번호 3건과 LEFT JOIN 결과 · 매칭 집계 제외'],
['PURCHASE CODE GAP · 2건',' · '.join(e(v) for v in purchase_gaps),'수집한 Item Master에 연결할 코드 없음 · 구매 신호 표에만 유지']
], 'review audit')}
<p class="meta">Target Item Master 10건 vs NZ 식별번호 표본 3건 · UPC 10건 체크디지트 통과. 구매 신호 데이터 10건 중 8건 Item Master 연결 · Bundle 구성품 2건 추가로 Item Master 총 10건.</p>
"""
bundle_cards=[]
for x in bundle_rows.to_dict('records'):
    bundle_cards.append(f'<div class="bundle-item">{product_cell(x["product"],x["item_source"],x["pack"],"TCIN "+x["component_tcin"])}<div class="bundle-qty"><span>Qty {x["qty"]}</span><strong>${money(x["price_usd"])}</strong></div></div>')
bundle=f"""
<p class="meta">Target · {link(bundle_rows.source.iloc[0],'PDRN Value Bundle')} · Bundle TCIN {bundle_rows.bundle_tcin.iloc[0]} · USD</p>
<div class="bundle-stats"><div><small>단품 합계</small><strong>${separate_total}</strong></div><div><small>Bundle 가격</small><strong>${bundle_total}</strong></div><div><small>가격 차이</small><strong>−${bundle_saving} ({bundle_saving/separate_total:.1%})</strong></div></div>
<div class="bundle-grid">{''.join(bundle_cards)}</div>
<div class="formula-grid"><div><small>Component demand</small><strong>단품 주문량 + Bundle 주문량 × 구성 수량</strong></div><div><small>완전 구성 가능 수량</small><strong>MIN(구성품별 가용재고 ÷ 구성 수량, 내림)</strong></div></div>
{callout('Bundle 판매와 출고 수량 분리','Bundle 1개 주문은 구성 SKU별 1개씩, 총 4개 수요로 전개됩니다. Target의 분리 배송 안내를 반영해 주문 단위와 구성품 단위 출고 수량을 구분했습니다. 단품 판매와 Bundle 판매를 구성 SKU에서 합산하고 상위 Bundle 코드는 제외합니다. 완전 구성 가능 수량과 부분 출고 수량을 분리하면 주문별 미출고를 추적할 수 있습니다. 부분 출고 여부는 거래처 주문 조건과 대사합니다.')}
"""
review=f"""
<p class="meta">공개 데이터 분석 결과를 ERP·판매 이력으로 연결하는 관리 기준 및 처리 시점(제안)</p>
{table(['관리 대상','확인할 지표 / 데이터','판단 Trigger 및 처리','담당 / 기준 시점'],[
['Shelf life','Lot / Expiry / On-hand · 도착 시 잔여일 = 잔여일 − Lead time','거래처 최소 잔여일 미달 → 출고 보류, 대체 Lot 확인 및 처분 검토','SCM · MD / 출고 확정 전'],
['판매·출고','Open PO / In-transit / Available Qty / WOS','가용수량 &lt; 잔여 주문량 또는 ETA &gt; 요청일 → 대체 수량·일정 확인','Sales Ops · SCM / 당일'],
['Bundle 출고','Component Qty / Shipment ID / 잔여 주문량','구성품 부족 → 완전 구성 수량 계산, 부분 출고 조건 확인','Sales Ops · 물류 / 출고 확정 전'],
['Item Master','UPC / UOM / 국가별 라벨·인증자료','코드·규격 불일치 또는 필수 서류 누락 → 마스터·서류 확인 후 출고','MD · RA / 신규 SKU 등록 및 출고 전'],
['Promotion','행사 전·중·후 Sell-out / 주문 수량 / GP%','행사 종료 후 재고·판매·수익성 비교 → 재주문 및 행사 효과 검토','MD · Finance / 행사 종료 후'],
], 'review governance')}
"""
css='''
:root{--navy:#16394e;--ink:#22333d;--sub:#586b75;--line:#dfe5e7;--pale:#f3f6f7;--warn:#a14b32}
*{box-sizing:border-box}body{margin:0;background:#f3f5f6;color:var(--ink);font:15px/1.65 "Noto Sans KR","Apple SD Gothic Neo","Malgun Gothic",Arial,sans-serif}
main{max-width:1140px;margin:26px auto;background:#fff;padding:38px 48px 30px}
header{border-top:5px solid var(--navy);padding:20px 0 19px;border-bottom:1px solid var(--line)}
h1{font-size:clamp(28px,4vw,42px);letter-spacing:-.055em;line-height:1.22;margin:7px 0 12px}
.author{font-size:13px;font-weight:700;color:var(--navy)}header p{margin:5px 0;color:var(--sub)}
.workflow{padding:22px 0 18px;border-bottom:1px solid var(--line)}.workflow h2{font-size:18px;margin-bottom:14px}.flow{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:18px}.flow>div{position:relative;background:#f3f6f7;border-top:3px solid #53798e;padding:10px 12px;min-width:0}.flow>div:not(:last-child):after{content:"→";position:absolute;right:-16px;top:42%;color:#6f8591;font-size:17px}.flow small{font-weight:700;color:#53798e;margin-top:0}.flow b{display:block;font-size:14px;margin:4px 0;color:var(--navy)}.flow p{font-size:12px;line-height:1.5;margin:4px 0;color:var(--sub)}.shelf{display:flex;align-items:center;gap:7px}.shelf-track{width:54px;height:7px;background:#e5eaed;display:inline-block}.shelf-track i{display:block;height:7px;background:#7894a3}.formula-grid{display:grid;grid-template-columns:repeat(2,1fr);gap:10px;margin:14px 0}.formula-grid>div{padding:10px 12px;border:1px solid var(--line)}.formula-grid strong{font-size:12px;display:block;color:var(--navy)}.summary{padding:19px 0;border-bottom:1px solid var(--line);display:grid;grid-template-columns:repeat(3,1fr);gap:20px}
.summary div{border-right:1px solid var(--line);padding-right:12px}.summary div:last-child{border:0}
.summary strong{display:block;font-size:28px;line-height:1.25;color:var(--navy);letter-spacing:-.035em}
.summary small{font-size:12px;margin-top:5px}.summary p{font-size:13px;margin:4px 0 0}
section{padding:24px 0;border-bottom:1px solid var(--line)}section:last-of-type{border:0}
h3{font-size:16px;color:var(--navy);margin:20px 0 8px}.qc-line{font-size:12px;background:#f6f7f7;border-left:3px solid #8799a4;padding:9px 12px;margin:12px 0;color:var(--sub)}.audit-stats{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin:10px 0}.audit-stats span{padding:9px;background:var(--pale);font-size:11px;color:var(--sub)}.audit-stats b{display:block;font-size:21px;color:var(--navy)}.audit td:nth-child(2){max-width:480px}.governance td:first-child{width:13%}.governance td:last-child{width:19%}h2{font-size:23px;letter-spacing:-.045em;line-height:1.35;margin:0 0 10px;color:var(--navy)}p{margin:8px 0 12px}
.meta,small{font-size:12px;color:var(--sub);line-height:1.55}small{display:block;font-size:11px;margin-top:3px}
.insight{border-left:3px solid var(--navy);background:var(--pale);padding:10px 14px;margin:14px 0;font-size:14px}.insight p{margin:3px 0 0}
.table-wrap{overflow-x:auto;margin:12px 0}table{width:100%;border-collapse:collapse;font-size:12px;line-height:1.5;font-variant-numeric:tabular-nums}
th{text-align:left;background:var(--pale);color:var(--navy);font-size:12px;white-space:nowrap}td,th{padding:9px 8px;border-bottom:1px solid var(--line);vertical-align:middle}td:first-child{font-weight:600;min-width:175px}
td:not(:first-child){white-space:nowrap}.master td,.review td{white-space:normal!important}.review td:first-child{min-width:86px}.master td:first-child{min-width:150px}.inventory td:nth-child(4){white-space:nowrap}
th button{color:inherit;font:inherit;font-weight:700;background:none;border:0;padding:0;text-align:left;cursor:pointer;white-space:nowrap}th button span{font-size:10px;color:var(--sub)}
.purchase-cell{display:flex;align-items:center;gap:7px;min-width:155px}.purchase-cell .bar{width:100px;height:10px;background:#e4eaee;display:inline-block}.bar:after{content:"";display:block;width:var(--value);height:10px;background:#53798e}.purchase-cell strong{font-size:12px}
.table-controls{display:flex;gap:8px;flex-wrap:wrap;align-items:center;font-size:12px;color:var(--sub);margin:10px 0}.table-controls input,.table-controls select{font:inherit;border:1px solid #cbd6dd;padding:6px 8px;background:white;color:var(--ink);border-radius:3px}.table-controls input{width:170px}.table-controls span{margin-left:auto}
.product-cell{display:flex;gap:10px;align-items:center;min-width:230px;line-height:1.35}.product-cell img{flex:0 0 58px;width:58px;height:58px;object-fit:contain;background:#fff;border:1px solid #edf0f1;border-radius:4px}.product-cell>div{min-width:0}.product-cell .item-code{font-size:10px;color:var(--sub);font-weight:400;overflow-wrap:anywhere}.bundle-stats{display:grid;grid-template-columns:repeat(3,1fr);gap:1px;background:var(--line);border:1px solid var(--line);margin:14px 0}.bundle-stats>div{background:var(--pale);padding:10px 15px}.bundle-stats strong{display:block;font-size:23px;color:var(--navy);letter-spacing:-.03em}.bundle-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}.bundle-item{border:1px solid var(--line);padding:12px;display:flex;align-items:center;justify-content:space-between;gap:8px;font-size:12px}.bundle-item .product-cell{min-width:0;font-weight:600}.bundle-qty{flex:0 0 auto;text-align:right;color:var(--sub);font-size:11px}.bundle-qty strong{display:block;color:var(--navy);font-size:14px}.bundle-item img{width:70px;height:70px;flex-basis:70px}
.warn{color:var(--warn);font-weight:700}a{color:var(--navy);text-underline-offset:3px}code{font-size:11px;font-family:monospace;white-space:nowrap}.tech{font-size:12px;color:var(--sub);padding:14px 0;border-top:1px solid var(--line)}
[hidden]{display:none!important}:focus-visible{outline:2px solid #53798e;outline-offset:3px}
@media(max-width:720px){.flow{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}.flow>div:after{display:none}.formula-grid{grid-template-columns:1fr}.audit-stats{grid-template-columns:repeat(2,1fr)}main{margin:0;padding:20px 16px}.summary{gap:8px}.summary strong{font-size:21px}.summary small,.summary p{font-size:10px}.summary div{padding-right:5px}h2{font-size:21px}table{min-width:660px}table.review{min-width:460px}.table-controls span{margin-left:0}.insight{font-size:13px}.table-controls input{width:140px}section{padding:20px 0}.bundle-grid{grid-template-columns:1fr}.bundle-stats strong{font-size:17px}.bundle-stats>div{padding:8px}.product-cell{min-width:210px}}
@media print{body{background:white}main{max-width:none;margin:0;padding:0}.summary,.insight,tr{break-inside:avoid}.table-wrap{overflow:visible}.table-controls{display:none}table{min-width:0}section{padding:15px 0}h1{font-size:28pt}h2{font-size:16pt}td,th{padding:6px 5px}a{text-decoration:none}}
'''
js='''
document.querySelectorAll('th button[data-col]').forEach(button=>{
 button.addEventListener('click',()=>{
  const table=button.closest('table'), th=button.parentElement, col=Number(button.dataset.col);
  const direction=th.getAttribute('aria-sort')==='ascending'?'descending':'ascending';
  table.querySelectorAll('th').forEach(h=>h.setAttribute('aria-sort','none'));
  th.setAttribute('aria-sort',direction);
  const rows=Array.from(table.tBodies[0].rows);
  rows.sort((a,b)=>{
    const x=a.cells[col].dataset.sort??a.cells[col].textContent.trim(),y=b.cells[col].dataset.sort??b.cells[col].textContent.trim();
    const diff=x!==''&&y!==''&&Number.isFinite(Number(x))&&Number.isFinite(Number(y))?Number(x)-Number(y):x.localeCompare(y,'ko',{numeric:true});
    return direction==='ascending'?diff:-diff;
  }).forEach(row=>table.tBodies[0].appendChild(row));
 });
});
const search=document.getElementById('product-search'),category=document.getElementById('category-filter');
const filter=()=>{let count=0;const q=search.value.trim().toLowerCase();for(const row of document.querySelectorAll('#purchase-table tbody tr')){const show=row.textContent.toLowerCase().includes(q)&&(!category.value||row.cells[1].textContent===category.value);row.hidden=!show;if(show)count++;}document.getElementById('result-count').textContent=count+'개 상품';};
search.addEventListener('input',filter);category.addEventListener('change',filter);
'''
header=f"""<header><div class="author">임소연 · Soyeon Im</div><h1>메디큐브 해외 Retail SKU 분석</h1><p>Sales Signals · Item Master · Inventory Review</p><p class="meta">2026년 12월 | 미국 · 캐나다 · 뉴질랜드</p></header>
<div class="workflow"><h2>분석 과정</h2><div class="flow"><div><small>01 · Collect</small><b>상품 데이터 수집</b><p>3개국 · 6개 판매처<br>상품·가격·유통기한·코드</p></div><div><small>02 · Normalize</small><b>정제 및 표준화</b><p>판매 단위·통화·상품명<br>잔여일·할인율 계산</p></div><div><small>03 · Reconcile</small><b>SQL 데이터 대사</b><p>Target UPC 체크디지트 10건<br>거래처 상품 매칭·Bundle 전개</p></div><div><small>04 · Analyze</small><b>SKU별 비교 분석</b><p>판매 신호·재고 검토 대상<br>가격 및 출고 관리 항목</p></div></div></div>
<div class="summary"><div><strong>5 SKU</strong><small>유통기한·판매 상태 비교</small><p>Clearance 4종 · Sold out 1종</p></div><div><strong>10 SKU</strong><small>Target 구매 표시 분석</small><p>상품별 판매 단위·가격 비교</p></div><div><strong>3건 매칭</strong><small>Target 10건 × NZ 3건 대사</small><p>규격 일치 2건 · 규격 보류 1건</p></div></div>"""
html='<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>메디큐브 해외 Retail SKU 분석 | 임소연</title><style>'+css+'</style></head><body><main>'+header+section('Shelf life & Clearance 분석',inventory)+section('Target SKU별 구매 신호 분석',demand)+section('거래처 Item Master 대사',sku)+section('Value Bundle 구성 상품 분석',bundle)+section('뉴질랜드 판매 행사 비교',prices)+section('Inventory & Order 데이터 연결 기준',review)+'<div class="tech">분석: Python · pandas · SQL (SQLite) · JavaScript &nbsp; | &nbsp; <a href="https://github.com/SoyeonIm/apr-global-b2b-sales-operations">GitHub</a></div></main><script>'+js+'</script></body></html>'
(ROOT/'index.html').write_text(html,encoding='utf-8')
print('Built report:',summary,'product master rows:',len(master),'matched products:',len(pairs))
