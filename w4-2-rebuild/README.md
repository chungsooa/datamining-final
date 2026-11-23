# W4-2 재구성본 — 무엇을 고쳤고 왜 고쳤나

원본: `Insecticide_Ingredient_Combinations_Classroom_screened_extended_final.xlsx` (`Lookup results` 시트, 37개 성분)
이전 작업: `claude_0928.zip` (`make_plots.py` + 그림 3장)

실행: `python build_figures.py` → `figures/` 에 그림 5장과 감사 CSV 5개 생성

---

## 한 줄 요약

**"데이터가 없다"가 아니라 "코드가 데이터를 잘못 세고 있었다."**
파싱 버그 하나가 무수치 기록을 통째로 삼켰고, 그 위에서 최솟값만 골라내며 3A4 라벨 3종을 버리고, 서로 다른 검사의 수치를 한 색 눈금에 얹었다.

---

## 고친 것 6가지

### F1 — "가장 강한 값" 고르기 그만
`best = min(value of Active records only)` → 한 칸의 측정값이 최대 **2.5배** 벌어지는데 가장 유리한 숫자 하나만 남겼다. 행 순서까지 그 고른 값으로 정렬했다.

**수정:** 모든 측정값을 범위로. `fig3` 한 칸 = 최솟값~최댓값 + `n`.

### F2 — AChE를 한 칸으로 묻지 않기
AChE는 **44건 전부 Inactive, 수치 0개**. 데이터 공백이 아니라 **완전한 음성**이다. 이전 그림은 이것을 6칸 중 회색 한 칸으로 처리했다.

과제가 걸린 AChE 게이트는 이 데이터로 통과도 불가능하고, 통과 불가 판정도 불가능하다. 그래서 별도 그림(`fig4`)으로 뺐다.

### F3 — 버려지던 8개 기록
`CYP3A4`가 세 가지 이름으로 등장했다:
- `CYP3 Subfamily A Member 4 (CYP3A4)`
- `qHTS Assay for Inhibitors and Substrates of Cytochrome P450 3A4`
- `qHTS Assay for Activators of Cytochrome P450 3A4`

6타깃 필터가 앞의 두 개를 통째로 버렸고, `CYP3A7`도 함께 날아갔다. 별칭 매핑으로 합치고 `CYP3A7`을 살렸다.

### F4 — 모순 5건 드러내기
`outcome = Inactive`인데 **수치가 붙어 있는** 기록 5건. 전부 `AID 1671201`(CYP3A4)에서 나왔고, 같은 검사가 다른 물질에는 Active로 판정한다.

| 물질 | 붙어 있는 수치 |
|---|---|
| Deltamethrin | 5.2, 8.0 µM |
| Permethrin | 11.2, 17.8 µM |
| Etofenprox | 35.6 µM |

이전 코드는 숫자를 쓰고 라벨은 무시했다. `fig5`에 별도로 노출.

### F5 — 커버리지 갭을 본편으로
| 단계 | 개수 |
|---|---|
| 워크북의 성분 행 | 37 |
| PubChem CID 확인 | 17 |
| 검사 기록 1건 이상 | 11 |
| **수치 1개 이상** | **11** |

20개는 CID조차 확인되지 않고(`ID?`), 6개는 확인되었으나 기록이 0건이다.
Imiprothrin, Zeta-Cypermethrin, Lambda-cyhalothrin, Pyrethrins, Transfluthrin, Calcium dodecylbenzenesulfonate.

**PBO(Piperonyl butoxide)는 20개 쪽에 들어 있다.** 과제 후보가 전부 "피레스로이드 + PBO"인데, PBO 쪽 데이터가 없다.

### F6 — 검사끼리 숫자를 비교하지 않기
CYP2C9 검사와 CYP3A4 검사의 AC50은 같은 숫자가 아니다. 이전 그림은 전 타깃을 하나의 색 눈금(`vmin=4.5, vmax=6.0`)에 얹어 비교 가능해 보이게 했다.

**수정:** 타깃별 축 분리(`fig3`), 색 농도도 타깃별 정규화(`fig2`).

---

## 파싱 버그 (가장 큰 것)

워크북의 무수치 필드가 이 문장이다:

```
No numerical IC50 reported or available; do not use for potency comparison
```

**이 문장 안에 세미콜론이 있다.** 셀을 `;`로 나누면 수치 없는 기록이 통째로 잘려 나간다. 그리고 수치 없는 기록이야말로 가장 꼭 필요한 기록이다(그게 AChE 44건 전부다).

이전 코드의 `parse()`:
```python
for rec in str(cell).split(';'):     # ← 여기서 잘림
    p = [x.strip() for x in rec.split('|')]
    if len(p) < 4: continue          # ← 조용히 버려짐
```

**수정:** 끝에 `AID <숫자>`가 붙는다는 점을 이용해 정규식으로 레코드를 찾는다. 구분자 분할을 안 쓴다.

```python
RECORD_RE = re.compile(
    r"(?P<target>[^;|]+?)\s*\|\s*(?P<outcome>[^;|]+?)\s*\|\s*"
    r"(?P<value>[^|]*?)\s*\|\s*(?:AID\s*(?P<aid>\d+))"
)
```

---

## 생성물

### 그림
| 파일 | 내용 |
|---|---|
| `fig1_coverage_funnel.png` | F5. 37 → 17 → 11 → 11 |
| `fig2_evidence_matrix.png` | F1. 성분×타깃, 4가지 상태를 색으로 구분 |
| `fig3_ranges_by_target.png` | F1/F6. 타깃별 축, 값은 범위로, `n` 명시 |
| `fig4_ache_reality.png` | F2. AChE 44건 전부 Inactive |
| `fig5_contradictions.png` | F4. Inactive인데 수치가 붙은 5건 |

### 감사 CSV
| 파일 | 내용 |
|---|---|
| `audit_coverage.csv` | 성분별 커버리지 상태 |
| `audit_all_records.csv` | 파싱된 전체 레코드 |
| `audit_contradictions.csv` | F4 모순 5건 |
| `audit_merged_aliases.csv` | F3 별칭 합쳐서 되살린 기록 |
| `audit_dropped_by_old_filter.csv` | 이전 6타깃 필터가 버린 것 |
| `audit_cells.csv` | 성분×타깃 집계 |

---

## 아직 못 한 것 (정직하게)

1. **워크북 자체의 인코딩 손상.** `?-퍼민트-일`, `α-Dodecyl-?-hydroxy-...` 처럼 `?`로 깨진 이름이 원본에 있다. 내 분석은 이 이름을 그대로 통과시켰으므로, 성분 동일성 판정에는 원본 확인이 필요하다.

2. **PBO 데이터 부재는 해결하지 못했다.** 과제 후보가 PBO 조합인데 PBO에 PubChem CID조차 없다. 코드 고쳐도 없는 데이터는 안 나온다. 이건 코드가 아니라 수집 문제다.

3. **Inactive 수치 5건의 진위를 판단하지 않았다.** 어느 쪽이 틀린 것인지(라벨인지 수치인지)는 원본 AID 1671201 레코드 확인이 필요하다. 나는 그 사실을 드러내는 데서 멈췄다.

4. **통계적 유의성은 계산하지 않았다.** 이건 증거 상태 매트릭스라 애초에 가설검정이 아니다. W4-2 덱이 이걸 명시한다.

---

## 참고: claude_0928.zip 은 이 작업과 무관

`claude_0928.zip`의 `make_plots.py`는 다른 데이터셋(성분×타깟 potency CSV, `best_per_compound_target.csv`)용이다. 위 분석 대상이 아니다.
