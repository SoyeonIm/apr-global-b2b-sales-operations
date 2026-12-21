# APR Global B2B Sales Operations

**임소연 (Soyeon Joy Im) | 해외 B2B 영업지원 포트폴리오**

[유통·재고 운영 분석 보고서 열기](https://soyeonim.github.io/apr-global-b2b-sales-operations/)

APR의 글로벌 유통 확대를 배경으로, 한 페이지에 공개 기업·뉴질랜드 리테일 조사, 거래처 재고 분석, 출고 예외 및 데이터 대사 결과를 담았습니다. Innomotics에서 경험한 공장·대리점 납기 조율과 Chemist Warehouse 매장별 판매 및 재고 검토 경험을 결합했습니다.

## 운영 방식

```mermaid
flowchart LR
 P[Buyer PO] --> A[가용재고와 납기 확인]
 A --> D{공급/문서 기준 충족?}
 D -->|예| S[출고·ASN]
 D -->|아니오| E[예외 목록 및 담당자]
 E --> C[조달 비용·납기 비교]
 C --> A
 S --> R[수령 확인·대사]
 R --> M[월간 거래처 재고 리뷰]
 M --> P
```

## 핵심 제안 (가상 데이터)

| 대안 | 출고기한 내 배정률 | 추가 조달비 USD | 조건부 공헌이익률 |
|---|---:|---:|---:|
| 기준 운영 | 83.1% | 0 | — |
| 거점 조율 2건 | 91.1% | 1,750 | 24.3% |
| 전량 조율 3건 | 93.8% | 2,950 | 19.7% |

가상 기준 공헌이익률 20%를 충족하는 조합 중 배정량이 가장 많은 안을 제안합니다. 판매 손실 방지 가정 아래의 조건부 효과이며 실제 매출, GP, 이익 또는 운송견적이 아닙니다. 출고 배정률과 실제 수령 기준 OTIF는 구분합니다. 제안안에서 조율 수량 900개 중 750개는 기한 내 추가 배정, 150개는 기말 가용재고 증가분입니다. 전용 패드 긴급 조달은 추가 배정당 USD 4.80이며 조건부 공헌이익률 11.0%입니다. 비교 결과는 추가 배정 품목이 전부 미판매 손실을 방지한다는 가정이며, 손실 방지율 50%의 제안안 순공헌은 USD 250입니다.

## 실무용 분석 결과

| 자료 | 목적 |
|---|---|
| [NZ Retail Snapshot](output/nz_retail_price_comparison.csv) | 공개 리테일 표시가 및 2개 구매 평균가 비교 |
| [Daily Order Control](output/daily_order_control.csv) | PO/SKU/국가, 출고 마감, 예정 도착일, 잔량, 원인 가설, 담당·회신기한 |
| [Delivery Reconciliation](output/delivery_reconciliation.csv) | ERP·ASN·수령 수량 및 OTIF 검증 |
| [Decision Options](output/decision_options.csv) | 8개 공급 조합의 비용 및 조건부 공헌이익 비교 |
| [Retail Inventory Risk](output/retail_inventory_risk.csv) | 판매 속도, DOI, 과잉재고, 품절·유통기한, 장부 대사 |
| [Control Assumptions](data/control_config.json) | 기준일, 통화, 가상 단가·리드타임·판정 기준 |

뉴질랜드 리테일 표시가격은 공개 상품 목록의 검색 수집본입니다. 주문·납품 및 리테일 재고 표본은 독립적으로 설계한 가상 데이터입니다. 거래처 명칭·SKU는 예시이며 전 직장의 내부 자료와 수치를 공개하지 않았습니다.

## 재현 방법

Python 3.9 이상, 외부 패키지 없이 실행 가능합니다.

```bash
python report.py
python -m unittest discover -s tests -v
```

출고 모델, 재고 위험 모델, 수량 대사·비용 비교 및 HTML을 다시 생성합니다. 20개 테스트로 안전재고 보호, 서류 보류, 다른 포장 대체 금지, 조달비 기준, 주문 수량 보존, 미확인 수령, 재고 대사 차이 및 품절 시 과잉원가 산정 보류를 검사합니다. PDF는 이전 버전의 조달 시뮬레이션 요약 산출물입니다. 최신 분석은 공개 보고서에서 확인할 수 있습니다.

## 공개 참고자료

- [Chemist Warehouse NZ 메디큐브 목록](https://www.chemistwarehouse.co.nz/v1/shop-online/7633/category)
- [Farmers NZ 메디큐브 목록](https://www.farmers.co.nz/brand/medicube?tracking=offers)
- [APR 2026년 3분기 실적](https://apr.teamblog.io/3q26-earnings)
- [APR 2026년 3분기 분기보고서](https://cdn.financialreports.eu/financialreports/media/filings/16177/2026/RNS/16177_rns_2026-11-13_40d1f9a5-bc39-4298-a260-94ab61b33fb6.html)
- [APR 미국 코스트코 입점 발표](https://apr.teamblog.io/medicube-costco-us)
- [ASCM SCOR: Perfect Customer Order Fulfillment](https://scor.ascm.org/performance/reliability/RL.1.1)
- [GS1: Delivery Management](https://www.gs1.org/docs/tl/GS1Standards_DeliveryManagement.pdf)

개인 지원 프로젝트이며 APR의 공식 문서가 아닙니다.
