# 메디큐브 해외 거래처 상품·재고 리뷰

임소연 (Soyeon Im) | 2026년 12월

**[포트폴리오 보고서 보기](https://soyeonim.github.io/apr-global-b2b-sales-operations/)**

Chemist Warehouse의 매장별 판매·재고 분석 및 매니저 미팅 자료 경험을 바탕으로 메디큐브의 해외 리테일 상품 정보를 정리한 프로젝트입니다. 실제 공개 판매처의 구매 표시, 재고 상태, 유통기한, 상품 식별번호, Bundle 구성과 프로모션 정보를 검토했습니다. 18개 상품의 실제 판매 페이지 이미지와 분석 결과를 한 페이지에 통합했습니다.

## 분석 흐름

```mermaid
flowchart LR
 A[리테일 데이터 수집] --> B[pandas 데이터 정리]
 B --> C[SQL 상품코드 및 Bundle 대사]
 C --> D[판매·재고 리뷰]
 D --> E[보고서 시각화]
```

- Python / pandas: 상품별 수집값 정리와 데이터 검증
- SQLite SQL: 미국·뉴질랜드 판매처 상품 식별번호 매칭, Target Bundle 구성 SKU 및 단품 가격 검증
- JavaScript: 보고서 상품 검색, 상품군 필터 및 표 정렬
- HTML/CSS: 화면 크기에 맞춘 보고서

수집일은 2026-12-22이며, 실제 상품 출처는 보고서 내 상품명 또는 가격에 연결했습니다. 수집된 공개 데이터 및 분석용 원자료는 이 저장소의 `data/`에 보관되어 있습니다.

## 재현

```bash
pip install -r requirements.txt
python report.py
python -m unittest discover -s tests
```
