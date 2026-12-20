# Codex 작업 분담 (실행되지 않음)

> **이 분담은 쓰이지 않았습니다.** 2026-12-17 에 허용 호스트 목록이 넓어져서
> 아래 네 가지(CPIC/PharmGKB, PubChem BioAssay, AOP-Wiki, Reactome)를 같은
> 클라우드 환경에서 직접 수집했습니다 — `experiment/query_cpic_v1.py`,
> `query_pubchem_bioassay_v1.py`, `query_aopwiki_v1.py`, `query_reactome_v1.py`
> (커밋 `9886f0b`). `data/` 의 어떤 표도 이 프롬프트에서 나오지 않았습니다.
> 아래는 네트워크가 막혀 있던 동안 세웠던 계획의 기록으로 남겨 둡니다.
> (Codex 가 이 프로젝트에서 아무것도 하지 않았다는 뜻은 아닙니다. 2026-11-23
> 커밋의 수업 실습 수집 스크립트는 Codex 로 작성했다고 프로젝트 작성자가 진술합니다.
> 다만 그 사실은 `git log` 로는 확인되지 않습니다.)


이 프로젝트의 클라우드 환경은 `www.ebi.ac.uk`, `files.rcsb.org`, `huggingface.co` 외의
외부 호스트가 프록시에서 403으로 막혀 있다. 그래서 데이터베이스 수집을 두 쪽으로 나눈다.

| 담당 | 호스트 | 작업 |
|---|---|---|
| Claude (클라우드) | www.ebi.ac.uk | Open Targets, ChEMBL, GWAS Catalog, Europe PMC, UniProt, Reactome(EBI Search), IntAct + 전체 분석·시각화·skill·보고서 |
| Codex (로컬 PC) | 제한 없음 | PubChem, CPIC/PharmGKB, AOP-Wiki, CTD, KEGG, Reactome 본 사이트 |

## 실행 방법

로컬 PC에서 레포를 clone 한 뒤, 레포 루트에서 Codex CLI를 띄우고
아래 프롬프트 파일의 내용을 **그대로** 붙여넣는다. 한 번에 하나씩, 순서대로.

```
cd <레포 경로>
codex
```

프롬프트 순서:

1. `01_cpic_pharmgkb.md` — 약물유전체: CYP 유전형 × 향정신성의약품 (개인별 부작용 차이)
2. `02_pubchem_bioassay.md` — 피레스로이드 5종 + PBO의 생물검정(assay) 기록
3. `03_aopwiki_neurotoxicity.md` — 신경독성 유해결과경로(AOP)
4. `04_reactome_kegg_enrichment.md` — Reactome 과대표현 분석 + KEGG 경로 보강

네 개를 동시에 돌려도 되지만, 서로 다른 파일만 건드리므로 **순서대로 하나씩** 돌리는 쪽이
커밋이 깔끔합니다. 급하면 1번과 4번을 먼저 하세요. 배점에 직결됩니다.

CTD 는 이미 레포에 충분히 들어와 있어서(`ctd_incb_hits_v4.csv` 102행, `ctd_chemical_first_v4.csv` 14,234행)
Codex 작업에서 뺐습니다.

각 작업이 끝나면 생성된 파일을 커밋해서 push 하면 된다. Claude 쪽에서 이어받아 분석한다.

## 공통 규칙 (모든 프롬프트에 반복해서 들어가 있음)

- 출력은 `data/` 에, 스크립트와 로그는 `experiment/` 에 저장한다.
- 표준 라이브러리만 쓴다 (`urllib`, `csv`, `json`). pandas/requests 설치 금지.
- CSV 는 `utf-8-sig` 로 쓴다 (엑셀 호환).
- 요청 사이에 1초 이상 간격을 둔다.
- 값을 지어내지 않는다. 못 찾으면 빈 칸으로 두고 실패 사유를 로그에 남긴다.
- 스크립트 끝에 자체 검증(행 수, 필수 칼럼 결측, 식별자 형식)을 넣고 결과를 로그에 표로 남긴다.
- 조회 날짜와 DB 버전을 로그에 적는다.
