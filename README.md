# APR Global B2B Sales Operations

**해외 B2B 출고 및 재고 운영 전략 | 임소연 (Soyeon Joy Im)**

APR 해외 B2B 영업지원 채용 직무를 위한 개인 프로젝트입니다. 메디큐브의 해외 리테일 확대와 재고 관리 과제를 연결하여, 주문 기한 내 재고 배정과 공급 차질 대응 프로세스를 설계했습니다.

- [전략 보고서 (GitHub Pages)](https://soyeonim.github.io/apr-global-b2b-sales-operations/) — Pages 활성화 후 공개됩니다.
- [HTML 원본](index.html) · [PDF 요약](APR_Global_B2B_Operations_Strategy.pdf)
- [3페이지 전략 요약 PDF](APR_Global_B2B_Operations_Strategy.pdf)
- [공장 및 거점 조율 시나리오: 주문 관리 CSV](output/recovery_orders.csv)
- [시뮬레이션 입력 데이터](data/scenario.json)
- [계산 모델](model.py)

## 기획 배경

APR의 2026년 3분기 해외 매출 비중은 94%, 연결 재고자산은 4,980억 원이며 오프라인 매출 비중은 39.7%입니다. (오프라인에는 B2B 외 채널도 포함됩니다.) 신규 거래처 확장에 필요한 안전재고를 확보하면서, 출고 일정과 수출 관련 자료를 일관되게 관리하는 것이 중요하다고 판단했습니다.

Innomotics에서 주문 진행 중 재고 부족과 납기 지연이 발생했을 때 공장에 일정을 확인하고 주변 대리점과 물량을 조율한 경험을 바탕으로 만들었습니다. Chemist Warehouse에서 경험한 상품·매장 실적 및 판매 저조 재고 검토 관점도 반영했습니다.

## 운영 구조

```mermaid
flowchart LR
 A[Buyer PO] --> B[SKU 및 출고기한 검증]
 B --> C[가용재고 및 입고예정 확인]
 C --> D{기한 내 전량 배정 가능?}
 D -->|예| E[서류 확인]
 D -->|아니오| F[공장 ETA 및 거점 재고 조율]
 F --> E
 E -->|준비 완료| G[출고 확정 및 바이어 안내]
 E -->|누락| H[서류 담당자 확인 및 출고 보류]
 G --> I[납품 이력 및 KPI]
```

## 가상 운영 모델 결과

| 시나리오 | 기한 내 수량 배정률 | 전량 배정 라인 | 미배정 수량 | 추가 조달비용 USD |
|---|---:|---:|---:|---:|
| 기준 운영 | 83.1% | 9/16 | 1,580 | 0 |
| 공장·거점 조율 | 93.8% | 12/16 | 580 | 2,950 |
| 수요 +20%, 정규 입고 +3일 | 59.7% | 5/16 | 4,534 | 2,950 |

모든 주문·재고·기한·비용은 가상입니다. 공개된 실제 제품명을 참조하되 SKU와 거래처명은 자체적으로 설정했습니다. 지표는 출고기한 내 **계획상 배정률**이며 실제 납품 실적 또는 OTIF가 아닙니다. 동일 SKU의 가용 재고를 중복 사용하지 않으며 안전재고를 보호합니다. 서류 보류 주문은 기한 내 배정에서 제외합니다. 늦은 입고로 인한 기한 이후 재배정은 별도 운영 검토 사항입니다.

## 입점 이후 재고 건전성 (Sell-out)
    
공급 부족만 관리하면 거래처별 과잉재고와 장기 미판매를 놓칠 수 있습니다. 별도 가상 리테일 데이터로 28일 판매량, 재고 커버 주수, 품절일, 과잉수량·금액, 잔여 유통기한을 함께 분류합니다.
    
- 동일 PAD-STD 상품: Pharmacy는 7일 품절 이력, Department는 24주 커버. 소유권·계약·포장·배치 적격성 확인 후 이동 또는 발주 조정 검토.
- MASK-75: 소진 예상 112일, 잔여기한 95일 → 판매 촉진 및 배치 검토.
- PAD-CLUB: 무판매는 커버 주수 0이 아니라 계산 불가. 신규 진열·판매 개시 여부 확인.
    
[입력 CSV](data/retail_inventory.csv) · [위험 분석 CSV](output/retail_inventory_risk.csv) · [Python 모델](retail_inventory.py)

8주 커버·180일 입고기한은 가상 운영 기준이며 실제 거래처 조건이 아닙니다. 출고 시뮬레이션과 독립된 가상 리테일 스냅샷입니다. 전 직장 내부 자료나 데이터는 포함하지 않았습니다.
    
## 분석 실행

Python 3.9 이상, 외부 패키지 없이 재현할 수 있습니다.

```bash
python model.py
python retail_inventory.py
python -m unittest discover -s tests -v
```

`output/results.json` 및 시나리오별 주문/재고 CSV가 생성됩니다. 웹 보고서는 제출 시점의 결과를 자체 포함합니다. HTML의 내장 데이터를 갱신할 때는 `python refresh_report.py`를 실행하면 됩니다.

검증: 수량 보존, 가용재고 중복 방지, 서류 보류, 다른 포장 SKU 대체 금지, 지연 공급 제외, 시나리오 결과 비교.

## 공개 자료

- [APR 2026년 3분기 실적](https://apr.teamblog.io/3q26-earnings)
- [2026년 3분기 분기보고서](https://cdn.financialreports.eu/financialreports/media/filings/16177/2026/RNS/16177_rns_2026-11-13_40d1f9a5-bc39-4298-a260-94ab61b33fb6.html)
- [APR 미국 코스트코 입점 발표](https://apr.teamblog.io/medicube-costco-us)
- [해외영업팀 인터뷰](https://apr-blog.com/global-sales-success-factors)
- [글로벌사업지원실 인터뷰](https://apr.teamblog.io/gbsupport)
- [APR 해외 B2B 영업지원 공고](https://apr-careers.com/job_posting/md1KpsXt)
- [Chemist Warehouse NZ Medicube](https://www.chemistwarehouse.co.nz/shop-online/7633/medicube)
- [Farmers NZ Medicube](https://www.farmers.co.nz/brand/medicube?tracking=offers)

본 프로젝트는 독립적인 취업 포트폴리오이며 APR의 공식 자료 또는 내부 시스템이 아닙니다.
