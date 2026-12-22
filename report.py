"""Generate the APR retail review from dated observed listing data."""
from pathlib import Path
from datetime import date
from decimal import Decimal
from html import escape
import csv
from analytics import reconcile, profile, target_item_master, bundle_review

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
master,pairs=reconcile()
summary=profile()
pairs=pairs.to_dict('records')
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
    rem=(f'<strong class="warn">{remain}일</strong>' if remain!='' and remain<=180 else f'{remain}일' if remain!='' else '—')
    flag=' class="warn"' if x['display_status']=='Sold out' else ''
    expiry_rows.append([product_cell(x['product'],x['source'],x['retailer']+' · '+x['pack']),
      e(x['expiry']),(rem,remain if remain!='' else 99999),e(x['currency'])+' '+price,discount,f'<span{flag}>{e(status)}</span><small>{e(age)}</small>'])
inventory=f'''
<p class="meta">Kbeauty Canada · 5 SKU · 기준일 2026.12.22 · CAD</p>
{sortable_table(['상품 / 거래처','유통기한','잔여일','표시 가격','할인','판매 상태'],expiry_rows,'inventory','expiry-table')}
{callout('재고 리뷰 포인트','동일한 150일의 잔여 유통기한에도 Retinol은 Clearance, Hyaluronic은 Sold out 상태입니다. Clearance 4종은 잔여 150~288일에 모두 30% 할인으로, 할인율만으로 소진 우선순위를 정하기 어렵습니다. Chemist Warehouse 매니저 미팅에서처럼 SKU별 판매 속도와 보유수량을 유통기한과 함께 검토하는 것이 핵심입니다.')}
<p class="meta">Shelf life = 표시 유통기한 − 기준일 · 180일 이하 강조</p>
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
{callout('SKU별 판매 신호 차이','동일 70매 규격인 Zero Pore Pad와 PDRN Pink Collagen Toning Gel Pads의 구매 표시 하한은 각각 104k+, 4k+입니다. 표시 하한의 비율은 26배입니다. 같은 상품군을 일괄 관리하기보다 거래처·상품별 판매 이력과 다음 입고일을 나눠 확인하는 편이 적절합니다.')}
<p class="meta">Source: <a href="https://www.target.com/b/medicube/-/N-q643leg6jg9" target="_blank" rel="noopener">Target 구매 표시</a> · 최근 한 달 구매 표시 하한(+) · 각 상품 판매 단위 기준</p>
'''
price_rows=[]
for x in nz:
    avg=Decimal(x['farmers_pair_avg_nzd']);cw=Decimal(x['chemist_nzd'])
    gap=avg-cw
    price_rows.append([product_cell(x['product'],detail=x['size']),link(x['chemist_source'],'$'+money(x['chemist_nzd'])),link(x['farmers_source'],'$'+money(x['farmers_nzd'])),'$'+money(x['farmers_pair_avg_nzd']),f'<strong class="{"warn" if gap<0 else ""}">{gap:+.2f}</strong>'])
prices=f'''
<p class="meta">뉴질랜드 Chemist Warehouse와 Farmers · 2026.12.22 수집 · NZD</p>
{table(['상품 / 규격','Chemist Warehouse','Farmers 단품','Farmers 2개 평균','가격 차이*'],price_rows,'price')}
{callout('판매 행사를 반영한 재고 데이터 해석','PDRN Pink Collagen Gel Mask는 단품 기준 Chemist Warehouse가 더 저렴하지만, Farmers의 2개 구매 행사 적용 시 개당 NZ$29.99로 NZ$5.00 낮아집니다. 거래처별 행사 기간과 판매 단위를 함께 기록하면 판매 속도 변화와 추가 출고 요청을 이해하는 데 도움이 됩니다.')}
<p class="meta">* Farmers 2개 평균 − Chemist Warehouse 단품 가격. 동일 상품 2개 구매, 두 번째 50% 할인 적용.</p>
'''
sku_rows=[]
for x in pairs:
    nz_stock={'Located outside New Zealand':'NZ 외부 소재 상품','In Stock; max purchase 2':'재고 있음 표시 · 최대 2개 구매','In Stock':'재고 있음 표시'}[x['nz_availability']]
    sku_rows.append([product_cell(x['us_product'],detail=x['us_pack']),f'<code>{e(x["gtin"])}</code><small>{e(x["match_type"])}</small>',link(x['us_source'],'Target · '+x['tcin'])+'<small>재고 있음 표시</small>',link(x['nz_source'],x['nz_retailer'])+'<small>'+e(x['nz_product'])+' · '+e(source_age(x['nz_source_age']))+'</small>',e(nz_stock)])
