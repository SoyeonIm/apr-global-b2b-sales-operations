# APR 해외 B2B 유통·재고 분석

임소연 (Soyeon Joy Im)

**[포트폴리오 보고서 보기](https://soyeonim.github.io/apr-global-b2b-sales-operations/)**

뉴질랜드 리테일 재무팀에서 경험한 매장별 판매·재고 분석과 Innomotics의 B2B 주문·납기 지원 업무를 바탕으로 구성한 프로젝트입니다.

## 분석 내용

| 구분 | 분석 내용 | 데이터 |
|---|---|---|
| 해외 유통 조사 | APR의 미국 리테일 확대 및 뉴질랜드 메디큐브 판매가격 비교 | [가격 비교](output/nz_retail_price_comparison.csv) |
| 판매·재고 분석 | 거래처별 판매 속도, 과잉재고, 품절 및 유통기한 비교 | [재고 분석표 (예시)](output/retail_inventory_risk.csv) |
| 주문 관리 | PO별 요청·배정 수량, 잔량, 출고 일정 및 예외 주문 확인 | [주문 관리표 (예시)](output/baseline_orders.csv) · [조율 후](output/daily_order_control.csv) |

## 분석 과정

```mermaid
flowchart LR
 A[데이터 수집] --> B[정리 및 검증]
 B --> C[거래처·SKU별 비교]
 C --> D[핵심 인사이트 시각화]
```

## 실행

Python으로 데이터 가공, 분석표 및 HTML 보고서를 생성합니다.

```bash
python ops_control.py
python retail_market.py
python report.py
python -m unittest discover -s tests
```
