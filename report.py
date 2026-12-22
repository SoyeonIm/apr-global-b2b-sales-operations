"""Generate the APR retail review from dated observed listing data."""
from pathlib import Path
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from html import escape
import csv
from analytics import reconcile, bundle_review, money_round, price_promo, cross_channel_audit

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

def render_report():
    t,r,nz=build()
    _,pairs=reconcile()
    audit=cross_channel_audit()
    audit.to_csv(ROOT/'output'/'item_master_audit.csv',index=False,encoding='utf-8-sig')
    photos={x['product']:x['asset'] for x in read('product_images.csv')}
    bundle_rows,separate_total,bundle_total,bundle_saving=bundle_review()
    def product(name,source,detail=''):
        return f'<div class="product"><img src="assets/products/{e(photos[name])}" alt="{e(name)}" width="52" height="52"><div>{link(source,name)}<small>{e(detail)}</small></div></div>'

    expiry_rows=[]
    for x in r:
        days=x['remaining_days']
        price=('$'+money(x['regular_price'])+' → ' if x['regular_price'] else '')+'$'+money(x['display_price'])
        status='Sold out' if x['display_status']=='Sold out' else 'Clearance · 30%'
        css_class='warn' if days<=180 else ''
        expiry_rows.append([product(x['product'],x['source'],x['pack']),
            f'<div class="shelf"><span class="track"><i style="width:{days/365*100:.1f}%"></i></span><b class="{css_class}">{days}일</b></div><small>{e(x["expiry"])}</small>',
            price,f'<span class="{css_class}">{status}</span>'])
    inventory=f"""
    <section>
      <div class="section-head"><div><small class="eyebrow">CANADA · Kbeauty Canada</small><h2>유통기한과 판매 상태 비교</h2></div><div class="metric"><b>5 SKU</b><small>잔여 150~288일</small></div></div>
      {table(['상품','잔여 유통기한','표시 가격 (CAD)','판매 상태'],expiry_rows,'expiry')}
      <p class="insight"><b>분석 결과</b> Clearance 4종 중 3종은 유통기한이 258~288일 남았는데도 동일하게 30% 할인 중입니다. 할인율만으로 체화재고를 판단하기보다 행사 여부와 Lot별 판매 속도를 함께 확인할 필요가 있습니다.</p><p class="note"><b>잔여 150일, 서로 다른 판매 상태</b> Retinol은 할인 판매 중이므로 소진 속도를, Hyaluronic은 Sold out이므로 다음 입고 일정과 입고 예정 Lot의 유통기한을 확인할 대상으로 구분했습니다.</p>
    </section>"""

    cards=[]
    for x in bundle_rows.to_dict('records'):
        cards.append(f'<div class="component">{product(x["product"],x["item_source"],x["pack"]+" · TCIN "+x["component_tcin"])}<div class="qty"><b>${money(x["price_usd"])}</b><small>× {x["qty"]}</small></div></div>')
    match_rows=[]
    for x in pairs.to_dict('records'):
        same=x['pack_match']=='규격 일치'
        detail=('규격 일치 · NZ 외 소재 상품' if x['nz_retailer']=='Mighty Ape' else '규격 일치') if same else '보류 · NZ 규격 필드 공란'
        match_rows.append([e(x['us_product'])+'<small>'+e(x['gtin'])+' · '+e(x['match_type'])+'</small>',
           link(x['us_source'],x['us_pack']),link(x['nz_source'],x['nz_retailer'])+'<small>'+e(x['nz_pack'] or '—')+'</small>',
           '<b class="'+('' if same else 'warn')+'">'+e(detail)+'</b>'])
    bundle=f"""
    <section>
      <div class="section-head"><div><small class="eyebrow">US · Target / NZ · Retailers</small><h2>Bundle 구성 및 상품코드 대사</h2></div><div class="metric"><b>4 SKU</b><small>Bundle 1개 구성</small></div></div>
      <div class="bundle-summary"><span>{link(bundle_rows.source.iloc[0],'PDRN Value Bundle')}<small>TCIN {bundle_rows.bundle_tcin.iloc[0]}</small></span><span><small>단품 합계</small><b>${separate_total}</b></span><span><small>Bundle</small><b>${bundle_total}</b></span><span><small>가격 차이</small><b>−${bundle_saving}</b></span></div>
      <div class="components">{''.join(cards)}</div>
      <div class="match"><div><b>상품코드 대사</b><small>Target 10개 상품코드 중 NZ 비교 표본 3건과 일치</small></div><div><b>3건</b> 식별번호 일치 <span class="sep">·</span> <b>2건</b> 규격 일치 <span class="sep">·</span> <b>1건</b> 보류</div></div>
      {table(['상품 / 식별번호','US 규격','NZ 판매처 / 규격','대사 결과'],match_rows,'recon')}
      <p class="insight"><b>분석 결과</b> Bundle 가격은 단품 합계보다 $4.10(5%) 낮습니다. Target은 구성품이 분리 배송될 수 있다고 안내하므로 Bundle 1개 주문을 구성품 4개로 전개하고, 단품 주문과 합산할 때 중복 집계를 방지하는 기준을 정리했습니다.</p><p class="note"><b>상품코드와 규격은 별도 검증</b> Wrapping Mask는 UPC가 같아도 NZ 규격 필드가 비어 있어 규격 일치 집계에서 제외했습니다. Zero Pore Pad는 판매처에 표시된 식별번호·규격이 일치하지만 NZ 외 소재로 표시되어 현지 재고와 구분했습니다.</p>
    </section>"""
    closing=f"""
    <div class="closing"><h2>해외영업지원 업무와의 연결</h2>
      {table(['확인 항목','분석 결과를 업무에 적용한다면'],[
      ['재고·유통기한','Lot별 잔여일과 판매 속도를 비교해 소진 검토 대상 분류'],
      ['주문·출고','Bundle 주문을 구성품 단위로 전개해 요청량과 출고량 대사'],
      ['상품 정보','식별번호·규격 불일치는 별도 확인 후 상품 마스터에 반영']
      ],'closing-table')}
      <p class="note">SAP 주문·납기 지원, Power Query 대사 및 매장별 재고 검토에서 익힌 방식을 상품 데이터 분석에 적용했습니다.</p><small>분석 범위: 공개 상품 정보 (실제 On-hand, 원가, 인허가 자료 제외)</small>
    </div>"""
    header="""
    <header><div class="author">임소연 · Soyeon Im</div>
    <h1>메디큐브 해외 리테일 상품 분석</h1>
    <p class="lead">해외 판매처의 상품 데이터를 수집해 유통기한과 판매 상태를 비교하고, 상품코드 및 Bundle 구성 수량을 검증했습니다.</p>
    <p class="meta">2026.12.22 · 미국 / 캐나다 / 뉴질랜드</p>
    <div class="context"><div><strong>94%</strong><small>해외 매출 비중 · 2026년 3Q <a href="https://www.yna.co.kr/view/AKR20261030048951527" target="_blank" rel="noopener">자료</a></small></div><div><strong>4,980억 원</strong><small>연결 재고자산 · 2026.9 말 <a href="https://www.popcornnews.net/news/articleView.html?idxno=142409" target="_blank" rel="noopener">자료</a></small></div><p>해외 유통망이 확대될수록 총재고뿐 아니라 거래처별 유통기한, 상품 규격, 주문 단위를 정확하게 파악하는 일이 중요해집니다. 실제 상품 정보에서 재고·출고 관리 시 확인할 지점을 찾아봤습니다.</p></div>
    <div class="workflow"><span>상품 데이터 수집</span><span aria-hidden="true">→</span><span>Python 정제·계산</span><span aria-hidden="true">→</span><span>SQL 상품코드 대사</span><span aria-hidden="true">→</span><span>재고·출고 관점 분석</span></div>
    </header>"""
    css="""
    :root{--navy:#16394e;--ink:#22333d;--sub:#596c75;--line:#dfe5e7;--pale:#f3f6f7;--warn:#a14b32}
    *{box-sizing:border-box}body{margin:0;background:#f2f4f5;color:var(--ink);font:14px/1.55 "Noto Sans KR","Apple SD Gothic Neo","Malgun Gothic",Arial,sans-serif}
    main{max-width:1060px;margin:24px auto;background:white;padding:30px 42px 24px}
    header{border-top:4px solid var(--navy);padding-top:16px;border-bottom:1px solid var(--line)}
    .author{font-size:12px;font-weight:700;color:var(--navy)}h1{font-size:clamp(26px,4vw,38px);line-height:1.25;letter-spacing:-.045em;margin:7px 0 10px;color:var(--navy)}
    .lead{font-size:15px;margin:0 0 8px;max-width:780px}.meta,small{font-size:11px;color:var(--sub);line-height:1.35}small{display:block;margin-top:3px}
    .context{display:grid;grid-template-columns:1fr 1.15fr 2.3fr;gap:16px;align-items:center;background:var(--pale);padding:12px 15px;margin:12px 0 3px}.context strong{font-size:21px;color:var(--navy);letter-spacing:-.04em}.context p{font-size:12px;margin:0}.context small a{white-space:nowrap}.note{font-size:12.5px;margin:8px 0 0;line-height:1.65}.note b{color:var(--navy);margin-right:5px}.recon td:first-child{font-weight:600}.recon td{font-size:12px}.recon small{font-weight:400}
    .workflow{display:flex;gap:10px;align-items:center;flex-wrap:wrap;padding:12px 0;font-size:12px;color:var(--navy);font-weight:600}
    .workflow span:nth-child(even){color:#8298a3;font-weight:400}
    section{padding:20px 0;border-bottom:1px solid var(--line)}.section-head{display:flex;align-items:center;justify-content:space-between;gap:16px;margin:0 0 10px}
    .eyebrow{font-size:10px;letter-spacing:.04em;font-weight:700;color:var(--sub)}
    h2{font-size:22px;line-height:1.3;letter-spacing:-.035em;color:var(--navy);margin:3px 0 0}
    .metric{flex:0 0 auto;text-align:right;color:var(--navy)}.metric b{font-size:22px;line-height:1.1}
    .table-wrap{overflow-x:auto}table{width:100%;border-collapse:collapse;font-size:12.5px;font-variant-numeric:tabular-nums}
    th{background:var(--pale);text-align:left;font-size:12px;color:var(--navy);white-space:nowrap}td,th{padding:7px 9px;border-bottom:1px solid var(--line);vertical-align:middle}.expiry td:not(:first-child){white-space:nowrap}
    .product{display:flex;gap:9px;align-items:center;line-height:1.35;font-weight:600;min-width:200px}.product img{width:48px;height:48px;object-fit:contain;flex:0 0 48px;background:white}.product small{font-weight:400}.product a{text-decoration:none}.product a:hover{text-decoration:underline}
    a{color:var(--navy);text-underline-offset:3px}.shelf{display:flex;align-items:center;gap:8px}.track{width:58px;height:6px;background:#e4eaee}.track i{display:block;height:6px;background:#6e91a1}.warn{color:var(--warn);font-weight:700}
    .insight{background:var(--pale);border-left:3px solid var(--navy);padding:9px 12px;margin:10px 0 0;font-size:13px}.insight b{color:var(--navy);margin-right:7px}
    .bundle-summary{display:grid;grid-template-columns:1.65fr repeat(3,1fr);align-items:center;gap:10px;background:var(--pale);padding:11px 13px;font-size:12px}.bundle-summary b{display:block;font-size:18px;color:var(--navy)}.bundle-summary a{font-weight:700}
    .components{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:10px 0}.component{display:flex;align-items:center;justify-content:space-between;gap:5px;border:1px solid var(--line);padding:8px}.component .product{min-width:0;font-size:12px}.qty{text-align:right;white-space:nowrap;color:var(--navy);font-size:12px}
    .match{display:flex;align-items:center;justify-content:space-between;gap:8px;border-bottom:1px solid var(--line);padding:8px 0;font-size:12px}.match b{color:var(--navy)}.sep{color:var(--sub);margin:0 3px}.sample{font-size:11px;color:var(--sub);margin:6px 0}
    .closing{padding:16px 0 0}.closing h2{font-size:17px;margin-bottom:8px}.closing-table th:first-child{width:28%}.closing-table td,.closing-table th{padding:6px 9px}
    footer{font-size:11px;color:var(--sub);margin-top:15px;padding-top:10px;border-top:1px solid var(--line)}
    @media(max-width:720px){main{margin:0;padding:18px 16px}.workflow{gap:5px;font-size:11px}.context{grid-template-columns:1fr 1fr;gap:8px}.context p{grid-column:1/-1}.recon{min-width:540px}.expiry{min-width:580px}.components{grid-template-columns:1fr}.bundle-summary{grid-template-columns:repeat(3,1fr);gap:7px}.bundle-summary>span:first-child{grid-column:1/-1}.bundle-summary b{font-size:16px}.match{align-items:flex-start;flex-direction:column}.section-head{gap:5px}.metric b{font-size:18px}h2{font-size:19px}.closing-table td{white-space:normal}}
    @media print{body{background:white}main{margin:0;padding:0;max-width:none}.table-wrap{overflow:visible}.component,tr{break-inside:avoid}.insight{break-inside:avoid}a{text-decoration:none}}
    """
    page='<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>메디큐브 해외 리테일 상품 분석 | 임소연</title><style>'+css+'</style></head><body><main>'+header+inventory+bundle+closing+'<footer>Python · pandas · SQL (SQLite) &nbsp; | &nbsp; <a href="https://github.com/SoyeonIm/apr-global-b2b-sales-operations">GitHub</a></footer></main></body></html>'
    (ROOT/'index.html').write_text(page,encoding='utf-8')
    return page

if __name__=='__main__':
    render_report()
    print('Built two-case retail analysis report')
