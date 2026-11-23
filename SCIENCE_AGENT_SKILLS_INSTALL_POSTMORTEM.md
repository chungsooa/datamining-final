# scientific-agent-skills 설치/인식 문제 회고

작성일: 2026-09-09

## 현상

`k-dense-ai/scientific-agent-skills` 저장소를 `C:\Users\DS\data-mining\scientific-agent-skills`에 내려받았지만 Codex가 그 안의 스킬을 자동으로 인식하지 못했다.

## 확인된 사실

- 저장소와 `skills` 하위 디렉터리는 정상적으로 존재했다.
- 각 스킬의 `SKILL.md` 파일도 저장소 내부에 있었다.
- Codex의 기본 스킬 경로는 `C:\Users\DS\.codex\skills`이며, 저장소의 `data-mining` 하위 경로는 기본 검색 경로가 아니다.
- 저장소의 플러그인 메타데이터는 루트의 `plugin.json`에 있었다.
- Codex 플러그인 표준 위치인 `.codex-plugin\plugin.json`은 저장소에 없었다.

## 근본 원인

저장소를 프로젝트 폴더 안에 복제한 것과 Codex에 스킬을 설치하는 것은 별개의 작업이다. 저장소가 존재한다는 사실만으로는 그 안의 `skills` 디렉터리가 Codex의 전역 스킬 레지스트리에 등록되지 않는다. 또한 루트 `plugin.json`만으로는 자동 플러그인 탐색이 보장되지 않는다.

## 당시 작업상의 문제

1. 설치 전에 Codex가 실제로 검색하는 경로를 확인하지 않았다.
2. GitHub 저장소 전체를 내려받는 방식과 Codex 스킬 설치 방식을 구분하지 않았다.
3. 설치 후 `C:\Users\DS\.codex\skills\<skill>\SKILL.md` 존재 여부로 검증하지 않았다.
4. 네트워크 다운로드가 지연된 상태에서 설치 완료 여부를 명확히 확인하지 못했다.

## 재발 방지 절차

1. 먼저 `C:\Users\DS\.codex\skills`에 대상 스킬 디렉터리가 있는지 확인한다.
2. GitHub 저장소를 별도 작업 폴더에 복제하는 경우, 실제 사용할 스킬을 `C:\Users\DS\.codex\skills`로 설치하거나 공식 플러그인 설치 절차를 사용한다.
3. 설치 후 다음 조건을 확인한다.

   `C:\Users\DS\.codex\skills\<skill-name>\SKILL.md`

4. Codex를 재시작한 뒤 새 대화에서 스킬이 목록에 나타나는지 확인한다.
5. 프로젝트 로컬 폴더에만 있는 스킬은 “저장소에 있음”으로 기록하고 “Codex에 설치됨”으로 보고하지 않는다.

## 현재 상태

저장소는 다음 위치에 보존되어 있다.

`C:\Users\DS\data-mining\scientific-agent-skills`

현재 확인된 것은 저장소 파일의 존재이며, Codex 전역 스킬 경로에 등록된 상태와는 다르다.