sku=f'''
<p>같은 메디큐브 상품도 판매처에 따라 이름과 상품코드가 다릅니다. 공개 UPC 및 상품 식별번호를 기준으로 미국과 뉴질랜드 상품 목록을 대사했습니다.</p>
{table(['상품 / 미국 규격','공개 식별번호','미국 판매처 코드','뉴질랜드 판매처','NZ 판매 상태'],sku_rows,'master')}
{callout('판매 국가와 재고 소재지 구분','Zero Pore Pad는 Target과 뉴질랜드 Mighty Ape의 판매 목록에서 식별번호가 일치하지만, Mighty Ape의 상품 소재지는 뉴질랜드 외부로 표시됩니다. 판매 국가를 재고 소재지로 간주하지 않고, 거래처·상품코드와 실제 출고 거점을 구분해서 관리해야 합니다.')}
<p class="meta">SQL 대사: 미국·NZ 6개 레코드 → 3개 상품 매칭 · Target Item Master 10개 UPC 체크디지트 검증</p>
'''
bundle_cards=[]
for x in bundle_rows.to_dict('records'):
    bundle_cards.append(f'<div class="bundle-item">{product_cell(x["product"],x["item_source"],x["pack"],"TCIN "+x["component_tcin"])}<div class="bundle-qty"><span>Qty {x["qty"]}</span><strong>${money(x["price_usd"])}</strong></div></div>')
