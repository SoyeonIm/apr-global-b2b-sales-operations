# 메디큐브 해외 Retail SKU 분석

임소연 (Soyeon Im) | 2026년 12월

**[포트폴리오 보고서 보기](https://soyeonim.github.io/apr-global-b2b-sales-operations/)**

미국·캐나다·뉴질랜드 6개 리테일러의 공개 상품 데이터를 수집해 판매 신호, 유통기한, 상품 식별번호, Bundle 구성과 프로모션을 비교했습니다. 판매 단위와 가격을 정규화하고 SQL JOIN을 통해 식별번호 및 규격을 대사한 결과를 한 페이지에 통합했습니다.

## 분석 흐름

```mermaid
flowchart LR
 A[리테일 데이터 수집] --> B[pandas 데이터 정리]
 B --> C[SQL 식별번호·규격 및 Bundle 대사]
 C --> D[판매·재고 리뷰]
 D --> E[보고서 시각화]
```

- Python / pandas: 상품별 수집값 정리와 데이터 검증
- SQLite SQL: 미국·뉴질랜드 판매처 상품 식별번호 매칭 및 LEFT JOIN 예외 로그, Target Bundle 구성 SKU 및 단품 가격 검증. 구성 SKU별 주문수량 전개 및 완전 구성 가능 수량 계산 함수
- JavaScript: 보고서 상품 검색, 상품군 필터 및 표 정렬
- HTML/CSS: 화면 크기에 맞춘 보고서

수집일은 2026-12-22이며, 실제 상품 출처는 보고서 내 상품명 또는 가격에 연결했습니다. 수집된 공개 데이터 및 분석용 원자료는 이 저장소의 `data/`에 보관되어 있습니다.

가격 QA: 실제 판매처 표시가는 그대로 보존하고, 계산값은 Decimal ROUND_HALF_UP을 적용합니다. Farmers의 주문 총액을 먼저 반올림한 뒤 개당 평균을 계산합니다.

## 재현

```bash
pip install -r requirements.txt
python report.py
python -m unittest discover -s tests
```
