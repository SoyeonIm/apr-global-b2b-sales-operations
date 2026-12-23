# 메디큐브 해외 리테일 상품 분석
### Global B2B Sales Operations · Retail Data Analysis

임소연 | Soyeon Im · 2026.12

**[온라인 포트폴리오 보고서 바로가기](https://soyeonim.github.io/apr-global-b2b-sales-operations/)**

## 프로젝트 개요

해외 유통망이 확대될수록 판매처마다 다른 상품코드, 포장 규격, 유통기한 및 주문 단위를 일관되게 관리하는 것이 중요합니다.

메디큐브의 미국·캐나다·뉴질랜드 리테일 상품 정보를 바탕으로 상품별 데이터를 구축했습니다. 단순한 시장조사에 그치지 않고, 재고 검토와 B2B 주문·출고 관리에 필요한 정보를 정제하고 대사하는 과정을 구현했습니다.

| 분석 범위 | 데이터 | 주요 검토 항목 |
| --- | --- | --- |
| 🇨🇦 Canada · Kbeauty Canada | 5개 SKU | 잔여 유통기한, 할인율, 판매 상태 |
| 🇺🇸 US · Target | 10개 SKU, Bundle 1종 | UPC·TCIN·DPCI, 구성품 가격 및 수량 |
| 🇳🇿 New Zealand · Kiss and Makeup, Mighty Ape | 비교 식별번호 3건 | 국가 간 상품 식별번호·규격 대사 |

## 분석 프로세스

```mermaid
flowchart TD
    A["해외 리테일 상품 정보 수집"] --> B["CSV 데이터셋 구축<br/>상품코드 · 가격 · 규격 · 유통기한"]
    B --> C["Python / pandas<br/>정제 · 표준화 · 계산"]
    C --> D["유통기한 및 판매 상태 분석"]
    C --> E["SQL / SQLite<br/>상품코드 대사 · Bundle 전개"]
    D --> F["데이터 검증<br/>예외 분류 · 14개 테스트"]
    E --> F
    F --> G["분석 결과 보고서<br/>HTML / CSS · GitHub Pages"]
    classDef primary fill:#e8f0f4,stroke:#42647a,color:#17394e
    class A,B,C,F,G primary
```

### 주요 수행 내용

- **데이터 구축:** 리테일러별 상품명, SKU 식별번호, 규격, 가격, 판매 상태와 원본 상품 URL을 기록했습니다.
- **데이터 정제 및 계산:** 기준일별 잔여 유통기한과 할인율을 산출하고, 규격 표기를 표준화했습니다. 통화별 가격 계산은 Decimal을 사용했습니다.
- **상품 마스터 대사:** GTIN 체크디지트와 상품코드 중복 여부를 검증하고, SQL JOIN으로 국가 간 식별번호 및 규격 일치 여부를 비교했습니다.
- **Bundle 분석:** 세트의 구성품을 TCIN으로 연결하고, 구성품 단위 수량 전개와 단품 주문의 중복 집계 방지 로직을 구현했습니다.
- **보고서 제작:** 검증 결과와 상품 이미지를 함께 보여주는 반응형 보고서를 구성하고 GitHub Pages에 배포했습니다.

## 주요 분석 결과

### 1. 유통기한 및 판매 상태

캐나다 Clearance 상품 4종 중 3종은 유통기한이 258~288일 남아 있으면서 동일하게 30% 할인된 상태였습니다. 잔여 기간이 150일인 두 상품은 서로 다른 판매 상태로 표시되었습니다.

| 상품 | 잔여 유통기한 | 판매 상태 | 추가 검토 항목 |
| --- | ---: | --- | --- |
| Retinol Boosting Serum | 150일 | Clearance · 30% | Lot별 판매 속도 및 소진 여부 |
| Hyaluronic Multi Peptide Serum | 150일 | Sold out | 다음 입고 일정 및 예정 Lot |
| Zero Pore One Day Serum | 258일 | Clearance · 30% | 행사 여부 및 판매 속도 |
| One Day Exosome Shot 2000 | 282일 | Clearance · 30% | 행사 여부 및 판매 속도 |
| One Day Exosome Shot 7500 | 288일 | Clearance · 30% | 행사 여부 및 판매 속도 |

할인율이나 잔여 유통기한만으로 재고 문제를 판단하지 않고, 판매 상태에 따라 확인 기준을 구분했습니다.

### 2. Bundle 및 상품코드 관리

Target의 PDRN Value Bundle은 4개 구성품으로 이루어져 있으며, 단품 합계 USD 81.96 대비 Bundle 가격은 USD 77.86으로 5% 낮았습니다.

```mermaid
flowchart TD
    A["PDRN Value Bundle · 1개<br/>TCIN 1014391691 · USD 77.86"]
    A --> B["Milky Toner × 1"]
    A --> C["Peptide Serum × 1"]
    A --> D["Peptide Eye Cream × 1"]
    A --> E["Whip Cleanser × 1"]
```

Bundle 주문을 구성품 단위로 전개하면 개별 출고량과 대사할 수 있으며, 동일 상품의 단품 주문과 합산하는 과정에서 중복 집계를 방지할 수 있습니다.

미국 Target 상품 10종과 NZ 비교 표본을 대사한 결과는 다음과 같습니다.

| 대사 결과 | 건수 | 판단 기준 |
| --- | ---: | --- |
| 규격 일치 | 2 | 식별번호 및 표준화 규격 일치 |
| 보류 | 1 | Wrapping Mask의 NZ 규격 필드 공란 |
| 비교 표본 없음 | 7 | 수집한 NZ 데이터 내 해당 식별번호 없음 |

Zero Pore Pad는 식별번호와 규격이 일치하더라도 해외 소재 상품으로 표시되어 있어 현지 재고와 구분했습니다.

## 해외영업지원 업무와의 연결

| 업무 영역 | 분석을 통해 구현한 내용 |
| --- | --- |
| 재고 관리 | 유통기한·할인·판매 상태에 따른 검토 대상 분류 |
| 주문·출고 관리 | Bundle 구성품 전개 및 주문 수량 집계 기준 |
| 상품 마스터 관리 | 국가별 식별번호·규격 대사 및 예외 분리 |
| 업무 보고 | 원자료부터 분석 결과까지 추적 가능한 보고서 작성 |

## 기술 및 저장소 구성

**Python · pandas · SQL (SQLite) · HTML/CSS · unittest · GitHub Pages**

| 파일 / 경로 | 역할 |
| --- | --- |
| [data/](data/) | 리테일 상품 원자료 및 출처 |
| [analytics.py](analytics.py) | 데이터 정규화, 식별번호 검증, Bundle 계산 |
| [reconcile.sql](reconcile.sql) · [audit.sql](audit.sql) | 상품코드 JOIN 및 예외 분류 |
| [report.py](report.py) | 지표 계산 및 보고서 생성 |
| [output/](output/) | 정제된 결과 데이터와 대사 로그 |
| [tests/](tests/) | 날짜·가격·규격·코드·이미지 검증 |
| [index.html](index.html) | 최종 분석 보고서 |

<details>
<summary>로컬 실행 및 검증</summary>

```bash
pip install -r requirements.txt
python report.py
python -m unittest discover -s tests -p test_public_review.py
```

분석 기준일: 2026.12.22. 공개 리테일 상품 페이지 기준이며 실제 내부 재고 수량, 원가 및 인허가 자료는 포함하지 않았습니다.

</details>