bundle=f"""
<p class="meta">Target · {link(bundle_rows.source.iloc[0],'PDRN Value Bundle')} · Bundle TCIN {bundle_rows.bundle_tcin.iloc[0]} · USD</p>
<div class="bundle-stats"><div><small>단품 합계</small><strong>${separate_total}</strong></div><div><small>Bundle 가격</small><strong>${bundle_total}</strong></div><div><small>가격 차이</small><strong>−${bundle_saving} ({bundle_saving/separate_total:.1%})</strong></div></div>
<div class="bundle-grid">{''.join(bundle_cards)}</div>
{callout('Bundle 주문과 Component SKU의 관계','Target은 해당 Bundle의 구성품이 각각 배송될 수 있다고 안내합니다. 단일 Bundle 코드와 4개 Component SKU를 연결하면 세트 판매와 구성품 단위의 재고·출고 이력을 구분해서 볼 수 있습니다. 단품과 Bundle이 같은 구성품을 공유하는 경우에는 SKU 단위의 수요 중복 집계도 주의해야 합니다.')}
"""
review=f"""
{table(['Review 항목','관측된 판매 신호','연결할 운영 데이터'],[
['재고 소진','Retinol · Shelf life 150일 / 30% Clearance','SKU별 On-hand / 최근 판매량 / Lot / Expiry'],
['공급 일정','Zero Pore Pad · Target 104k+','PO / Requested Qty / Available Qty / ETA'],
['묶음 출고','PDRN Value Bundle · 4 Component SKU','Bundle 코드 / Component Qty / Shipment ID'],
['상품 마스터','Zero Pore Pad · NZ 외부 소재','Retailer Item Code / 출고 거점 / 국가별 포장·인증자료'],
['프로모션','Farmers 두 번째 50% 할인','행사 기간 / 행사 전후 Sell-out / Reorder'],
], 'review')}
"""
css='''
:root{--navy:#16394e;--ink:#22333d;--sub:#586b75;--line:#dfe5e7;--pale:#f3f6f7;--warn:#a14b32}
*{box-sizing:border-box}body{margin:0;background:#f3f5f6;color:var(--ink);font:15px/1.65 "Noto Sans KR","Apple SD Gothic Neo","Malgun Gothic",Arial,sans-serif}
main{max-width:1140px;margin:26px auto;background:#fff;padding:38px 48px 30px}
header{border-top:5px solid var(--navy);padding:20px 0 19px;border-bottom:1px solid var(--line)}
h1{font-size:clamp(28px,4vw,42px);letter-spacing:-.055em;line-height:1.22;margin:7px 0 12px}
.author{font-size:13px;font-weight:700;color:var(--navy)}header p{margin:5px 0;color:var(--sub)}
.summary{padding:19px 0;border-bottom:1px solid var(--line);display:grid;grid-template-columns:repeat(3,1fr);gap:20px}
.summary div{border-right:1px solid var(--line);padding-right:12px}.summary div:last-child{border:0}
.summary strong{display:block;font-size:28px;line-height:1.25;color:var(--navy);letter-spacing:-.035em}
.summary small{font-size:12px;margin-top:5px}.summary p{font-size:13px;margin:4px 0 0}
section{padding:24px 0;border-bottom:1px solid var(--line)}section:last-of-type{border:0}
h2{font-size:23px;letter-spacing:-.045em;line-height:1.35;margin:0 0 10px;color:var(--navy)}p{margin:8px 0 12px}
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
@media(max-width:720px){main{margin:0;padding:20px 16px}.summary{gap:8px}.summary strong{font-size:21px}.summary small,.summary p{font-size:10px}.summary div{padding-right:5px}h2{font-size:21px}table{min-width:660px}table.review{min-width:460px}.table-controls span{margin-left:0}.insight{font-size:13px}.table-controls input{width:140px}section{padding:20px 0}.bundle-grid{grid-template-columns:1fr}.bundle-stats strong{font-size:17px}.bundle-stats>div{padding:8px}.product-cell{min-width:210px}}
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
header=f'''<header><div class="author">임소연 · Soyeon Im</div><h1>메디큐브 해외 거래처 상품·재고 리뷰</h1><p>2026년 12월 | 미국 · 캐나다 · 뉴질랜드</p><p class="meta">Chemist Warehouse의 매니저 미팅용 판매·재고 분석 경험을 바탕으로, 실제 해외 리테일 데이터를 수집·대사하고 재고 리뷰 항목을 정리했습니다.</p></header>
<div class="summary"><div><strong>150일</strong><small>최단 공개 잔여 유통기한</small><p>할인과 품절 표시를 함께 검토</p></div><div><strong>104k+ / 4k+</strong><small>Target 동일 규격 패드</small><p>상품별 구매 표시 차이</p></div><div><strong>4 SKU</strong><small>Target PDRN Value Bundle</small><p>단품과 묶음 출고 기준을 구분</p></div></div>'''
html='<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>메디큐브 해외 거래처 상품·재고 리뷰 | 임소연</title><style>'+css+'</style></head><body><main>'+header+section('판매 상태 및 유통기한 리뷰',inventory)+section('재고 관리에 필요한 상품별 구매 동향',demand)+section('거래처 Item Master 대사',sku)+section('Value Bundle 구성 상품 분석',bundle)+section('뉴질랜드 판매 행사 비교',prices)+section('거래처별 Inventory & Sales Review',review)+'<div class="tech">분석: Python · pandas · SQL (SQLite) · JavaScript &nbsp; | &nbsp; <a href="https://github.com/SoyeonIm/apr-global-b2b-sales-operations">GitHub</a></div></main><script>'+js+'</script></body></html>'
(ROOT/'index.html').write_text(html,encoding='utf-8')
print('Built report:',summary,'product master rows:',len(master),'matched products:',len(pairs))
