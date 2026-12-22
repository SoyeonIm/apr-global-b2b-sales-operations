# 메디큐브 해외 유통 상품 리뷰

임소연 (Soyeon Joy Im) | 2026년 12월

**[포트폴리오 보고서 보기](https://soyeonim.github.io/apr-global-b2b-sales-operations/)**

Chemist Warehouse NZ의 매장별 판매·재고 리뷰 경험을 참고하여 미국·캐나다·뉴질랜드에서 관측한 메디큐브 상품의 구매 신호, 판매 상태, 유통기한, 프로모션을 정리했습니다.

| 분석 | 원자료 | 분석표 |
|---|---|---|
| 미국 Target 구매 표시 | [상품별 수집 데이터](data/target_purchase_signals.csv) | [구매 신호](output/target_purchase_review.csv) |
| 캐나다·뉴질랜드 유통기한·재고 | [상품별 수집 데이터](data/retail_expiry_signals.csv) | [잔여 유통기한 및 할인](output/retail_expiry_review.csv) |
| 뉴질랜드 판매 가격 | [상품별 수집 데이터](data/nz_retail_snapshot.csv) | [행사 가격 비교](output/nz_price_review.csv) |

## 분석 과정

```mermaid
flowchart LR
 A[리테일 데이터 수집] --> B[상품 및 규격 정리]
 B --> C[구매·할인·기한 비교]
 C --> D[재고 리뷰 항목 선정]
```

수집일: 2026-12-22. 원자료에는 판매처 링크와 검색 수집 시점 정보가 포함됩니다.
Target의 공개 구매 표시값은 하한으로 기록하며, 공개되지 않은 재고 수량·판매 실적·유통기한은 추정하지 않습니다.

## 보고서 재생성

```bash
python report.py
python -m unittest discover -s tests
```
