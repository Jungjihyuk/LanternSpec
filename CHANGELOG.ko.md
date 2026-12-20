# 바뀐 점

[English](https://github.com/Jungjihyuk/LanternSpec/blob/main/CHANGELOG.md) · **한국어**

이 프로젝트의 바뀐 점을 버전마다 적는다.
형식은 [Keep a Changelog](https://keepachangelog.com/ko/1.1.0/), 버전은 [유의적 버전](https://semver.org/lang/ko/)을 따른다.

## [Unreleased]

## [0.6.5] - 2026-12-20

업그레이드: `uv tool upgrade lanternspec` → 프로젝트마다 `lantern upgrade` (`/l-init` · `/l-design` · `/l-build` 스킬, 설계 · 시스템 구조 양식, Obsidian 설정을 갱신하고 다이어그램 양식을 더한다). Obsidian에서 그림을 고치려면 `lantern obsidian plugins`를 한 번 더 실행해 Excalidraw를 받는다

### 추가
- **복잡한 로직을 그리는 다이어그램** — 갈래가 많은 판단 · 얽힌 구조 · 설명이 필요한 개념을 늘 같은 틀의 Excalidraw 그림으로 남긴다. 그림에는 짧은 말만, 정확한 조건은 표에 적고 둘을 `D1` 같은 번호로 잇는다. 작업하는 동안은 `설계.md`에 두고, 끝난 뒤에도 코드가 그대로 움직이면 `3. 현재 상태/다이어그램/`에 남긴다
- **`lantern diagram new|show|set|add|connect|remove|render|keep`** — 그림을 만들고 고친다. 상자의 자리는 명령이 잡고, 사람이 옮겨 둔 배치는 다시 섞지 않는다. 문서와 GitHub에서 보이는 `.svg`도 함께 만든다
- **`/l-design` · `/l-build`가 다이어그램을 챙긴다** — 설계할 때 갈래가 셋 이상인 로직을 그림으로 그리고, 작업을 끝낼 때 현재 상태에 남길지 확인한다
- **사람이 고친 그림 따라가기** — Excalidraw에서 그림을 고치면 `lantern close`가 `.svg`를 다시 만들고, 그림과 표의 번호가 다르면 알린다
- **비거나 깨진 그림 알림** — 그림 파일이 비거나 깨지면 `lantern check` · `lantern close` · git hook이 알리고, git에 온전한 그림이 있으면 되살리는 명령을 보여 준다. `lantern close`는 그런 그림을 커밋하지 않고, 그런 그림이 든 작업은 보관하지 않는다

### 바뀜
- **권장 Obsidian 플러그인에 Excalidraw 추가** — `/l-init`의 플러그인 질문과 `lantern obsidian plugins`가 Excalidraw도 받는다. 그림을 Obsidian에서 바로 열어 고칠 수 있다
- **Obsidian 파일 목록에 `.excalidraw` · `.dbml`도 보인다** — Obsidian이 직접 열지 못하는 파일도 목록에 나온다. 이 설정을 직접 꺼 두었으면 그대로 둔다

## [0.6.4] - 2026-12-19

업그레이드: `uv tool upgrade lanternspec` → 프로젝트마다 `lantern upgrade` (`/l-report` 스킬과 Obsidian 타임라인 플러그인을 갱신한다. 그 뒤 `lantern report`를 한 번 실행하면 HTML 파일이 생긴다)

### 추가
- **Obsidian 없이 보는 칸반 · 타임라인** — `lantern report`가 `.lantern/kanban.html`과 `.lantern/timeline.html`도 만든다. 브라우저나 AI 앱의 브라우저 창에서 열면 Obsidian과 같은 화면이 나온다. 작업이 바뀔 때마다 다시 만들어지므로 새로고침하면 되고, git에는 올라가지 않는다. 보기 전용이라 일정을 끌어서 바꾸는 것은 Obsidian에서 한다
- **`/l-report`가 화면을 열어 준다** — 칸반이나 타임라인을 보고 싶다고 하면 AI가 그 파일을 대화가 열려 있는 앱의 브라우저 창에, 없으면 기본 브라우저에 연다
- **Orca · T3 Code · Herdr를 이름만으로 등록** — `lantern integrations add orca`(또는 `t3code` · `herdr`)처럼 이름만 쓰면 호출과 기다린 시간이 기록된다. 등록하지 않은 채 이 도구 안에서 세션을 시작하면 AI가 등록할지 한 번 묻는다. Orca의 여러 건 알림과 Herdr 터미널판의 메시지는 알아보지 못해, 그 앞의 대기는 사람을 기다린 시간으로 센다

### 고침
- **AI가 일한 시간이 0분이나 너무 짧게 나오던 문제** — 첫 할 일 시작 전에 열렸거나 마지막 할 일 완료 뒤에 끝난 턴이 `lantern eval`의 다른 도구와 함께 쓴 효과 비교와 AI 회고에서 통째로 빠졌다. 이제 작업 시간과 겹치는 만큼 센다. `lantern eval`은 지난 작업도 남은 기록으로 다시 계산하지만, 이미 적힌 AI 회고의 줄은 바뀌지 않는다
- **AI 회고에 작업을 마무리하는 턴이 빠지던 문제** — 아직 끝나지 않은 그 턴의 호출 · 실패 · 시간도 함께 센다
- **타임라인의 접기 표시가 보이지 않던 문제** — 작업 이름 앞의 ▸ ▾가 다시 보인다

## [0.6.3] - 2026-12-11

업그레이드: `uv tool upgrade lanternspec` → 프로젝트마다 `lantern upgrade` (`/l-build` 스킬, hook, Obsidian 칸반 플러그인을 갱신한다)

### 추가
- **외부 시스템과의 작업 기록** — AI가 외부 시스템(예: Hide)과 함께 일하면 실행 기록에 시스템별 호출 · 실패 · 호출 시간, 그 시스템이 연 턴과 그 앞에서 기다린 시간, 세션 · 할 일이 그 시스템 아래에서 돌았는지가 남는다
- **`lantern integrations list|add|remove`** — 외부 시스템을 등록하고 뺀다. 알려진 시스템(지금은 `hide`)은 이름만 쓰면 되고 `lantern.yaml`의 `integrations:`에 이름만 남는다. 다른 시스템은 `--command` · `--tool` · `--prompt` · `--env`로 알아보는 법을 적는다
- **등록 질문** — 등록하지 않은 알려진 시스템 안에서 세션이 시작되면 AI가 등록할지 한 번 묻는다
- **AI 회고의 외부 연동 줄** — 작업을 마무리하면 그 작업이 쓴 외부 시스템마다 호출 · 실패 · 호출 시간 · 기다린 시간 · AI가 일한 시간 · 전체 시간을 한 줄로 남긴다. 외부 시스템 때문에 막힌 일은 `lantern retro note … --integration <시스템>`으로 적는다
- **`lantern eval`의 외부 연동 절** — 외부 시스템과 함께 한 작업 · LanternSpec만으로 한 작업 · 기록이 없어 알 수 없는 작업을 나눠 걸린 시간 · AI가 일한 시간 · 외부 대기 · 사람 대기 · 실패 · 첫 시도 통과율 · 리뷰 회차를 비교하고, 시스템별 합계도 보여 준다
- **worktree hook 경고** — worktree에 AI 도구의 hook 설정이 없으면(git이 추적하지 않으면) 그 checkout의 에이전트가 기록되지 않는다고 `lantern doctor`와 `lantern integrations add`가 알린다

### 바뀜
- **실행 기록을 메인 checkout 한 곳에** — worktree에서 일한 에이전트의 기록도 메인 checkout의 `.lantern/runs.jsonl`에 쌓인다. 줄마다 어느 checkout에서 썼는지 적히고, worktree를 지워도 기록이 남는다

### 고침
- **칸반 작업 카드를 누르면 머리만 보이던 문제** — 0.6.2에서 설계 승인 날짜가 있는 작업의 창이 진행 현황 · 다음 단계 · 할 일 표 없이 멈췄다. 이제 다시 다 보인다

## [0.6.2] - 2026-12-08

업그레이드: `uv tool upgrade lanternspec` → 프로젝트마다 `lantern upgrade` (Obsidian 칸반 플러그인을 갱신한다. 그 뒤 `lantern report`를 한 번 실행하면 새 문구가 들어간다)

### 추가
- **칸반 완료 열의 기간 묶음** — 끝난 작업을 끝난 지 오래될수록 큰 단위로 묶는다. 지난 7일은 일, 한 달까지는 주, 세 달까지는 월, 1년까지는 분기, 그 전은 년. 줄을 누르면 한 단계 작은 단위로 펼쳐지고, 펼친 단계는 트리 선으로 이어진다
- **완료 열 단위 고르기** — 완료 열 위의 `자동 · 일 · 주 · 월 · 분기 · 년` 중 하나를 고르면 그 단위로만 묶어 보인다. 고른 단위는 볼트마다 기억된다

### 바뀜
- **"2주 전 작업 N개" 줄 대신 기간 묶음** — 오래된 작업도 기간 줄로 보인다. 완료 열 머리의 숫자는 끝난 작업 전체 개수다

### 고침
- **0.6.1로 업그레이드한 뒤 칸반이 JSON 그대로 보이던 문제** — 보고서를 다시 만들기 전에는 새 플러그인이 쓸 문구가 없어서 칸반을 그리지 못했다. 이제 문구가 없으면 기본값으로 그린다
- **펼쳐진 날짜를 닫으면 다른 날짜가 펼쳐지던 문제** — 한 날짜를 닫아도 다른 날짜는 그대로다

## [0.6.1] - 2026-12-08

업그레이드: `uv tool upgrade lanternspec` → 프로젝트마다 `lantern upgrade` (`/l-build` · `/l-finish` 스킬, Obsidian 칸반 · 타임라인 플러그인, 문서 스타일을 갱신한다)

### 추가
- **타임라인의 이전 작업 접기** — 보이는 기간보다 앞에서 끝난 작업은 맨 위 "이전 작업 N개 ▸" 한 줄로 접히고, 누르면 펼쳐진다. 스크롤이 멈추면 다시 계산해서, 앞 날짜로 가면 그때 작업이 다시 보인다

### 바뀜
- **칸반 완료 열이 4줄로** — 처음에는 완료 작업을 4개까지만 보인다. 하루에 4개를 넘게 끝낸 날은 4개만 보이고 "N개 더 ▸"를 누르면 다 펼쳐지며, 그 이전 날은 날짜 · 개수 · 작업 시간 한 줄로 접힌다
- **부채 현황에서 0이 아닌 칸 강조** — 열린 부채 수가 굵게 표시되고, Obsidian에서는 표 머리줄에 색이 들고 0이 아닌 칸이 강조된다. 열린 부채 카드 표의 종류 칸에 아이콘이 붙는다

### 고침
- **작업을 마무리한 뒤 문서가 커밋되지 않고 남던 문제** — `/l-build`와 `/l-finish`가 작업을 보관한 뒤 문서를 커밋하지 않아서, `lantern upgrade --apply`가 "커밋하지 않은 변경이 있다"며 멈췄다. 이제 마무리 끝에 `lantern close … --commit`이 보관 폴더로 옮긴 작업, 원래 자리에서 지워진 파일, 상태 폴더로 옮겨진 아이디어 카드, 이 작업을 링크하는 문서(현재 상태 · 부채 카드)를 함께 커밋한다 (`docs: W-012 보관 [W-012]`). 문서가 따로 된 브랜치(`docs-local`)에 있어도 같다

## [0.6.0] - 2026-12-06

**옮기는 법:** docs를 커밋해 둔 뒤 `lantern upgrade --apply` — 아이디어 카드가 상태 폴더로 옮겨지고(커밋 하나), `작업됨`이 `작업 중`으로 바뀌며, 작업이 이미 끝난 아이디어는 `완료`가 된다. 외부에서 `1. 아이디어/IDEA-…` 경로로 건 링크는 docs 밖이라 고쳐지지 않는다.

업그레이드: `uv tool upgrade lanternspec` → 프로젝트마다 `lantern upgrade --apply` (아이디어 카드를 상태 폴더로 옮기고, Obsidian 칸반 플러그인과 `/l-idea` · `/l-build` 스킬을 갱신한다)

### 추가
- **아이디어 상태 `완료`** — `lantern work archive`로 작업을 보관할 때, 그 아이디어로 만든 작업이 모두 끝났으면 아이디어가 저절로 `완료`가 된다. 작업 여러 개로 나눈 아이디어는 마지막 작업이 끝날 때 완료된다
- **MOC의 아이디어 상태별 개수** — 개발문서 MOC의 아이디어 절 맨 위에 상태별 개수가 한 줄로 나오고, 표가 상태마다 나뉜다

### 바뀜
- **아이디어 카드가 상태 폴더로** — 새 아이디어 · 검토 중인 카드는 `1. 아이디어/` 바로 아래에 있고, 나머지는 상태 이름의 하위 폴더(`작업 중/` · `완료/` · `보류/` · `막힘/` · `버림/`)로 저절로 옮겨진다. 옮길 때 그 카드를 가리키는 링크도 함께 고쳐진다. 상태 이름을 `lantern enums rename`으로 바꾸면 폴더 이름도 따라 바뀐다
- **`작업됨` → `작업 중`** — 기획에서 작업이 된 아이디어의 상태 이름이 바뀌었다 (영어 `In Work` → `In Progress`)
- **칸반의 완료 열이 짧아짐** — 완료 열은 8줄 안에 들어오는 날까지만 펼쳐 보이고(가장 최근 날은 늘 펼침), 그 이전 날은 날짜 · 개수 · 작업 시간 한 줄로 접힌다. 누르면 펼쳐진다

## [0.5.2] - 2026-12-02

업그레이드: `uv tool upgrade lanternspec` → 프로젝트마다 `lantern upgrade` (`/l-build` 스킬과 AI 회고 양식을 갱신한다)

### 추가
- **`lantern retro show <실행 ID>`** — 실행 하나의 회고 항목과 실행 기록(반복 회차 · 검토 회차의 지적 목록)을 한눈에 보여 준다. `retro add`도 판단할 줄마다 실패 · 지적 내용을 함께 보여 준다

### 바뀜
- **AI 회고 항목이 2단으로** — 위 줄에는 시각 · 작업(제목 포함) · 시도 · 결과 · 실행이 있고, 그 아래 `내용` 줄에는 무엇이 실패했는지(실패한 테스트 · 검토 지적 요약), `판단` 줄에는 약점 · 보완 · 가설 · 제안 · 확인이 있다. 예전 한 줄 항목도 그대로 읽는다
- **`/l-build`가 멈추기 전에 회고를 채운다** — 자동 반복이 무효 · 회차 한도로 멈추거나 구현 검토가 회차 한도에 닿으면, AI가 회고 판단을 먼저 채운 뒤 사람에게 넘긴다
- **검토 회고의 이름이 `구현 검토`로** — 새로 만든 프로젝트에서 검토 항목은 `[검증:: 구현 검토]`로 남는다 (이미 쓰던 프로젝트의 `enums.yaml`은 그대로)

## [0.5.1] - 2026-12-02

업그레이드: `uv tool upgrade lanternspec` → 프로젝트마다 `lantern upgrade` (`/l-build` 스킬과 `lantern-reviewer` 서브 에이전트 설치를 갱신한다)

### 추가
- **다른 AI 도구로 구현 뒤 검토 — `build.review_tool`** — `claude` · `codex` · `antigravity` 중 하나를 고르면, 구현한 도구와 다른 도구가 새 문맥에서 검토한다 (예: Claude로 구현하고 Antigravity로 검토). `lantern review pack`이 그 도구의 명령(`claude -p` · `codex exec` · `agy --print`)을 보여 주고, `review record --tool`과 `review status`에 검토한 도구가 남는다. 비워 두면 전처럼 구현한 도구가 검토한다

### 바뀜
- **문서를 만들면 작업 단계가 앞으로 간다** — `lantern scaffold doc`으로 설계나 할 일 문서를 만들거나 `lantern design approve`로 승인하면, 작업 문서의 단계가 그 단계로 올라간다. 뒤로는 가지 않는다
- **칸반 · 타임라인이 바로 갱신된다** — 작업 만들기 · 문서 만들기 · 설계 승인 · `task start|done|reopen` · `work stage|archive`를 실행하면 `현황.md`가 곧바로 다시 쓰인다. 문서와 코드의 어긋남은 다시 검사하지 않고 지난 수를 그대로 둔다. 동시 진행 중인 작업 폴더 안에서는 건너뛴다
- **`/l-build` 검토 단계** — 검토 명령이 실행되지 못하면(샌드박스 차단 · 미설치 · 미로그인) AI가 스스로 검토하지 않고 그 명령을 사람에게 넘긴다

### 고침
- **Claude Code 서브 에이전트 검토의 판정이 기록되지 않던 문제** — 새 Claude Code의 서브 에이전트는 답을 `SubagentHandback`으로 넘겨서 hook이 빈 답을 받았다. 이제 서브 에이전트의 대화 기록에서 답을 읽는다

## [0.5.0] - 2026-11-25

**옮기는 법:** `lantern mcp`와 `lantern install --mcp`가 없어졌다. 스크립트에서 `--mcp`를 빼고, 지식 저장소는 `lantern knowledge …`로 부른다. `lantern upgrade`가 AI 도구 설정에 등록했던 `lantern-knowledge`를 빼며, 직접 고친 등록은 남기고 알려 주니 손으로 뺀다. 스크립트에서 `lantern debt new` · `ask`를 부르면 `--by "<사람>"`을 붙인다.

업그레이드: `uv tool upgrade lanternspec` → 프로젝트마다 `lantern upgrade` (스킬 · 양식 · 에이전트 hook · Obsidian 플러그인을 갱신하고 `enums.yaml`에 빠진 목록을 더한다)

### 추가
- **Notion 연결 — `lantern knowledge setup notion`** — 터미널에서 직접 실행하면 통합 만들기 · 권한 · 토큰 · 노트를 둘 곳을 단계마다 안내하고 확인한 뒤 `lantern.yaml`에 저장한다. macOS에서는 토큰을 키체인이 직접 받는다. `/l-init`의 지식 저장소 선택지에도 Notion이 생겼다
- **Notion 데이터베이스에 노트 쓰기** — `knowledge.path`가 데이터베이스면 노트가 새 행이 된다. `lantern knowledge properties`로 채울 속성을 보고 `propose --property "이름=값"`으로 넘긴다. 없는 속성 · 선택지는 거절한다
- **구성 카드 — `lantern scaffold component "<이름>" --kind mcp|plugin|skill|hook`** — 왜 더했고 무엇을 기대하고 무엇을 잴지 남긴다. Claude Code에서 새 MCP 서버 · 플러그인이 보이면 AI가 카드를 남길지 한 번 묻는다
- **`lantern eval`의 MCP 호출** — Claude Code에서 MCP 서버 · 플러그인마다 쓴 세션 · 호출 · 실패 수와 세션 사이에 더하고 뺀 것을 보여 준다
- **스킬 실행 시간** — 스킬마다 시작부터 `lantern close`까지와 AI가 일한 시간을 실행 기록에 남긴다
- **`lantern task start --by`** — 시작할 때부터 누가 하는지 남기고, 칸반이 지금 일하는 AI를 보여 준다
- **기술 선택 기준에 기능 공개(CLI · REST API · MCP)** — 만든 기능을 사람 · 다른 프로그램 · AI 도구에 어떻게 열지 고르는 기준
- **`lantern retro note` — AI가 막힌 것을 AI 회고에 적는다** — 자율 반복이 꺼져 있어도 구현하다 AI가 막힌 것을 한 줄 남긴다 (`lantern retro note W-005-T02 --stuck "…" --solved "…"`). 약점 · 보완 · 가설을 함께 줄 수 있고, 확인은 사람이 `lantern retro review`로 한다. `/l-build`가 막힐 때마다 적는다
- **부채 카드의 `asked_by`** — 누가 물었는지 남는다

### 바뀜
- **`lantern mcp` · `install --mcp`를 없앴다** — 지식 저장소는 `lantern knowledge …`로만 쓴다
- **Notion 검색** — 제목뿐 아니라 속성 값에서도 찾고, 어느 속성이 맞았는지와 페이지 주소를 보여 준다. 페이지 목록은 10분 동안 다시 쓴다
- **Notion에 노트 쓰기** — 콜아웃 · 굵게 · 코드 언어 · 표 · 체크박스 · 수식 등이 Notion의 블록이 된다. 같은 제목의 노트가 있으면 거절한다
- **Notion 토큰은 키체인을 먼저 찾는다** — 없으면 환경 변수를 쓴다
- **타임라인이 단계별 막대를 그린다** — 작업 줄에 기획 · 설계 · 할 일 · 구현이 언제였는지 나뉘어 보인다
- **칸반 · 타임라인의 색** — 색이 서로 잘 구분되고, 타임라인은 누가 했는지를 색 대신 마우스를 올렸을 때 보여 준다
- **할 일 시간을 초까지 잰다** — 1분이 안 되면 "1분 미만"으로 적고, 짧은 할 일도 크기 측정에 넣는다
- **`lantern check`가 시각을 본다** — 완료가 시작보다 빠르거나 하루 넘게 미래인 시각을 알린다
- **`lantern eval`을 터미널에서 맞춘 표로 보여 준다** — 파일이나 파이프로는 전처럼 Markdown이다
- **`프로젝트 정의서`의 프로젝트 성격 표** — `lantern scaffold init` · `upgrade`가 `lantern.yaml`의 지금 값으로 다시 쓴다
- **부채는 사람이 물었거나 고른 것만** — `lantern debt new` · `ask`는 물은 사람을 `--by`로 받고, AI 이름(모델 이름과 `claude` · `Codex` · `AI` 같은 도구 이름, 쉼표로 적으면 하나씩)은 거절한 뒤 `lantern retro note`를 알려 준다. 터미널에서 사람이 직접 돌릴 때는 `--by`가 없어도 된다. 스크립트에서 부르고 있으면 `--by "<사람>"`을 붙인다

### 고침
- **같은 분에 끝난 할 일을 30분 걸린 것으로 그리지 않는다**
- **띄어 쓴 모델 이름을 사람으로 세지 않는다** — `Gemini 4 Neon`처럼 쓴 이름과 `claude`처럼 도구 이름만 쓴 것도 AI로 본다
- **Notion 페이지를 안쪽까지 읽는다** — 토글 · 목록 · 제목 아래의 글, 링크, 표, 행의 속성까지 읽고, 요청 한도에 걸리면 기다렸다 다시 시도한다
- **빈칸으로 끝나는 Notion 제목을 정확히 찾는다**
- **예전 프로젝트의 `enums.yaml`에 빠진 목록을 더한다** — 0.3.3이나 그 전에 만든 프로젝트에서 자율 반복의 회고 판단이 거절되던 것을 고친다

## [0.4.0] - 2026-11-18

업그레이드: `uv tool upgrade lanternspec` → 프로젝트마다 `lantern upgrade` (새 스킬 `/l-migrate`를 설치한다). `lantern legacy adopt`를 부르던 스크립트가 있으면 `--apply`를 붙인다

### 추가
- **`lantern migrate openspec` 명령과 `/l-migrate` 스킬** — OpenSpec의 변경을 LanternSpec의 작업과 아이디어로 옮긴다. 보관된 변경은 `2. 작업/보관/`의 끝난 작업, 진행 중인 변경은 `2. 작업/`의 작업(할 일이 전부 끝났으면 보관), 메모만 있는 것은 `1. 아이디어/`가 된다. `proposal.md` · `design.md` · `tasks.md`의 칸을 `기획` · `설계` · `할 일`의 칸에 맞춰 넣고, 시나리오는 수락 기준이 되며, 맞는 칸이 없는 내용은 "옮기지 못한 내용"에 모인다. `specs/`의 기능은 `기능 목록`에 한 줄씩 더해지고, 원본은 `5. 기존 문서/openspec/`에 보관된다. 미리보기가 기본이고 `--apply`가 커밋 하나로 남긴다. 진행 중인 변경을 어디로 보낼지는 `--archive` · `--work` · `--idea`로 바꾼다
- **디자인 시스템 문서 (`3. 현재 상태/규칙/디자인 시스템.md`)** — 모든 화면에 걸쳐 지킬 색 · 글꼴 · 간격 · 모서리 · 공통 부품을 적는다. 화면이 있는 프로젝트에 생기고, `/l-design`이 화면 시안을 만들기 전에 읽는다. 칸의 순서는 표준 `DESIGN.md`와 같고, 저장소에 `DESIGN.md`가 이미 있으면 그 파일이 기준이다. 기존 프로젝트에는 `lantern scaffold init`으로 더한다
- **`저장소 파일 규칙`의 AI Context Files 절** — AI 도구가 스스로 읽는 파일(`AGENTS.md` · `CLAUDE.md` · `SKILL.md` · `DESIGN.md` 등)을 파일 · 누가 정했나 · 무엇을 적나 표로 정리한다. 표준과 LanternSpec의 방식이 미리 채워져 있고, 기존 프로젝트(brownfield)에는 도입 전 · 도입 후 표가 더해져 `/l-init`이 이미 있던 파일을 분석해 채운다. 파일을 바꾸기 전에 바꿀 내용을 보여 주고 승인받는다. 이미 만든 문서에는 `lantern template migrate "저장소 파일 규칙"`으로 반영한다
- **`lantern.yaml`의 `docs.keep`** — `lantern legacy adopt`가 옮기지 않고 남길 파일 · 폴더를 적는다 (예: `[updates/]`)

### 바뀜
- **Obsidian의 모드 버튼이 지금 모드를 보여 준다** — 읽기 모드에서는 책, 편집 모드에서는 강조색 펜과 옅은 배경으로 표시한다. Obsidian 기본은 "누르면 바뀔 모드"를 보여 줘서 읽는 중에 연필이 보였다. `lantern upgrade`로 CSS 스니펫을 다시 만들면 적용된다
- **끝난 작업에는 할 일의 크기와 수락 기준 연결을 묻지 않는다** — `lantern check`가 `완료` 단계인 `할 일.md`와 이미 끝난 할 일에는 "크기가 없습니다" · "연결된 할 일이 없습니다" · "작업을 나누는 것을 검토하세요"를 내지 않는다
- **`lantern legacy adopt`는 미리보기가 기본이다** — 항목마다 옮김 · 남김과 이유만 보여 주고, `--apply`를 붙여야 옮긴다. 옮길 때는 문서에 커밋하지 않은 변경이 없어야 하고, `git mv`로 옮겨 커밋 하나로 남긴다 (`git revert` 한 번으로 되돌린다)
- **남길 것을 찾는다** — 문서 폴더 밖의 스크립트 · 설정 · 코드가 경로를 쓰는 항목(예: 릴리즈 스크립트가 읽는 `docs/updates/`)과 GitHub Pages 파일(`index.html` · `CNAME` · `_config.yml`)은 옮기지 않는다. 문서 밖의 글(README 등)이 옮겨질 경로를 가리키면 목록으로 알려 준다
- **`/l-init`의 brownfield 단계** — 미리보기를 보여 주고 사람이 확인한 뒤에 옮긴다

### 고침
- **이름만 같은 폴더 · MOC를 남기지 않는다** — LanternSpec을 들이기 전부터 있던 `0. 템플릿/`이나 `개발문서 MOC.md`는 이름이 같아도 기존 문서로 옮긴다. LanternSpec이 만든 것인지는 `_meta/enums.yaml`과 MOC의 frontmatter로 알아본다

## [0.3.3] - 2026-11-14

업그레이드: `uv tool upgrade lanternspec` → 프로젝트마다 `lantern upgrade` (스킬 · 양식 · Obsidian 설정 갱신). 새 아이디어 양식은 복사하지 않아도 쓰이고, 고쳐 쓰려면 `lantern scaffold init`이 `0. 템플릿/`에 넣어 준다

### 추가
- **유형별 아이디어 양식** — 기능 · 개선 · 버그 · 실험 · 기술 검토마다 양식이 생겼다. `lantern scaffold idea --kind <유형>`이 그 유형의 양식(`아이디어 - <유형>`)으로 카드를 만들고, 유형에 양식이 없으면 기본 `아이디어` 양식을 쓴다
- **남길 때 채우는 표** — 유형마다 물을 것을 표로 고정했다. 버그는 본 것과 재현 방법, 실험은 예상과 성공 기준, 기술 검토는 지금 방식과 후보를 나란히 놓는 비교 표. 고르는 값(빈도 · 심각도 · 판정 등)은 선택지가 칸에 적혀 있다
- **끝난 뒤 채우는 표** — 기능 `결과` · 개선 `개선 결과` · 버그 `원인과 해결` · 실험 `결과` · 기술 검토 `결론`. `/l-build`가 현재 상태에 반영할 때 작업이 나온 아이디어 카드의 이 표를 채워서, 카드를 모아 읽으면 무엇이 더해졌고 무엇을 해 보다 안 됐는지가 남는다
- **지식 저장소의 닫힌 폴더** — `lantern.yaml`의 `knowledge.deny`에 적은 폴더는 lantern이 찾지도 읽지도 쓰지도 않는다. 반대로 `knowledge.allow`에 적으면 그 폴더만 열린다. 닫는 폴더가 있으면 `.git` 같은 숨김 폴더도 함께 닫힌다 (Obsidian · 폴더 저장소)
- **`lantern guard -- <도구>` (macOS · Linux)** — AI 도구를 운영체제 샌드박스 안에서 켜서, 도구가 닫힌 폴더를 파일 도구 · 명령 · 스크립트로 직접 여는 것도 막는다. Claude Code · Codex · Antigravity 모두 된다. 그렇게 켠 세션에서는 `lantern.yaml`을 고칠 수 없다. Linux는 bubblewrap이 있어야 하고, macOS에서는 도구 자체의 샌드박스를 꺼 두어야 한다 (Codex는 lantern이 끄고 켠다)
- **`/l-init`이 닫을 폴더를 묻는다** — 지식 저장소를 연결할 때 AI가 열면 안 되는 폴더가 있는지 묻고, macOS에서는 AI가 파일을 직접 여는 것도 막을지 이어서 묻는다

### 바뀜
- **`/l-idea`가 더 넓게 알아챈다** — 바람뿐 아니라 불편함 · 이상한 동작 · 궁금한 기술 · 해 볼 실험 같은 말에도 남길지 묻고, 유형에 딱 맞지 않아도 제안한다
- **작성 안내를 접어 둔다** — 모든 양식의 `> [!guide]` 안내가 접힌 채로 나오고, 제목이 칸을 채우는 방식을 말한다 (`✍️ 문서 작성법` · `⚙️ 자동 생성 구역` · `🔁 업데이트 구역`). Obsidian에서는 작고 옅게 보여 문서 내용이 먼저 눈에 들어온다

### 고침
- **안내 속 `❓ 확인 필요`를 세지 않는다** — 작성 안내에 예시로 적힌 표시가 여러 줄에 걸쳐 있어도 `lantern check`와 "열린 질문" 수에 잡히지 않는다

## [0.3.2] - 2026-11-11

업그레이드: `uv tool upgrade lanternspec` → 프로젝트마다 `lantern upgrade` (스킬 · 양식 · Obsidian 설정 · 함께 들어가는 플러그인 갱신). 0.3.1의 크기 이름(`반나절` · `1d`)은 `lantern upgrade --apply`가 `4h` · `8h`로 바꾼다

### 추가
- **Lantern Kanban (Obsidian)** — 작업을 단계(기획 · 설계 · 할 일 · 구현 · 완료) 열에 카드로 보여 주고, 카드를 누르면 그 작업의 할 일이 창으로 열린다. 사람을 기다리는 작업 · 막힌 할 일 · 최근 2주 완료와 작업 시간을 보여 주며, 읽기 전용이다
- **타임라인: 날짜 미정 칸** — 실제 시각도 예정일도 없는 할 일은 시간 축 대신 오른쪽 "날짜 미정" 칸에 크기와 함께 놓이고, 끌어서 날짜 위에 놓으면 예정일이 된다. 예정 막대를 그 칸으로 끌어 놓으면 날짜가 지워진다
- **예정 시각** — `[시작 예정:: 2026-11-12 14:00]`처럼 시각까지 적으면 그 시각대로 그린다. 10분 · 1시간 칸 차트에서는 칩을 놓은 시각부터 크기만큼 잡히고, 칸 단위로 옮길 수 있다
- **누가 했나 `[한 사람:: …]`** — 할 일을 실제로 한 사람 이름과 정확한 AI 모델명(`claude-opus-5-5` 등)을 적는다. `lantern task done --by`가 적고, `/l-build`는 자기 모델명을 남긴다. 타임라인 · 칸반은 사람 · 사람 + AI · AI를 색으로 나눈다

### 바뀜
- **할 일 크기 이름** — `15m · 1h · 반나절 · 1d` → `15m · 1h · 4h · 8h`. 이름이 곧 시간이고, 사람이 그 일에 손댈 시간을 더한 값이다. 기준은 "`8h`가 넘으면 나눈다"
- **타임라인은 진짜 시각만** — 실제로 한 시각과 사람이 정한 예정일만 그린다. 날짜 없는 할 일을 크기로 어림해 그리지 않아서, 그 때문에 칸이 하루 단위로 바뀌는 일이 없다
- **노트 너비** — 읽기 좋은 줄 길이를 켰을 때 노트가 960px까지 넓어진다 (Obsidian 기본값 700px)
- **꺼 둔 플러그인은 꺼진 채로** — 함께 들어가는 플러그인은 처음 들어올 때만 켜고, Obsidian에서 끈 플러그인은 `lantern upgrade`가 다시 켜지 않는다. 꺼져 있으면 보고서는 플러그인 없이 그린다
- **스킬이 끝날 때 보고서 갱신** — `lantern close`가 현황을 새로 만들어 칸반 · 타임라인이 스킬마다 따라온다. 3줄 요약은 `/l-report`만 새로 쓴다
- **타임라인 막대와 글자** — 막대는 옅은 색에 왼쪽 선, 글자는 늘 막대 시작점에서. 예정 막대의 글자는 예정된 길이를 보여 주고 끄는 동안 함께 바뀐다
- **선후 관계 표시** — 화살표 이름을 "선후 관계 (선행 → 다음)"으로, 경고는 "선후 어긋남"으로. 날짜만 있는 일정은 날짜끼리 비교해 같은 날은 어긋남이 아니다
- **바로 따라가기** — `할 일.md`에서 예정일을 고치거나 지우면 타임라인이 보고서를 다시 만들지 않아도 따라간다

## [0.3.1] - 2026-11-11

업그레이드: `uv tool upgrade lanternspec` → 프로젝트마다 `lantern upgrade` (스킬 · 할 일 양식 · Obsidian 설정 갱신). 새 규칙 문서는 `lantern scaffold init`이 만들고, 예전 크기 이름(S · M · L)은 `lantern upgrade --apply`가 새 이름으로 바꾼다

### 추가
- **할 일 나누기 기준 문서** — `규칙/`에 크기 표와 "1d가 넘으면 나눈다", 모르는 것을 둘 곳(아이디어 · 설계에서 결정 · 조사 할 일 · 확인 필요), 조사 할 일의 규칙을 둔다. `/l-task` · `/l-build`가 이 문서를 읽고 따른다
- **조사 할 일** — `lantern task add --spike`가 제목 앞에 `[조사]`를 붙인다. 크기는 시간 상한이고, 결론은 ADR이나 기록에 남긴다
- **할 일 목록을 표처럼 (Obsidian)** — 할 일 이름은 왼쪽에, 크기 · 먼저 · 기준은 오른쪽 열에 맞춰 보인다. 파일은 할 일 한 줄 그대로다
- **타임라인: 쉰 시간 접기** — 할 일 없는 1시간 이상의 구간을 접고 `⋯ 5시간 ⋯`로 적는다. 칸 크기(5분 ~ 1시간)를 노트 너비에 맞추고, 날짜 목록으로 날짜를 오간다
- **타임라인: 걸린 시간** — 끝난 할 일 옆에 `T01 · 7분`, 끝난 작업 옆에 작업 시간 합계를 보여 준다

### 바뀜
- **할 일 크기 이름** — `S · M · L` → `15m · 1h · 반나절 · 1d` (영어판 `half`). 사람이 집중했을 때 걸릴 시간이고, 예전 이름도 그대로 읽는다
- **타임라인의 화살표** — "먼저 끝나야 하는 할 일"만 그리고, 끝난 작업에서는 할 일에 마우스를 올릴 때만 보인다. 막대 툴팁에 먼저 끝나야 하는 할 일을 적는다
- **타임라인 범례와 표시** — 범례는 차트에 있는 것만 맨 앞의 "한 칸 = 10분"과 함께, 시각 줄에 단위(`00시`), 작업 전체 기간은 꺾쇠 선(├──┤), 짧은 할 일의 이름은 막대 옆에
- **보고서의 빈 보기** — 보여 줄 게 없는 칸반 · 부채 현황 · 타임라인은 제목째 빼고, 맨 위 "보기:" 줄에도 보여 준 것만 적는다
- **`lantern enums rename`** — 크기 이름을 바꾸면 할 일 줄의 값도 함께 바꾼다

### 고침
- **타임라인에서 할 일이 겹쳐 보이던 문제** — AI가 몇 분 만에 끝낸 할 일들이 한 칸에 겹치고 화살표가 엉키던 문제를 고쳤다
- **칸반 칸에 문서 링크가 붙던 문제** — 할 일 칸에 `— [[설계#…]]` 같은 문서 링크가 그대로 들어가던 문제를 고쳤다

## [0.3.0] - 2026-11-10

**옮기는 법:** `lantern harness suggest`는 `lantern build-mode suggest`로 이름이 바뀌었다 (옛 이름은 당분간 안내와 함께 동작한다). 다른 작업이 진행 중일 때 `lantern work start`를 바로 부르던 곳은 `/l-parallel`을 거치거나 `--skip-check`를 붙인다. Codex는 프로젝트를 신뢰(trust)한 뒤에야 새 권한 설정을 읽고, 사용자 설정에 `sandbox_mode`가 있으면 그 설정이 이긴다 (`lantern doctor`가 알려 준다).

업그레이드: `uv tool upgrade lanternspec` → 프로젝트마다 `lantern upgrade` (`/l-parallel` · `/l-finish`를 설치하고, 규칙 문서 두 개 · 스킬 · 프로젝트 규칙 · Codex 권한 설정을 넣는다)

### 추가
- **`/l-parallel` — 동시 작업 시작 전 점검** — 작업들이 함께 정해야 할 것(공유 표 · 세션 · 토큰 · 권한 · 캐시)과 순서를 찾아 사람이 정하게 하고, ADR로 남긴 뒤 작업을 시작한다. 바로 시작할 작업이 하나뿐이면 worktree 없이 순서대로 진행한다
- **`/l-finish` — 동시 작업 마무리** — 기준 폴더에서 사람 확인을 모으고, 같은 일을 두 방식으로 만든 곳을 찾은 뒤, 작업을 하나씩 합친다. 현재 상태 반영 · 보관 · 보고는 한 번에 하고, 합친 브랜치를 지운다
- **`lantern work overlap`** — 작업들이 함께 쓰는 표 · 파일 · 결정 기록, 함께 바꾼 코드 파일, 새로 넣은 의존성을 시작하지 않고 보여 준다
- **기술 선택 기준 문서** — `규칙/`에 평가 기준 · 결정 트리 · 기술 비교표를 둔다. `/l-init`은 새 서비스 · 앱의 기술을 이 트리대로 추천하고, `/l-adr`은 기준 · 날짜 · 양식 버전을 함께 남긴다
- **저장소 파일 규칙 문서** — `.gitignore` · `docker-compose.yml`의 주석 구조, 프로젝트 수명에 따른 README · CHANGELOG 형식, 질문으로 고르는 라이선스, 폴더 구조를 담는다. 프로젝트 AGENTS.md가 이 파일들을 처음 만들 때 이 문서를 따르게 한다
- **`/l-init` 새 질문** — 얼마나 오래 쓸 프로젝트인지(`project.lifespan`), 저장소를 공개할지(공개면 LICENSE를 만든다), 서버를 만들면 개발 환경을 Docker로 맞출지를 묻는다
- **화면 확인** — `/l-build`가 화면 할 일을 AI 도구의 브라우저로 열어 캡처하고 인수 조건을 확인한다. 할 수 없으면 "사람 확인 대기"를 남기고 계속 진행하며, 합치기 전에 모아서 사람에게 묻는다. 설정은 `verify.browser`
- **문서 자동 커밋** — `/l-plan` · `/l-design` · `/l-task` · `/l-adr`이 끝날 때 그 작업의 문서만 커밋한다 (작업 폴더 · 설계가 따르는 결정 기록 · 연결된 아이디어 카드). 설정은 `docs.commit: auto | manual`, 명령은 `lantern close --commit`
- **`/l-design` 와이어프레임** — Claude Design 캔버스에 와이어프레임을 그려 `화면/`에 저장하고, 바꾸기 전 화면은 `화면/지금/`에 따로 둔다. 기존 UI가 있으면 `/l-init`이 `/design-sync`를 한 번 알려 준다
- **`lantern template show`** — 프로젝트에 아직 없는 기본 양식을 읽는다
- **한 작업만 다른 브랜치로** — `lantern work branch · start --into <브랜치>`는 그 작업만 다른 브랜치에서 시작해 거기로 합치고, `--here`는 작업 브랜치 없이 지금 브랜치에 커밋한다
- **Codex 권한 설정** — `lantern install` · `upgrade`가 `.codex/config.toml`에 `lantern` 권한 설정을 넣어 Codex가 커밋할 수 있게 하고, git hook과 config는 읽기만 하게 둔다. `lantern work start`는 도구마다 worktree를 여는 명령을 보여 준다

### 바뀜
- **`lantern harness` → `lantern build-mode`** — 반복 범위 · 할 일 나눠 맡기기 · 작업 동시 진행을 축마다 따로 추천한다. `--apply`는 반복 범위만 바꾼다
- **`/l-plan`은 필요한 화면 목록만** — 시안을 묻지 않는다. "시안과 같다" 인수 조건은 설계 때 더하고, 시안이 없다는 경고는 설계를 승인한 뒤에만 한다
- **`/l-design`이 지난 결정을 따른다** — 관련된 결정 기록을 읽고 다시 묻지 않으며, 설계의 `adr` 목록에 따른 결정도 넣는다
- **동시 작업은 점검 뒤에 시작** — 둘 이상의 작업이 함께 돌게 되면 `lantern work start`가 `--skip-check` 없이는 시작하지 않는다
- **worktree 안의 `/l-build`** — 자기 할 일과 기록만 커밋하고 멈춘다. 마무리는 기준 폴더의 `/l-finish`가 한다
- **보관 미루기** — 다른 worktree에서 진행 중인 작업이 링크하고 있으면 `lantern work archive`가 완료로만 표시하고 폴더는 그대로 둔다. `--now`는 바로 보관한다
- **`lantern work list` 표시** — `/l-finish` 대기, 이미 합쳐진 브랜치(지우는 명령과 함께), 끝난 작업의 남은 worktree, 보관 대기를 보여 준다
- **`/l-init` 질문 순서** — 무엇을 만드는지를 어디서 쓰는지보다 먼저 쉬운 선택지로 묻고, 후보가 둘 이상일 때만 고르게 한다

### 고침
- **worktree끼리 기록이 섞이던 문제** — 대화 요약 전에 저장하는 기록이 그 worktree의 작업에만 쓰이고, 날짜별 세션 문서도 worktree마다 따로 둔다
- **local 모드의 `docs` 링크가 새 파일로 잡히던 문제** — 저장소의 exclude 파일에 넣어 git이 무시하게 했다
- **만들어진 문서의 합치기 충돌** — 기준 쪽을 따른다. `/l-build`에 문서 · 데이터 · 코드 충돌을 푸는 순서를 넣었다
- **작업 마치기** — 기준 브랜치가 열린 폴더에서 합치고, 지울 수 없는 worktree는 통째로 남긴다. 충돌이 없는데 합치기가 실패하면 충돌이 아니라고 알려 준다

## [0.2.10] - 2026-11-04

업그레이드: `uv tool upgrade lanternspec` → 프로젝트마다 `lantern upgrade` (`/l-pr`을 설치하고 스킬의 새 규칙을 넣는다). `dev`나 PR을 쓰려면 `lantern profile set git.pr=deploy` 처럼 설정한 뒤 `lantern upgrade`를 한 번 더 한다

### 추가
- **`/l-pr` — PR 올리기** — 브랜치 방식에 맞는 방향을 찾아 커밋과 작업 문서로 제목 · 본문을 쓰고, 확인받은 뒤 push하고 PR을 만든다. 사람이 부를 때만 돌고, 합치지는 않는다
- **`/l-init` 브랜치 방식 질문** — 작업을 어떻게 합칠지 네 가지 중에 고른다: 단순하게 · 개발과 배포를 나누기 · 작업마다 PR · 지금 쓰는 방식 그대로. 추천은 `lantern work flow`가 브랜치와 원격을 보고 정한다
- **브랜치 설정** — `lantern.yaml`에 `git.branch`(이름 규칙) · `git.pr`(PR 방식) · `git.deploy`(배포 브랜치)가 생겼다. 기본값은 지금까지와 같다
- **브랜치 이름 규칙** — `feature/{id}-{slug}`처럼 규칙을 정하면 따르고, 맞지 않는 이름은 거절한다. 작업 ID 없는 이름은 `기획.md`의 `branch`로 작업과 잇는다. `lantern scaffold work --branch` · `lantern work branch --name`
- **구현 중 벗어난 일의 처리** — `/l-build`가 설계에 없는 일을 나눠서 다룬다: 큰 변경은 설계로, 작은 차이는 문서에 반영, 목적 밖의 일은 고치지 않고 아이디어 카드로, 먼저 해결해야 할 일은 멈추고 시작할 브랜치를 묻는다
- **사람이 바꾼 할 일 순서** — 할 일 순서가 마지막 커밋과 다르면 `lantern task next`가 경고하고, `/l-build`는 이유를 묻고 합의한 뒤에 이어 간다
- **PR 제목 · 커밋 검사** — `lantern check-pr`이 PR 제목과 코드 커밋의 작업 ID를 본다. `lantern install --ci`의 GitHub 검사에 들어가며, 기본은 경고만 하고 `git.hooks: block`이면 실패시킨다
- **PR · 커밋 양식** — `lantern install --pr-template` · `--commit-template`이 양식 파일을 만든다. 이미 있으면 그대로 둔다

### 바뀜
- **설치 · 업그레이드 출력** — 한 줄로 길게 이어지던 설정 목록을 파일마다 한 줄로 나누고, "설정 합침"을 무슨 일인지 알 수 있는 말로 바꿨다
- **새 작업 브랜치는 기준 브랜치에서** — `lantern work branch`가 현재 위치가 아니라 `git.base`에서 브랜치를 만들어, 다른 작업의 미완성 코드가 딸려 가지 않는다. 다른 브랜치에 있으면 멈추고, 그 위에 이어 만들려면 `--from <브랜치>`를 쓴다
- **작업 마치기** — `lantern work finish`가 기준 브랜치를 먼저 작업 브랜치에 합치고, 그 결과를 테스트한 뒤 병합한다. 작업 브랜치에 병합 커밋이 하나 더 생길 수 있다. 원격 기준 브랜치가 앞서 있으면 경고한다
- **AI 표시 빼기** — `/l-build` · `/l-pr`의 커밋 메시지와 PR에 AI가 작업했다는 표시를 넣지 않는다
- **아이디어 카드의 근거 읽기** — `/l-plan`이 카드에 링크된 근거 문서에서 카드에 적힌 항목만 읽는다

### 고침
- **다른 작업의 할 일을 먼저 끝낼 일로 지정** — `lantern task add --after`가 번호를 잘라 자기 작업의 할 일을 가리키던 것을 오류로 거절한다

## [0.2.9] - 2026-11-03

업그레이드: `uv tool upgrade lanternspec` → 프로젝트마다 `lantern upgrade` (Obsidian 플러그인을 쓰는 보관함에 Lantern Timeline 플러그인을 넣고 Metadata Menu 안내를 끈다. Obsidian을 닫고 실행한 뒤 다시 열면 켜진다) → `lantern report`로 보고서를 다시 만든다

### 추가
- **읽기 쉬운 타임라인 플러그인** — Obsidian 플러그인을 쓰는 프로젝트의 보고서 타임라인을 Lantern Timeline 플러그인으로 그린다. 왼쪽에 작업과 할 일 목록, 오른쪽에 날짜별 막대를 두고, 작업을 접고 펼칠 수 있으며, 할 일 이름을 누르면 `할 일.md`가 열린다. 상태와 오늘 위치 · 주말을 색과 점선으로 구분하고, 표시의 뜻은 범례에 적는다. 플러그인이 없는 프로젝트는 지금처럼 Mermaid로 그린다
- **타임라인에서 끌어서 일정 잡기** — 시작 전인 할 일은 막대를 끌어 옮기거나 양 끝을 끌어 기간을 바꿀 수 있다. 할 일 줄의 `[시작 예정::]` · `[마감 예정::]`에 저장되고, 실제 `[시작::]` · `[완료::]`는 바뀌지 않는다
- **타임라인의 선후 관계 화살표** — `[먼저::]` 관계를 화살표로 그리고, 시작 전인 할 일이 먼저 할 일보다 일찍 시작하면 빨갛게 표시한다
- **타임라인 즉시 반영** — 체크 표시 · `[시작::]` 값 · 예정일을 `할 일.md`에서 바꾸면 `lantern report` 없이 바로 보인다. 실제 날짜 · 제목 · 할 일 추가와 삭제는 `lantern report`를 다시 실행할 때 반영된다

### 바뀜
- **타임라인 제목** — 보고서의 `📅 타임라인 (WBS)`를 `📅 타임라인`으로 줄였다

### 고침
- **타임라인에 문서 링크가 섞이던 것** — 할 일 이름에 붙은 `[[…]]` 링크를 빼고 보여 주고, 작업을 번호순으로 놓는다
- **Metadata Menu 안내 문구** — LanternSpec에 필요 없는 DataviewJS를 켜라는 안내가 Obsidian을 열 때마다 뜨던 것을 끈다. DataviewJS는 켜지 않는다

## [0.2.8] - 2026-11-03

업그레이드: `uv tool upgrade lanternspec` → 프로젝트마다 `lantern upgrade` (`/l-ref` · `/l-domain` · `/l-idea` · `/l-plan` 스킬과 아이디어 · 역량 카드 양식을 새로 만들고, `enums.yaml`에 아이디어 상태 "막힘"을 더하며, CI를 쓰는 프로젝트는 CI 파일을 다시 만든다)

### 추가
- **원본 변환 `lantern ref convert`** — 도메인 지식 폴더의 PDF · DOCX · PPTX · HWP · HWPX는 절로 나눈 Markdown 변환본으로, XLSX · CSV는 시트 · 열 · 행 수와 앞 몇 줄만 담은 카드로 원본 옆에 만든다. 기본은 목록만 보여 주고 `--apply`일 때 쓴다. 품질(좋음 · 확인 필요 · 글자 없음)을 표시하고, 같은 파일은 한 번만 변환하며, 원본이 바뀌면 다시 변환하되 손으로 고친 변환본은 덮어쓰지 않는다. 한 파일이 실패해도 나머지는 계속한다. PDF는 `pdftotext`(poppler)가 필요하다
- **절 미리보기 `lantern ref preview`** — 문서를 절마다 주소 · 줄 수 · 첫 줄로 보여 준다. `/l-ref domain`이 원문 전체 대신 이것을 보고 설명을 제안해 토큰을 아낀다
- **막힌 아이디어** — 원하지만 기술 한계 · 실력 · 경험 때문에 지금은 못 하는 것을 아이디어 상태 🚧 막힘으로 남긴다. `lantern idea status IDEA-014 막힘 --reason "…" --revisit "…"`로 이유와 다시 볼 조건을 함께 적고, 개발문서 MOC가 막힌 아이디어를 따로 모아 보여 준다. 실력 때문에 막혔으면 `lantern debt promote IDEA-014`로 역량 카드를 만들어 서로 잇는다
- **CI의 린트 오류 처리 `build.ci_lint`** — `warn`이면 오류를 보여 주되 CI를 통과시키고, `block`이면 실패시킨다. 적지 않으면 기존 프로젝트는 `warn`, 새 프로젝트는 `block`이다. 테스트 실패는 설정과 상관없이 CI를 실패시킨다. 이제까지 린트 오류로 CI가 실패하던 기존 프로젝트도 통과하게 되니, 계속 막으려면 `build.ci_lint: block`을 적는다

### 바뀜
- **상태 표시에 색** — 터미널에서 `lantern doctor` · `lantern check` 등의 ✔는 초록, ℹ는 청록으로 표시하고, ⚠ 경고와 ✖ 문제는 줄 전체를 노랑 · 빨강으로 보여 준다. 파일 · 파이프로 보내거나 `NO_COLOR`를 켜면 지금처럼 색 없이 나온다. `lantern doctor` 맨 아래 요약도 "문제 0개 · 경고 3개"처럼 말로 쓴다
- **영역마다 검사** — `lantern lint`와 `lantern scan --tests`가 영역(`code.parts`)마다 적힌 명령을 그 폴더에서 실행한다. 영역에 명령이 있으면 `build.*`를 대신하므로, 평소 `lantern lint`도 모든 영역을 검사한다. 무거운 영역은 그 영역에 `ci: false`를 적어 CI에서 뺀다

### 고침
- **모노레포의 CI 실패** — `backend/pyproject.toml`처럼 설정 파일이 하위 폴더에 있으면 CI가 루트에서 `uv sync`를 돌려 실패하던 것을 고쳤다. 이제 영역(`code.parts`)마다 그 폴더에서 도구를 준비하고, 실행 도구도 그 폴더의 lock 파일로 판단한다. 설정 파일이 아직 없으면 준비 명령을 건너뛴다
- **도메인 지식에 "frontmatter가 없습니다" 경고** — `lantern check`가 양식이 없는 도메인 지식 문서를 양식 검사 대상으로 보던 것을 고쳤다
- **변환 안 된 원본이 보이지 않던 것** — `lantern doctor` · `lantern ref domain`이 변환을 기다리는 원본 수를 알려 준다

## [0.2.7] - 2026-11-02

업그레이드: `uv tool upgrade lanternspec` → 프로젝트마다 `lantern upgrade` (기본 양식 · `/l-template` 스킬 · Obsidian CSS 조각을 새로 만든다)

### 바뀜
- **양식 버전 안내를 알아보기 쉽게** — `lantern check`의 "양식이 바뀌었습니다" 안내가 LanternSpec 버전이 아니라 양식 자체의 버전임을 밝히고("이 문서를 만든 뒤 … 양식 버전 1.0.0 → 1.1.0 — LanternSpec 버전과 별개"), 그 문서에 반영하는 명령(`lantern template migrate`)을 함께 보여 준다
- **양식 안내를 읽기 쉽게** — 기본 양식 22개의 안내 상자를 다듬었다. 긴 안내는 첫 줄에 핵심을 두고 목록으로 나눴고, ✕ ○ ✚ 같은 기호와 설정 키 · 내부 이름은 말로 풀었으며, 뜻이 설명되지 않던 "🟦 원본 칸" 표시를 뺐다 (⚙️ lantern이 채우는 칸, 🔗 링크만 두는 칸만 남김). 기획 · 설계 · 할 일 · 기록의 "한눈에 보기" 빈칸에는 무엇을 쓸지 적었다. 문구만 바뀐 양식은 끝자리만 올라 `lantern check`가 기존 문서에 알리지 않는다
- **협업 규칙의 "작업 단위" 칸은 "작업 나누기"로** — `작업 나누기 기준` 문서 이름과 맞췄다 (양식 1.1.0)
- **lantern이 읽는 칸의 여러 줄 안내** — "지금 상황" · "참고한 도메인 지식"처럼 lantern이 읽고 쓰는 칸에서, `> [!guide]` 다음 줄로 이어지는 안내도 내용이 아닌 안내로 본다

### 고침
- **도메인 지식 폴더에도 색** — Obsidian 파일 목록에서 `📚 도메인 지식` 폴더만 색 상자 없이 보이던 것을 고쳤다. 폴더가 여덟 개가 되어, 목록 순서대로 빨강 · 주황 · 노랑 · 초록 · 청록 · 파랑 · 보라 · 분홍으로 한 칸씩 밀었다 (`📒 부채`는 그대로 빨강, `5. 기존 문서`가 분홍)

## [0.2.6] - 2026-11-01

업그레이드: `uv tool upgrade lanternspec` → 프로젝트마다 `lantern upgrade` (새 스킬 `/l-ref` · `/l-domain`, 기획 양식 1.1.0, AGENTS.md 규칙을 새로 맞춘다) → 용어집 · 도메인 지식 폴더가 필요하면 `lantern scaffold init`

### 추가
- **참고 자료 들이기 (`/l-ref` · `lantern ref`)** — 사내 규칙 · 용어집 · 도메인 지식을 프로젝트 안(상대 경로)이든 밖(`~/…` · 절대 경로)이든 그대로 두고 절 단위로 색인한다. `lantern ref index <rules|terms|domain> <경로>`가 새로 생긴 · 바뀐 · 사라진 절을 보여 주고, `lantern ref read "<문서>#<절>"`이 그 절만 읽는다 (긴 절은 나눠 읽을 부분을 안내). `lantern ref check`는 제목이 없거나 급을 건너뛴 문서처럼 나눠 읽기 어려운 구조를 알린다. 밖의 자료는 경로 · 제목 · 색인까지 모두 `.lantern/`에만 두어 git에 올라가지 않는다
- **사내 규칙을 AGENTS.md로 (`lantern ref tag` · `rules` · `exclude`)** — 절마다 적용 범위(전체 · 영역 폴더 · 언어)와 강도(반드시 · 되도록)를 승인받으면, 안의 규칙은 맞는 루트 · 영역 `AGENTS.md`에 원문 그대로 들어간다 (길이 예산을 넘으면 "되도록" 규칙은 제목과 읽는 명령만 남긴다). 밖의 규칙은 `AGENTS.md`에 내용 없는 한 줄만 두고 `lantern ref rules <영역>`이 보여 주며, 대화 시작과 요약 직후 hook이 "반드시" 규칙을 다시 건넨다. 이 프로젝트에 맞지 않는 절은 `lantern ref exclude`로 뺀다
- **용어집과 쓰지 말 표현 (`lantern ref terms` · `glossary` · `term`)** — 프로젝트 용어집(`3. 현재 상태/용어집.md`)과 승인한 사내 용어를 한 표로 보여 주고, 같은 용어가 둘 다에 있으면 사내 것을 따른다. 용어마다 "쓰지 말 표현"을 두면 `lantern check`가 문서에서 그 말을 찾아 "'포스팅' — '채용 공고'로 쓰세요"처럼 알린다. 대화에서 용어의 뜻을 물으면 hook이 용어집의 뜻을 함께 건넨다
- **용어 후보 모으기 (`references.terms_detect`)** — 문서에 쓰인 말의 뜻을 물으면 후보로 모아 두고, 스킬 마무리(`lantern close`)와 `lantern ref terms`에서 용어집에 넣을지 묻는다 (`lantern ref candidate`로 넣거나 `--drop`으로 뺀다). 기본은 `auto`, `ask` · `manual`로 바꿀 수 있다
- **도메인 지식 (`📚 도메인 지식/` · `lantern ref domain` · `describe`)** — 법령 · 정책 · 업무 규칙 문서를 이 폴더에 넣으면 따로 등록하지 않아도 색인된다. 절마다 무엇 · 언제 읽나 · 핵심 용어 · 원문 필수 여부를 적어 두면, `lantern ref domain`이 AI가 고를 색인을 보여 주고 `도메인 지식 MOC.md`가 Obsidian에서 같은 색인을 보여 준다. 원문 필수 절은 읽을 때 📌 표시가 붙고, 요약 직후 hook이 오늘 읽은 도메인 지식을 다시 알려 준다
- **작업에 도메인 지식 연결 (`lantern ref attach`)** — `/l-plan`이 필요한 절을 골라 기획의 새 칸 "참고한 도메인 지식"에 링크로 남기고, `/l-task`가 절마다 쓰는 할 일을 정하며, `/l-design`은 연결된 절만 읽고 빠진 것이 있는지 한 번 묻는다. `/l-build`는 할 일을 시작할 때 그 할 일에 연결된 절만 읽는다 (`lantern ref domain --work W-012 --task T03`). 밖의 자료는 기획 문서에 적지 않고 `.lantern/`에만 둔다
- **`/l-domain` 스킬** — 작업 선로 밖의 질문이나 설계 판단이 도메인 규칙에 달렸을 때, AI가 스스로 색인에서 맞는 절을 찾아 그 절만 원문으로 읽는다

### 바뀜
- **기획 양식 1.1.0** — "참고한 도메인 지식" 칸이 더해졌다. 그 전 양식으로 만든 기획은 `lantern check`가 이 칸을 묻지 않고, 처음 연결할 때 칸이 끝에 생긴다
- **가져오기만 하는 CLAUDE.md를 지움** — `@AGENTS.md` 한 줄뿐인 `CLAUDE.md` · `.claude/CLAUDE.md`를 `lantern install` · `lantern upgrade`가 지운다. 그 파일이 있으면 Claude Code가 영역별 `AGENTS.md`를 읽지 않기 때문이다. 직접 쓴 내용이 있거나 `CLAUDE.local.md`가 있으면 그대로 둔다

## [0.2.5] - 2026-10-31

### 고침
- **영역 안의 폴더를 다시 묻지 않음** — 여러 앱을 묶는 폴더(예: `pnpm-workspace.yaml`이 있는 `frontend`)를 영역으로 정하면, 그 안의 앱(`frontend/apps/web`)을 더는 정하지 않은 후보로 묻지 않고 `lantern parts`에 "영역 frontend에 포함"으로 보여 준다. 그 영역의 근거도 "패키지 설정 파일이 더는 없음" 대신 자기 `package.json`으로 나온다
- **지운 하위 `AGENTS.md`를 더는 경고하지 않음** — 지웠지만 아직 커밋하지 않은 하위 `AGENTS.md`가 `lantern doctor` · `lantern upgrade`에서 "자동으로 전달되지 않습니다" 경고와 길이 예산 점검에 계속 나오던 문제를 고쳤다

## [0.2.4] - 2026-10-30

업그레이드: `uv tool upgrade lanternspec` → 프로젝트마다 `lantern upgrade` (`/l-init` 스킬 문구를 새로 맞춘다)

### 바뀜
- **`lantern parts` 설명을 쉬운 말로** — 영역을 "저장소 안의 하위 프로젝트(언어와 검사 명령이 따로인 폴더)"로 풀어, 실행하면 맨 위에 영역이 무엇이고 정하면 어떻게 되는지 먼저 보여 준다. "자기 도구" · "매니페스트" 대신 "패키지 설정 파일(pyproject.toml · package.json 등)"이라고 쓰고, 후보가 없을 때는 "나눌 필요 없이 루트 AGENTS.md 하나로 프로젝트 전체를 다룹니다"라고 알린다 (`--help` · `lantern doctor` · `lantern.yaml` 주석 · `/l-init`도 같은 말로)

## [0.2.3] - 2026-10-30

업그레이드: `uv tool upgrade lanternspec` → 프로젝트마다 `lantern upgrade` (스킬 · 에이전트 hook · AGENTS.md 규칙을 새로 맞춘다)

### 추가
- **폴더마다 자기 규칙 두기 (`lantern parts`)** — 루트 아래에 자기 매니페스트를 가진 폴더(예: `backend` · `frontend/apps/web`)를 후보로 찾아 보여 주고, `lantern parts add <폴더>` · `lantern parts ignore <폴더>`로 정한다 (`/l-init`은 후보가 둘 이상일 때 묻고, 정하지 않은 후보는 `lantern doctor`가 알린다). 영역이 둘 이상이면 폴더마다 그 언어의 컨벤션과 확인 명령이 든 `AGENTS.md` 블록이 생기고, 루트 `AGENTS.md`에는 컨벤션 대신 영역 지도가 들어간다 (하나 이하면 전과 같다)
- **하위 `AGENTS.md`를 직접 읽지 않는 도구에 영역 규칙 전달** — Claude Code는 하위 `AGENTS.md`를 직접 읽고, 그렇지 않은 Codex(`PreToolUse` hook으로 그 영역을 처음 고치기 직전)와 Antigravity(처음 고친 뒤 다음 호출, 그리고 압축 hook이 없어 매 호출마다 지금 어디까지 왔는지 짧은 안내)에는 hook이 그 영역의 `AGENTS.md`를 대화당 한 번 건넨다. 영역 폴더 바로 아래가 아닌 다른 하위 `AGENTS.md`가 있으면 어느 도구가 읽지 못하는지 `lantern doctor`와 `lantern upgrade`가 알려 준다
- **`AGENTS.md` 길이 예산 점검** — 설치한 AI 도구가 끝까지 읽는 한도(Claude Code 200줄 권장 · Codex 32KiB · Antigravity 파일당 24,000바이트, Codex hook이 더하는 문맥 한도는 8,000토큰으로 높임)에 여유를 둔 예산과 루트 · 하위 `AGENTS.md`를 비교해 `lantern doctor`가 보여 주고, 넘으면 LanternSpec 블록과 직접 쓴 글이 각각 얼마인지 알려 준다 (`lantern upgrade`도 멈추지 않고 같이 알린다)

## [0.2.2] - 2026-10-30

업그레이드: `uv tool upgrade lanternspec` → 프로젝트마다 `lantern upgrade` (새 스킬 `/l-resume`을 설치하고, `.lantern/.gitignore`에 대화 기록 폴더를 더한다)

### 추가
- **지난 대화 이어 가기 (`/l-resume` · `lantern resume`)** — Claude Code · Codex · Antigravity 중 어느 도구에서 하던 대화든, 중간에 끊겼든 정상으로 끝났든, 멈춘 곳(마지막 요청 · AI의 마지막 말 또는 하던 일 · 고친 파일 · 커밋 안 된 변경 · 진행 중인 작업)을 보여 주고 이어 간다. 대화 기록 파일의 위치는 hook이 대화마다 적어 두므로 찾을 필요가 없다. 끊긴 대화는 "⚠ 끊김"으로 표시되고, 기본은 끝부분만 보여 주며 `--more`로 더 앞을 읽는다. 이 버전으로 업그레이드한 뒤에 연 대화부터 기록된다

### 고침
- `.lantern/.gitignore`가 처음 만들어질 때만 쓰여, 새 버전이 더한 개인 기록 폴더가 git에 잡힐 수 있던 문제 — 이제 빠진 항목을 더한다

## [0.2.1] - 2026-10-30

### 바뀜
- **문서를 옮긴 뒤의 안내** — `lantern upgrade --apply`가 옮기기 커밋을 한 뒤 이어지는 갱신(템플릿 · MOC · 설정)으로 바뀐 문서가 있으면, 몇 개인지 알리고 확인 후 커밋하라고 안내한다
- **템플릿이 조금 바뀌었을 때의 안내** — `lantern check`와 `lantern template outdated`가 "새 칸이 생겼다"고 단정하지 않고, 무엇이 바뀌었는지 양식의 '변경 기록' 칸을 보라고 안내한다
- **Antigravity 1.4.10** — hook 형식이 그대로인 것을 확인해, `lantern doctor`가 1.4.10을 확인된 버전으로 본다

## [0.2.0] - 2026-10-30

**옮기는 법:** 현재 상태 폴더의 구조가 바뀌었다 (`규칙 · 결정 기록/` → `규칙/` · `결정 기록/`, `배포` · `서버 배포 · 운영` → `배포 · 운영/`, `작업 단위 기록` → `작업 나누기 기준`). `uv tool upgrade lanternspec` 뒤 프로젝트마다 `lantern upgrade`로 옮길 문서를 확인하고 `lantern upgrade --apply`. 문서에 커밋하지 않은 변경이 있으면 먼저 커밋한다 (local 모드에서 문서를 한 번도 커밋하지 않았다면 `docs/` 안에서 먼저 커밋).

업그레이드: `uv tool upgrade lanternspec` → 프로젝트마다 `lantern upgrade` (스킬 · 규칙 · 템플릿 · Obsidian 스니펫을 새로 맞춘다)

### 추가
- **문서 위치 맞추기** — `lantern upgrade`가 문서를 frontmatter id로 알아보고, 지금 구조와 다른 곳에 있으면 옮길 목록을 보여 주고 멈춘다. `lantern upgrade --apply`는 git으로 옮기고(이력 유지), 깨질 링크와 옛 템플릿 이름을 고치고, 커밋 하나로 남긴다. 어느 옛 버전의 구조에서도 동작한다
- **AI 도구 점검** — `lantern doctor`가 설치한 AI 도구마다 버전(확인된 버전보다 낮거나 높은지), hook이 실제로 실행되는지, hook 입력에 빠진 값이 있는지 알려 준다
- **Obsidian 폴더 · 파일 아이콘** — 플러그인 없이 CSS 스니펫만으로 하위 폴더와 파일 앞에 아이콘이 붙고, 단계 상자가 폴더 전체를 감싼다

### 바뀜
- **현재 상태 폴더 정리** — `규칙/`(협업 규칙 · 개발 원칙 · 작업 나누기 기준), `결정 기록/`(ADR), `배포 · 운영/`(배포 · 서버 배포 · 운영)으로 나뉜다
- **작업 단위 기록 → 작업 나누기 기준** — 이름을 바꾸고 `규칙/`으로 옮겼다
- **작업 단위 선택지** — `/l-plan`이 "작업 하나 = 목적 하나"를 기준으로 새 작업 · 기존 작업에 넣기 · 나눠 담기 중에서 추천한다. 나눠 담기는 조각마다 어디로 갈지 이유와 함께 보여 준다. 할 일 10개 기준은 `/l-task` · `할 일` 양식에서도 없앴다
- **CLAUDE.md를 만들지 않음** — Claude Code 2.1.277+가 AGENTS.md를 직접 읽는다. 이미 있는 CLAUDE.md는 그대로 두고 `@AGENTS.md`만 넣는다(`.claude/CLAUDE.md`에는 `@../AGENTS.md`). CLAUDE.md 때문에 하위 AGENTS.md가 읽히지 않거나 `CLAUDE.local.md`가 있으면 `lantern doctor`가 알린다
- **보고서 요약 칸 이름** — "팀장 보고 3줄" → "3줄 요약"

### 고침
- local 모드에서 `lantern legacy adopt`로 옮긴 문서의 git 이력이 끊기던 문제

## [0.1.2] - 2026-10-29

업그레이드: `uv tool upgrade lanternspec` → 프로젝트마다 `lantern upgrade` (스킬 · 규칙 · AGENTS.md 블록을 새로 맞춘다)

### 추가
- **영어 지원** — `lantern install --language en`으로 스킬 · 템플릿 · 규칙 · 선택지 이름 · 폴더 이름, 명령 출력과 만들어지는 문서(MOC · 보고 · 부채 현황 · 개발 원칙 등)가 모두 영어로 나온다. 언어는 처음 설치할 때 정하고, `lantern.yaml`에 적힌 뒤에는 바뀌지 않는다
- **코드 주석 언어** — `lantern.yaml`의 `project.comment_language`(ko | en)로 문서와 코드 주석의 언어를 따로 정한다. 비우면 문서 언어를 따른다. `/l-init`이 묻고, AGENTS.md의 개발 원칙과 `개발 원칙.md`가 이 값을 따른다
- **보호 칸** — lantern이 읽고 써 넣는 칸(예: 기록의 "지금 상황")의 제목을 바꾸거나 지워도 다시 넣지 않는다. 그 기능만 건너뛰고 `lantern check`가 "일부러 바꾸셨나요?"라고 묻는다. 답은 새 명령 `lantern sections list|rename|off|on`으로 남기고, 목록은 `0. 템플릿/_meta/보호 칸.md`에 있다

### 바뀜
- **설치 안내** — lantern 명령이 없을 때 `/l-init`과 `lantern doctor`가 README와 같은 `uv tool install lanternspec`을 안내한다
- **문서를 원격에 안 올리는 설정** — `/l-init`이 `lantern docs-mode local`을 실행하기 전에, main에 설정 파일 3개를 커밋한다고 한 줄로 먼저 알린다
- **출력 문구** — 명령 출력 · 스킬 · 규칙에 남아 있던 기획 문서 번호를 지우고, 하는 일을 말로 적었다
- **질문 · 아이디어 알아채기** — 대화 중 기술 질문과 아이디어를 영어 표현으로도 알아본다("what is X", "how does X work", "I'd like to" 등)

### 고침
- Rust · Swift 컨벤션의 패키지 안내 글이 쉼표에서 잘리던 문제

## [0.1.1] - 2026-10-28

업그레이드: `uv tool upgrade lanternspec` → 프로젝트마다 `lantern upgrade` (스킬 · AGENTS.md 규칙 · Obsidian 설정을 새로 맞춘다)

### 추가
- **Obsidian 볼트 설정** — `docs/`를 Obsidian으로 열면 문서 종류마다 그 종류의 상태 · 종류 · 주제만 고르는 메뉴(Metadata Menu, `enums.yaml`에서 만들어짐), 문서 단계별 폴더 색, callout · 인용문 모양이 적용된다. 이미 있던 `.obsidian` 설정은 그대로 둔다
- **`lantern obsidian plugins`** — 권장 플러그인(Dataview · Metadata Menu)의 최신 공식 배포 파일을 받는다. `/l-init`이 받을지 묻는다. 플러그인 코드와 창 배치는 git에 올라가지 않는다
- **설치 뒤 안내** — `lantern install`이 AI 도구를 여는 명령과 `/l-init`을 부르는 법을 알려 주고, 이 컴퓨터에 있지만 설정하지 않은 AI 도구가 있으면 `--tools`로 더하는 법을 알려 준다

### 바뀜
- **`/l-init` 질문** — 질문 하나에 결정 하나만 담는다. 지식 저장소는 종류만 먼저 묻고 경로 · 쓰기 방식 · 주제 폴더는 따로 묻는다. 경로 · 이름은 후보를 찾아 선택지로 낸다
- **백엔드 질문** — "서버가 필요한가" 대신 "서버 코드를 직접 쓰는가"로 묻는다 (AWS · GCP · Vercel에 띄워도 직접 만듦, Supabase · Firebase는 외부 서비스)
- **프로젝트 정의서 인터뷰** — 사용자와 목표는 AI가 만든 후보에서 고른다. 목표는 "나중에 정하기"를 고를 수 있다 (열린 질문으로 남음)
- **AI가 말하는 방식** — AGENTS.md 블록에 두 가지 규칙을 더했다: 사용자에게는 `project.language`(한국어)로 말한다, "직접 입력" 같은 빈 선택지를 만들지 않는다
- **부채 카드 "영역" → "주제"** — 화면에 보이는 이름만 바뀐다. 저장 키(`area`)와 `--area` 옵션은 그대로
- **명세 번호 대신 이름** — 설치 출력 · git hook 경고 · 에이전트 hook 메시지 · `lantern.yaml` 주석 · 스킬에서 `H-4~H-10` 같은 내부 번호를 없애고 무엇을 검사하는지로 부른다 (커밋 메시지 · 스키마 기록 · 문서 양식 · 기술 질문 · 아이디어)

### 고침
- `/l-init` 마무리 보고가 영어로 나오던 문제
- 터미널에서 기존 프로젝트 아이콘(🏚)이 뒤 글자를 덮던 문제 — 🏠으로 바꿈

## [0.1.0] - 2026-10-27

첫 배포.

### 추가
- **`lantern` CLI** — 형식은 스크립트가 맡는다: 문서 만들기(`scaffold`) · ID 발급 · frontmatter · 양식 검사(`check`) ·
  MOC 지도(`map`) · 보고(`report` · `status`) · 문서와 코드가 맞는지 확인(`scan` · `sync`) · 설치 점검(`doctor`)
- **스킬 13개** — `/l-init` · `/l-idea` · `/l-plan` · `/l-design` · `/l-task` · `/l-build` · `/l-learn` · `/l-report` ·
  `/l-template` · `/l-check` · `/l-sync` · `/l-map` · `/l-adr`. 스킬 원본 한 벌을 `lantern.yaml` 값으로 채워 도구마다 설치
- **AI 도구 3종** — Claude Code · Codex · Antigravity CLI에 스킬 · `AGENTS.md` 규칙 · 에이전트 hook · MCP 서버를 설치
  (`lantern install` · `lantern upgrade`, 사용자가 고친 파일은 덮어쓰지 않음)
- **문서 양식 24종** — 프로젝트 성격(신규/기존 · 인원 · 화면 · 서버 · 지식 저장소)에 따라 켜지는 문서가 정해진다.
  양식 버전 관리 · 다듬기 · 옮기기(`template`), 상태 · 종류 이름은 `enums.yaml` 한 곳에서 (`enums rename`)
- **작업 흐름** — 아이디어 → 기획 → 설계(승인 게이트 · DBML · 화면 시안) → 할 일(의존 · 병렬 `[P]`) → 구현(작업 브랜치 ·
  worktree · 증거 기록 · 현재 상태 반영)
- **모르는 기술 관리** — 지식 저장소 연결기(Obsidian · 일반 Markdown 폴더)와 부채 장부
  (이해 · 역량 · 기술), MCP 서버(`lantern mcp`)
- **문서와 코드가 어긋나지 않게** — git hook(작업 ID · 스키마 기록 · 양식 · 문서 저장 방식), 에이전트 hook(대화 시작 요약 · 문서 쓰면
  바로 검사 · 실행 기록 · 동기화 권유 · 대화 압축 전 진행 상황 저장 · 기술 질문 · 아이디어 감지), GitHub Actions CI
  (`install --ci`: 언어별 도구 준비 포함)
- **문서 저장 방식** — 코드와 함께 올리기(shared) 또는 원격에 올리지 않기(local, `docs-mode`)
- **개발 원칙 · 코드 컨벤션** — 프로젝트 종류 · 바깥 연결 · 규모로 설계 원칙을, 언어(Python · TypeScript · Swift ·
  Rust · Go)와 규모로 코드 컨벤션을 기준표대로 골라 `AGENTS.md`와 `개발 원칙.md`에 넣는다 (`principles`, `lint`)
- **작업 방식 · 평가** — 하네스 · 루프 · 그래프 추천(`harness suggest`), 실행 기록으로 스킬 · 모델 · 설정 비교(`eval`)

[Unreleased]: https://github.com/Jungjihyuk/LanternSpec/compare/v0.6.5...HEAD
[0.6.5]: https://github.com/Jungjihyuk/LanternSpec/compare/v0.6.4...v0.6.5
[0.6.4]: https://github.com/Jungjihyuk/LanternSpec/compare/v0.6.3...v0.6.4
[0.6.3]: https://github.com/Jungjihyuk/LanternSpec/compare/v0.6.2...v0.6.3
[0.6.2]: https://github.com/Jungjihyuk/LanternSpec/compare/v0.6.1...v0.6.2
[0.6.1]: https://github.com/Jungjihyuk/LanternSpec/compare/v0.6.0...v0.6.1
[0.6.0]: https://github.com/Jungjihyuk/LanternSpec/compare/v0.5.2...v0.6.0
[0.5.2]: https://github.com/Jungjihyuk/LanternSpec/compare/v0.5.1...v0.5.2
[0.5.1]: https://github.com/Jungjihyuk/LanternSpec/compare/v0.5.0...v0.5.1
[0.5.0]: https://github.com/Jungjihyuk/LanternSpec/compare/v0.4.0...v0.5.0
[0.4.0]: https://github.com/Jungjihyuk/LanternSpec/compare/v0.3.3...v0.4.0
[0.3.3]: https://github.com/Jungjihyuk/LanternSpec/compare/v0.3.2...v0.3.3
[0.3.2]: https://github.com/Jungjihyuk/LanternSpec/compare/v0.3.1...v0.3.2
[0.3.1]: https://github.com/Jungjihyuk/LanternSpec/compare/v0.3.0...v0.3.1
[0.3.0]: https://github.com/Jungjihyuk/LanternSpec/compare/v0.2.10...v0.3.0
[0.2.10]: https://github.com/Jungjihyuk/LanternSpec/compare/v0.2.9...v0.2.10
[0.2.9]: https://github.com/Jungjihyuk/LanternSpec/compare/v0.2.8...v0.2.9
[0.2.8]: https://github.com/Jungjihyuk/LanternSpec/compare/v0.2.7...v0.2.8
[0.2.7]: https://github.com/Jungjihyuk/LanternSpec/compare/v0.2.6...v0.2.7
[0.2.6]: https://github.com/Jungjihyuk/LanternSpec/compare/v0.2.5...v0.2.6
[0.2.5]: https://github.com/Jungjihyuk/LanternSpec/compare/v0.2.4...v0.2.5
[0.2.4]: https://github.com/Jungjihyuk/LanternSpec/compare/v0.2.3...v0.2.4
[0.2.3]: https://github.com/Jungjihyuk/LanternSpec/compare/v0.2.2...v0.2.3
[0.2.2]: https://github.com/Jungjihyuk/LanternSpec/compare/v0.2.1...v0.2.2
[0.2.1]: https://github.com/Jungjihyuk/LanternSpec/compare/v0.2.0...v0.2.1
[0.2.0]: https://github.com/Jungjihyuk/LanternSpec/compare/v0.1.2...v0.2.0
[0.1.2]: https://github.com/Jungjihyuk/LanternSpec/compare/v0.1.1...v0.1.2
[0.1.1]: https://github.com/Jungjihyuk/LanternSpec/compare/v0.1.0...v0.1.1
[0.1.0]: https://github.com/Jungjihyuk/LanternSpec/releases/tag/v0.1.0
