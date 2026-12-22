# 메디큐브 해외 리테일 상품 분석

임소연 (Soyeon Im) | 2026.12.22

**[포트폴리오 보고서 보기](https://soyeonim.github.io/apr-global-b2b-sales-operations/)**

해외 리테일러의 공개 상품 데이터를 수집하고 Python 및 SQL로 정리했습니다. 두 가지 사례를 중심으로 재고·출고 관리 시 확인할 지점을 정리했습니다.

- 캐나다: 상품 5종의 잔여 유통기한 및 판매 상태 비교
- 미국·NZ: Target Bundle 구성품 4개 가격·수량 검증 및 US–NZ 식별번호 대사 3건 (규격 일치 2건, 보류 1건)

캐나다 Clearance 표시 4종 중 3종은 잔여 258~288일입니다. 할인율과 잔여일을 함께 비교하고 Sold out은 별도로 분류했습니다. Bundle은 단품 주문과 구성품의 중복 집계 방지에 초점을 맞췄습니다.

## 분석 과정

데이터 수집 → Python 정제·계산 → SQL 상품코드 대사 → 재고·출고 관점 분석

데이터 출처는 보고서 상품명에 연결했습니다. 상세 원자료, 검증 로직과 예외 로그는 재현할 수 있도록 저장소에 보관했습니다.

## 재현

```bash
pip install -r requirements.txt
python report.py
python -m unittest discover -s tests -p test_public_review.py
```
