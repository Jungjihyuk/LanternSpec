<div align="center">

<img src="https://raw.githubusercontent.com/Jungjihyuk/LanternSpec/main/assets/Banner_ko.png" alt="LanternSpec — 모르는 것은 밝히고, 걸어온 길은 보여 준다. AI 에이전트 협업을 위한 명세 주도 개발 프레임워크" width="100%">

<a href="https://pypi.org/project/lanternspec/"><img src="https://img.shields.io/pypi/v/lanternspec?label=release&color=007ec6" alt="PyPI release"></a>
<a href="https://github.com/Jungjihyuk/LanternSpec"><img src="https://img.shields.io/github/stars/Jungjihyuk/LanternSpec?style=social" alt="GitHub Stars"></a>
<a href="https://github.com/Jungjihyuk/LanternSpec/blob/main/LICENSE"><img src="https://img.shields.io/badge/license-MIT-97ca00" alt="license MIT"></a>
<img src="https://img.shields.io/badge/python-3.12%2B-007ec6" alt="python 3.12+">

[English](https://github.com/Jungjihyuk/LanternSpec/blob/main/README.md) · **한국어**

[Obsidian 시각화](#obsidian에서-한눈에-보기) · [설치](#설치) · [빠른 시작](#빠른-시작) · [스킬](#흐름과-스킬) · [SDD 도구 비교](#다른-sdd-도구와-비교) · [CLI](#cli-한눈에)

</div>

---

AI에게 일을 맡겨도 무엇을 · 왜 · 어떻게 만들었는지 사람이 끝까지 따라갈 수 있게 한다.

- 📄 **익숙한 문서로 남긴다** — 아이디어 → 기획서 → 설계서 → 할 일 → 코드, 팀이 이미 아는 문서 양식 그대로
- 🏮 **모르는 것을 밝힌다** — AI가 쓴 기술 중 모르는 것을 내 지식 저장소와 비교해 복습할 것 · 새로 배울 것을 알려 준다
- 📈 **걸어온 길을 보여 준다** — 칸반 · 타임라인 · 현황 보고 · 부채 현황을 Obsidian에서 한눈에 본다

## Obsidian에서 한눈에 보기

`docs/` 폴더를 Obsidian 보관함으로 열면, 별도 대시보드 서비스 없이도 프로젝트의 흐름 · 일정 · 학습 부채가 살아 있는 화면으로 열린다. 아래 화면들은 하나의 예시 프로젝트(구독 결제 · 감사 로그 병렬 구현 시나리오)를 기준으로 렌더링한 모습이다.

### 1. 칸반 (`Lantern Kanban`) — 작업 단계 · 실행 중인 AI · 사람 승인 게이트

<img src="https://raw.githubusercontent.com/Jungjihyuk/LanternSpec/main/assets/Obsidian_Kanban_ko.png" alt="Obsidian Lantern Kanban — 기획 · 설계 · 할 일 · 구현 · 완료 열에 작업 카드가 놓여 있고, 구현 중인 AI 모델명, 설계 승인 대기, 사람 확인 대기, 완료 작업 시간과 접힌 지난 날짜가 한눈에 보인다." width="100%">

- **흐름이 보이는 5개 열** — 기획 → 설계 → 할 일 → 구현 → 완료. 카드를 누르면 그 작업의 할 일 표가 창으로 열린다 (읽기 전용).
- **지금 누가 일하는지** — 구현 중인 작업 카드에는 실행 중인 할 일과 AI 모델명(`claude-opus-4-6`, `gpt-5.3-codex` 등)이 함께 표시된다.
- **사람이 개입할 지점만 강조** — 설계 승인 대기(빨강), 확인 필요 · 화면 확인 대기(주황) 배지가 붙어 멈춘 지점을 바로 찾는다.
- **완료 열 자동 정리** — 완료 작업의 소요 시간을 막대로 보여 주고, 처음에는 4개까지만 펼친다(넘치는 날은 `N개 더 ▸`). 지난 날은 오래될수록 일 → 주 → 월 → 분기 → 년으로 묶여 한 줄로 접히고(`11월 23일 – 11월 29일 · 2개 · 1시간 ▸`), 누르면 트리로 펼쳐진다. 묶는 단위는 직접 고를 수도 있다.
- **Obsidian 없이도 보기** — 같은 칸반이 `.lantern/kanban.html` 파일 하나로도 만들어진다. 브라우저나 AI 앱의 브라우저 창(예: Hide)에서 열면 된다. 작업이 바뀔 때마다 다시 만들어지니 새로고침하면 되고, git에는 올라가지 않는다.

### 2. 타임라인 (`Lantern Timeline`) — 단계별 막대 · 실제 소요 시간 · 끌어다 일정 잡기

<img src="https://raw.githubusercontent.com/Jungjihyuk/LanternSpec/main/assets/Obsidian_Timeline_ko.png" alt="Obsidian Lantern Timeline — 작업별 기획·설계·할 일·구현 단계 막대, 진행 중 빗금 막대, 선후 관계 화살표, 쉰 시간 접기, 오른쪽 날짜 미정 칸의 칩이 보인다." width="100%">

- **작업별 단계 막대와 실제 시간** — 기획 · 설계 · 할 일 나누기 · 구현이 각각 언제 얼마나 걸렸는지 색 막대로 보여 준다. 끝난 할 일 옆에는 실제 걸린 시간이 붙고, 진행 중인 할 일은 빗금 막대로 현재 시각 선까지 이어진다.
- **5분 ~ 1시간 단위 자동 조절 · 쉰 시간 접기** — AI가 몇 분 만에 끝내는 작업도 계단처럼 읽히고, 작업이 없던 공백 시간은 `⋯ 15시간 ⋯`처럼 빗금 띠로 접힌다. 보이는 기간보다 앞에서 끝난 작업은 `이전 작업 N개 ▸` 한 줄로 접혀, 작업이 늘어도 세로로 길어지지 않는다.
- **선후 관계와 끌어다 일정 잡기** — `[먼저::]` 의존성은 화살표로 이어지고, 아직 날짜가 없는 할 일은 오른쪽 **날짜 미정** 칸에 크기(`T05 · 1h`)와 함께 대기한다. 날짜 위로 끌어다 놓거나 막대 양 끝을 늘이면 `할 일.md`의 `[시작 예정::]` · `[마감 예정::]`에 바로 저장된다.
- **Obsidian 없이도 보기** — 칸반처럼 `.lantern/timeline.html` 파일 하나로도 만들어진다. 이 파일은 보기 전용이라, 일정을 끌어서 바꾸는 것은 Obsidian에서 한다.

### 3. 현황 보고 & 부채 현황 — 3줄 요약과 🧠 이해 · 🛠 역량 · 🧱 기술 부채

<img src="https://raw.githubusercontent.com/Jungjihyuk/LanternSpec/main/assets/Obsidian_Report_Debt_ko.png" alt="Obsidian 현황 보고 및 부채 현황 — 한눈에 보기, 3줄 요약, 지난 보고 대비 변화, 이해·역량·기술 부채 주제별 매트릭스, 다시 물은 순 열린 부채 카드 표가 보인다." width="100%">

- **현황 보고 한 장으로 복귀 (`현황.md`)** — 진행 중 작업 수, 할 일 완료율, 설계 승인 대기, 문서-코드 어긋남, 3줄 요약, 지난 보고 대비 변화를 맨 위에서 바로 확인한다.
- **세 종류의 부채를 한 표에 (`부채 현황.md`)** — AI 협업 중 놓치기 쉬운 빚을 **🧠 이해 부채**(알지만 내 것이 아닌 기술) · **🛠 역량 부채**(직접 해 보지 못한 기술) · **🧱 기술 부채**(코드의 빚)로 나누어 주제별로 집계하고, 0이 아닌 셀을 강조해 보여 준다.
- **지식 저장소와 맞물린 학습 추적** — 열린 카드는 많이 물은 순으로 정렬되며, 상태(`🌱 처음` · `🤔 되물음` · `✍️ 연습 중`)와 연결된 지식 저장소 노트를 바로 열어 복습하거나 연습 과제로 이어 갈 수 있다.

<details>
<summary><b>Obsidian 설정 · 권장 플러그인 설치 방법</b></summary>

`docs/` 폴더를 Obsidian에서 보관함으로 열면 기본 스타일(`docs/.obsidian/`)이 이미 들어 있다.

```bash
lantern obsidian plugins     # Dataview · Metadata Menu · Excalidraw 공식 배포 다운로드 + 내장 Lantern Timeline · Lantern Kanban 설치
```

- **폴더 색 · 아이콘 · callout · 모드 버튼** — 단계별 폴더 색과 아이콘이 적용되고, 읽기/편집 모드 버튼이 현재 모드를 그대로 보여 준다. 어떤 테마 위에서도 동작한다.
- **표처럼 보이는 `할 일.md`** — 원본 파일은 할 일 한 줄 그대로 유지하면서, Obsidian에서는 이름이 왼쪽에, 크기 · 먼저 · 기준이 오른쪽 열에 맞춰 보인다.
- **상태 · 종류 선택 메뉴** — Metadata Menu 선택지가 `enums.yaml`에서 자동 생성된다.
- **다이어그램을 Obsidian에서 고치기** — Excalidraw로 `.excalidraw` 파일을 바로 열어 고친다. 그림 파일이 비거나 깨지면 `lantern check`가 알리고, git에 있는 마지막 온전한 그림을 되살리는 명령을 보여 준다. 그래서 그림은 자주 커밋해 두는 것이 좋다.
- **플러그인 없이도 동작** — 처음 열 때 커뮤니티 플러그인(제한 모드 해제)을 켜면 위 화면이 활성화되고, 원하지 않는 보기를 끄면 일반 Markdown 표와 Mermaid 차트로 그려진다. 플러그인 코드와 창 배치(`workspace.json`)는 git에 올라가지 않고 설정만 공유되므로 팀원은 같은 명령 한 번이면 된다.

</details>

## 설치

필요한 것: Python 3.12 이상 · git · [uv](https://docs.astral.sh/uv/)

```bash
uv tool install lanternspec      # lantern 명령 설치
cd my-project
lantern install                  # 이 프로젝트에 스킬 · 규칙 · hook 설치 (기본 Claude Code)
```

그다음 AI 도구 안에서 `/l-init`을 부른다 (Codex는 `$l-init`).

- **언어:** 문서 · 스킬 · 규칙 · CLI 메시지는 한국어(기본)와 영어(`--language en`)를 모두 지원한다. 처음 설치할 때 정하고 `lantern.yaml`에 남는다.
- **여러 AI 도구를 함께 쓸 때:** `lantern install --tools claude,codex,antigravity`
- **스킬은 프로젝트 폴더에 들어간다:** 플러그인이 아니라 프로젝트 안에 직접 써 넣는다. 그래서 `/l-init`처럼 접두어 없이 불리고, git으로 팀원과 그대로 공유된다.
- **새 버전이 나오면:** `uv tool upgrade lanternspec` → `lantern upgrade`. 문서 폴더 구조가 바뀐 버전이면 옮길 문서를 먼저 보여 주고 멈춘다 — 확인한 뒤 `lantern upgrade --apply`를 실행한다 (git으로 옮겨 이력이 이어지고, 링크도 고치고, 커밋 하나로 남긴다).

## 빠른 시작

```text
/l-init                       질문에 답한다 → lantern.yaml · docs/ · 프로젝트 정의서 초안 · 개발 원칙
/l-idea 다크 모드 지원           떠오른 생각을 바로 기록 → 1. 아이디어/IDEA-001
/l-plan IDEA-001              무엇을 · 왜 · 수락 기준 → 2. 작업/W-001 …/기획.md
/l-design W-001               어떻게 — 바뀌는 구조 · 화면 · 데이터만, 사람이 승인
/l-task W-001                 순서 있는 할 일 목록
/l-build W-001                구현 → 테스트 → 할 일마다 커밋, 증거로 보고 → 끝나면 현재 상태에 반영
/l-pr                         변경을 PR로 올리기 (브랜치 방식에 맞게, PR을 쓸 때)
/l-report                     칸반 · 타임라인 · 부채 · 3줄 요약
```

문서 번호는 `lantern`이 차례로 붙인다.

| 번호 | 뜻 |
|---|---|
| `IDEA-001` | 1번 아이디어 |
| `W-001` | 1번 작업 (기획부터 구현까지 한 묶음) |
| `W-001-T02` | 1번 작업의 2번째 할 일 |
| `D-001` · `ADR-001` | 부채 카드 · 결정 기록 |

### 상황을 확인하는 명령

| 명령 | 언제 쓰나 |
|---|---|
| `lantern status` | 다시 일을 시작할 때 — 진행 중인 작업, 다음 할 일, 아직 답하지 않은 질문을 세 줄로 보여 준다 |
| `lantern doctor` | 설치한 직후나 무언가 이상할 때 — 설치 · 설정 · 폴더 구조가 `lantern.yaml`과 맞는지, 설치한 AI 도구의 버전과 hook이 도는지 점검한다 |
| `lantern --help` | 명령 이름이 기억나지 않을 때 — 명령마다 옵션은 `lantern <명령> --help` |

## 흐름과 스킬

이 문서에 나오는 개념의 뜻과 쓰이는 곳은 [개념 사전](https://github.com/Jungjihyuk/LanternSpec/blob/main/CONCEPTS.ko.md)에 모아 두었다. LanternSpec 자체를 고치려면 흐름 · 폴더 · 기준을 왜 이렇게 정했는지 적은 [설계 근거](https://github.com/Jungjihyuk/LanternSpec/blob/main/RATIONALE.ko.md)를 먼저 본다.

<img src="https://raw.githubusercontent.com/Jungjihyuk/LanternSpec/main/assets/Workflow_ko.png" alt="LanternSpec 작업 흐름 — 처음 한 번 /l-init, 그 뒤 작업마다 /l-idea → /l-plan → /l-design → /l-task → /l-build, 끝나면 현재 상태에 합친다. 모르는 기술이 나오면 /l-learn이 지식 저장소와 비교하고 부채 카드를 프로젝트에 기록한다. 언제든 /l-report." width="100%">

### 핵심 흐름 (이 6개만으로 처음부터 끝까지 동작한다)

| 스킬 | 하는 일 | 남는 문서 |
|---|---|---|
| `/l-init` | 앞 답에 따라 필요한 질문(신규/기존 · 인원 · 프로젝트 종류 · 서버 · 지식 저장소 · 디자인 도구 · 기술 선택 등)으로 문서 구조와 개발 원칙, 브랜치 방식을 정한다 | `lantern.yaml`, `docs/`, 프로젝트 정의서, MOC, 개발 원칙 |
| `/l-idea` | 대화 속 생각을 원문 + 정리본으로 바로 기록 — 유형(기능 · 개선 · 버그 · 실험 · 기술 검토)마다 양식이 있고, 끝난 뒤 결과를 채운다 | `1. 아이디어/IDEA-001 …` |
| `/l-plan` | 무엇을 · 왜 — 작업 폴더와 수락 기준 | `2. 작업/W-001 …/기획.md` |
| `/l-design` | 어떻게 — 바뀌는 구조 · 다이어그램(복잡한 로직) · 화면 · 데이터(DBML)만, 와이어프레임, 승인 게이트 | `설계.md`, `다이어그램/`, `화면/`, ADR |
| `/l-task` | 순서 있는 할 일 목록 (크기 `15m · 1h · 4h · 8h` · 수락 기준 · 의존 · 조사 할 일) | `할 일.md` |
| `/l-build` | 구현 → 테스트 → 할 일마다 커밋, **증거로** 보고, 화면은 직접 열어 확인, (설정 시) 독립 검토 후 현재 상태에 반영 | 코드, `기록.md` |

<details>
<summary><b>보조 · 확장 스킬 14개 보기 (배움 · 참고 · 점검 · 보고 · 협업 · 이주)</b></summary>

#### 배움 · 참고 자료
| 스킬 | 하는 일 | 남는 문서 |
|---|---|---|
| `/l-learn` | 모르는 기술을 지식 저장소와 비교 → 🟢 · 🟡 · 🔴, 부채 카드 · 학습 노트 초안 | `📒 부채/카드/D-001 …` |
| `/l-ref` | 사내 규칙 · 용어집 · 도메인 지식을 들여와 절 단위로 색인하고, 절마다 쓰임을 승인받는다 | 색인, `AGENTS.md`의 사내 규칙, `용어집.md` |
| `/l-domain` | 도메인 규칙이 필요할 때 색인에서 맞는 절만 찾아 원문으로 읽는다 | (기획의 "참고한 도메인 지식") |
| `/l-adr` | 되돌리기 어려운 결정 기록 | `결정 기록/ADR-001 …` |

#### 보고 · 점검 · 이어 가기
| 스킬 | 하는 일 | 남는 문서 |
|---|---|---|
| `/l-report` | 칸반 · 타임라인 · 도메인 · 추적 · 부채 · 문서-코드 어긋남 · AI 작업 평가(`eval`) + 3줄 요약 | `4. 운영 기록/보고/현황.md` |
| `/l-check` | 양식 검사 (필수 칸 · 값 · 링크 · 버전 · ID · 길이 · 시각) | — |
| `/l-sync` | 문서와 코드가 다른 곳을 찾아 맞추기 | — |
| `/l-map` | MOC(문서 지도) 갱신 | `개발문서 MOC.md` |
| `/l-resume` | 지난 대화 이어 가기 — 어느 AI 도구에서 하던 대화든, 중간에 끊겼어도 멈춘 곳부터 | — |

#### 협업 · 병렬 작업 · 양식 · 이주
| 스킬 | 하는 일 | 남는 문서 |
|---|---|---|
| `/l-pr` | 브랜치 방식에 맞는 방향으로 제목 · 본문을 쓰고, 확인받은 뒤 PR을 만든다 (합치지는 않는다) | — |
| `/l-parallel` | 여러 작업을 동시에 시작하기 전에 함께 정할 것 · 순서를 점검하고, 정한 것을 ADR로 남긴 뒤 작업마다 worktree를 연다 | ADR |
| `/l-finish` | 동시 작업이 끝나면 기준 폴더에서 사람 확인을 모으고, 하나씩 합친 뒤 현재 상태 · 보관 · 보고를 한 번에 한다 | 현재 상태, `보관/` |
| `/l-template` | 양식 만들기 · 다듬기 · 옮기기 (내용은 잃지 않음) | `0. 템플릿/…` |
| `/l-migrate` | 다른 도구(OpenSpec)의 변경을 보관된 작업 · 진행 중 작업 · 아이디어로 옮긴다 (원본은 보관, 미리보기 뒤 승인) | `2. 작업/` · `1. 아이디어/` |

</details>

### 이렇게 동작한다
- **형식은 스크립트가, 내용은 AI가.** 번호 · 파일 · 폴더 · 검사 · 상태 바꾸기는 모두 `lantern` 명령이 하고, AI는 내용만 쓴다.
- **문서는 늘 양식에서 만든다.** AI는 양식의 `{{빈칸}}`만 채우고, 칸 구조를 바꾸면 바로 경고한다.
- **끝날 때 같은 마무리를 한다.** 문서를 바꾼 스킬은 `lantern close <스킬>`로 검사 → 지도 갱신 → 현황 갱신 → 실행 기록을 남긴다. `/l-plan` · `/l-design` · `/l-task` · `/l-adr`은 작업 문서를 자동 커밋할 수 있다 (`docs.commit: auto | manual`).
- **쓰기 전에 보여 준다.** 설계와 현재 상태 반영은 요약을 보여 주고 승인받는다 (`/l-idea`만 바로 기록).
- **지식 저장소는 읽기만 한다.** 노트를 쓰는 것은 승인받은 뒤에만.

## 문서 구조

문서는 작업마다 한 폴더에 모아 두고, MOC(문서 지도)에서 단계별로 모아 본다.

```text
docs/
├─ 개발문서 MOC.md        지도 + 단계별 보기 (lantern map이 표시 안쪽을 다시 씀)
├─ 0. 템플릿/              사람이 다듬어 가는 글 구조 · _meta/enums.yaml (상태 · 종류 이름의 유일한 출처)
├─ 1. 아이디어/            새 아이디어 · 검토 중 (나머지는 작업 중/ · 완료/ · 보류/ … 상태 폴더로 자동 분류)
├─ 2. 작업/W-001 …/        기획 · 설계 · 할 일 · 기록 — 일하는 동안 고치는 곳은 여기뿐
│   └─ 보관/               완료된 작업 보관
├─ 3. 현재 상태/           지금 시스템의 모습 — 작업이 끝날 때만 승인 후 갱신
│   └─ 규칙/ (기술 선택 기준 · 할 일 나누기 기준 · 저장소 파일 규칙 · 디자인 시스템 · 개발 원칙 · 용어집 …)
│      · 다이어그램/ (복잡한 로직 · 구조 · 개념의 그림과 표)
│      · 결정 기록/ (ADR · 구성 카드) · 배포 · 운영/
├─ 4. 운영 기록/           보고 · 세션 기록 · AI 회고/ · (2인 이상) 회의록
├─ 5. 기존 문서/           (기존 프로젝트) 원본 보관 — 고치지 않음
├─ 📒 부채/               카드 1장 = 부채 1개 · 부채 현황.md · 노트 초안/
└─ 📚 도메인 지식/         법령 · 정책 · 업무 규칙 (도메인 지식 MOC가 색인을 보여 줌)
```

어떤 문서를 쓸지는 `/l-init`의 답(`lantern.yaml`)에 따라 정해진다 (`lantern profile docs`로 확인).

- 화면이 있는 프로젝트에는 `디자인 시스템.md`(`DESIGN.md` 연동), 모바일 앱이면 배포 · 플랫폼 연동 문서가 생긴다.
- 2인 이상이면 협업 규칙 · 회의록이 생긴다.
- 문서를 원격 저장소에 올리고 싶지 않으면 `lantern docs-mode local`을 쓴다. 문서는 같은 저장소의 `docs-local` 브랜치에만 두고, 그 브랜치의 push는 막는다.
- lantern이 읽고 쓰는 칸(보호 칸, 예: 기록의 "지금 상황")도 이름을 바꾸거나 지워도 된다. lantern은 그 칸을 다시 넣지 않고, `lantern check`가 일부러 바꾼 것인지 묻는다 (`lantern sections`). 목록은 `0. 템플릿/_meta/보호 칸.md`에 있다.

### 브랜치 방식과 동시 작업

작업 하나는 브랜치 하나다. 끝난 작업을 어떻게 합칠지는 `/l-init`에서 고르고, 추천은 `lantern work flow`가 브랜치와 원격을 보고 정한다.

| 방식 | 흐름 | 어울리는 경우 |
|---|---|---|
| A. 단순하게 | 작업 → 기본 브랜치 | 처음 쓰거나 혼자 빠르게 만들 때 |
| B. 개발과 배포를 나누기 | 작업 → `dev`, 배포할 때 `dev` → 기본 브랜치 PR | 기본 브랜치에 합치면 바로 배포되는 서비스 |
| C. 작업마다 PR | 작업 → PR → 기준 브랜치 | 코드 리뷰를 받을 때 |
| D. 지금 쓰는 방식 그대로 | 합치는 곳만 기록하고 브랜치는 건드리지 않는다 | 이미 쓰는 전략이 있을 때 |

작업 브랜치 이름은 기본이 `work/W-012`이고, `lantern.yaml`의 `git.branch`로 바꿀 수 있다.

```yaml
git:
  branch: feature/{id}-{slug}   # → feature/W-012-login ({id}가 아닌 칸은 작업마다 정한다)
```

여러 작업을 동시에 진행할 때는 `/l-parallel`로 겹치는 파일 · 공유 결정(ADR)을 먼저 점검한 뒤 작업별 worktree에서 병렬 구현하고, 기준 폴더에서 `/l-finish`로 한 번에 합친다.

```mermaid
flowchart LR
    P["/l-parallel (겹침 점검 · 공통 ADR)"] --> W1["worktree W-011 (/l-build)"]
    P --> W2["worktree W-012 (/l-build)"]
    W1 --> F["/l-finish (사람 확인 취합 · 순차 병합)"]
    W2 --> F
    F --> C["현재 상태 반영 · 보관 · 보고"]
```

## 모르는 기술 관리 — 지식 저장소 · 부채 · AI 회고

AI와 일하다 모르는 기술이나 막힘이 생기면, **사람이 모르는 것**은 지식 저장소와 비교해 **부채 카드**로 남기고 **AI가 구현하다 막힌 것**은 **AI 회고**로 분리해 기록한다.

```mermaid
flowchart TD
    Q["작업 중 모르는 기술 · 막힘 발생"] --> WHO{"누가 막혔나?"}
    WHO -->|"사람이 묻거나 남기기로 선택"| KB["지식 저장소 대조 (Obsidian · Folder · Notion)"]
    KB --> G["🟢 노트 있음 → 노트 링크"]
    KB --> Y["🟡 있는데 다시 물음 → 복습 알림 (되물음 +1)"]
    KB --> R["🔴 노트 없음 → 학습 노트 초안 제안"]
    Y --> D["📒 부채 카드 (🧠 이해 · 🛠 역량 · 🧱 기술)"]
    R --> D
    WHO -->|"AI가 구현 중 막힘"| RETRO["4. 운영 기록/AI 회고/ (lantern retro note · show)"]
```

부채는 세 종류다.

| 종류 | 뜻 |
|---|---|
| 🧠 이해 | 설명을 들으면 알지만 아직 내 것이 아닌 것. 해결한 뒤 다시 물으면 다시 연다 |
| 🛠 역량 | 이해는 했지만 직접 해 보지 못한 것, 또는 실력이 모자라 막힌 아이디어에 필요한 것. 연습 과제로 익힌다 (`lantern debt promote`) |
| 🧱 기술 | 코드에 남은 빚 (기술 부채) |

지식 저장소는 어느 저장소든 찾기 · 읽기 · 제안 · 쓰기 네 가지로 다룬다 (`lantern knowledge …`).

| 저장소 (`knowledge.type`) | 어떻게 | 쓰기 |
|---|---|---|
| `obsidian` · `folder` | Markdown 파일을 직접 읽음 | 승인 후 노트 생성 (`propose_only`면 초안만) |
| `notion` | 페이지 목록의 제목 · 속성 검색, 블록 안쪽까지 읽기 | 승인 후 새 페이지나 데이터베이스 행 생성 (`propose_only`면 초안만). 연결은 `lantern knowledge setup notion` |

- **민감한 폴더 차단 (`knowledge.deny` · `lantern guard`)**: AI가 열면 안 되는 폴더는 `lantern.yaml`의 `knowledge.deny`에 적는다 (반대로 `knowledge.allow`에 적으면 그 폴더만 열린다). AI 도구가 직접 파일을 여는 것까지 막으려면 `lantern guard -- claude`로 OS 샌드박스 안에서 실행한다 (macOS · Linux bubblewrap, `claude` · `codex` · `agy` 지원).
- **AI 회고 (`4. 운영 기록/AI 회고/`)**: 구현 중 AI가 막힌 원인(`lantern retro note`), 자동 반복 실패, 구현 검토 지적 사항을 월별 파일에 2단 불릿(실패 내용 + 약점 · 보완 · 가설 판단)으로 쌓고, `lantern retro show <실행 ID>`로 상세를 확인한다.

## 지원 AI 도구

| 도구 | 스킬 | 규칙 | 에이전트 hook · 추가 설정 |
|---|---|---|---|
| Claude Code | `.claude/skills` | `AGENTS.md` (`CLAUDE.md`가 있으면 `@AGENTS.md`를 넣음) | `.claude/settings.json`, `.claude/agents/lantern-reviewer.md` (`build.review: on`일 때) |
| Codex | `.agents/skills` (`$l-…`) | `AGENTS.md` | `.codex/hooks.json`, `.codex/config.toml` (커밋 허용 · git hook 보호 권한) |
| Antigravity CLI (`agy`) | `.agents/skills` | `AGENTS.md` | `.agents/hooks.json` (압축 전 저장 제외 — 압축 hook이 없음) |

- **규칙은 `AGENTS.md`에 쓴다.** LanternSpec은 그 안의 `<!-- lanternspec:start -->` 블록만 관리하고, 블록 밖은 건드리지 않는다. 설치한 도구가 끝까지 읽는 길이 한도를 넘으면 `lantern doctor`가 알려 준다.
- **Codex와 Antigravity는 스킬 폴더를 같이 쓴다.** 둘을 함께 쓰면 스킬 본문은 `/l-build`로 쓰이고, `AGENTS.md`가 Codex에게 `$`로 부르라고 알려 준다.

## 문서와 코드가 어긋나지 않게

git과 AI 도구의 **hook**에 스크립트 검사를 연결해, 일하는 단계마다 문서와 코드가 서로 맞는지 `lantern`이 늘 같은 기준으로 확인한다.

```mermaid
flowchart LR
    A["AI 대화 중: 양식 즉시 검사"] --> B["커밋 직전: 스키마 기록 확인"]
    B --> C["커밋 메시지: 할 일 ID 확인"]
    C --> D["push 직전: 로컬 문서 유출 차단"]
    D --> E["GitHub CI: 양식·린트·테스트·PR"]
    E --> F["필요할 때: lantern scan"]
```

| 단계 | 하는 일 | 예시 |
|---|---|---|
| AI와 대화할 때 | 대화를 시작하면 지금 진행 상황을 알려 주고, AI가 문서를 쓰면 바로 양식을 검사한다 | AI가 기획서의 필수 칸을 지우면 그 자리에서 알려 준다 |
| 커밋 직전 | 이번 커밋에 들어가는 변경을 보고, 함께 남겨야 할 기록이 빠지지 않았는지 확인한다 | DB 구조를 바꿨는데 작업 기록에 그 변경이 적혀 있지 않으면 경고 |
| 커밋 메시지를 쓴 뒤 | 이 커밋이 어느 할 일을 한 것인지 메시지에 남았는지 확인한다 | 메시지 끝에 할 일 번호(예: `[W-001-T02]`)가 없으면 경고 |
| push 직전 | 원격 저장소에 올리면 안 되는 것이 섞이지 않았는지 확인한다 | 원격에 올리지 않기로 한 문서 브랜치를 올리려 하면 막는다 |
| GitHub에 올린 뒤 | 누가 올렸든 GitHub에서 같은 검사를 한 번 더 한다 (CI) | 문서 양식 · 린트 · 타입 검사 · 테스트가 깨지면 실패. PR에서는 제목과 커밋의 작업 ID도 본다 |
| 필요할 때 | 지난 커밋 전체를 훑어 문서와 코드가 달라진 곳을 모아 보여 준다 (`lantern scan`) | 코드는 바뀌었는데 한동안 확인하지 않은 문서 목록 |

- **기본은 경고만 한다.** 작업을 막지 않는다. 커밋 단계의 검사를 막는 쪽으로 바꾸려면 `lantern.yaml`의 `git.hooks`를 `block`으로 둔다.
- **되돌리기 어려운 실수는 늘 막는다.** 원격에 올리지 않기로 한 문서를 올리려 할 때처럼, 설정과 상관없이 막는다.

```bash
lantern hooks install              # 커밋 · push 단계 검사를 켠다 (/l-init이 묻고 설치)
lantern install --ci               # GitHub에서도 검사한다 (끄기: --no-ci)
lantern install --pr-template      # GitHub용 PR 양식을 넣는다
lantern install --commit-template  # 커밋 메시지 양식을 넣고 이 저장소에 설정한다
```

## 참고 자료 — 사내 규칙 · 용어 · 도메인 지식

사람이 가진 자료를 형식 그대로 두고 절 단위로 색인해, AI가 필요한 절만 읽게 한다 (`/l-ref`). 자료는 프로젝트 안이든 밖(`~/…`)이든 둘 수 있다.

| 자료 | 언제 읽나 | 어떻게 |
|---|---|---|
| 사내 규칙 | 늘 | 절마다 적용 범위 · 강도를 승인받아 맞는 `AGENTS.md`에 원문 그대로 넣는다 |
| 용어 | 필요할 때 | 용어집의 "쓰지 말 표현"을 `lantern check`가 문서에서 찾는다 |
| 도메인 지식 | 필요할 때 그 절만 | `📚 도메인 지식/`의 색인에서 작업에 맞는 절을 골라 기획에 연결하고, 그 할 일을 시작할 때 읽는다 |

- **밖에 둔 자료는 git에 올라가지 않는다.** 경로 · 제목 · 색인까지 `.lantern/`에만 둔다.
- **절은 주소로 읽는다.** `lantern ref read "개인정보#보관 기간"`
- **다양한 원본 문서 변환.** `lantern ref convert --apply`가 PDF · Word · PowerPoint · HWP는 절로 나눈 Markdown으로, Excel · CSV는 시트 · 열 · 행 수 카드로 원본 옆에 만들고 품질(확인 필요 · 글자 없음)도 함께 표시한다 (PDF는 `pdftotext` 필요).

## 개발 원칙 · 구현 방식 · 교차 검토 · 디자인 도구

### 구현 뒤 교차 검토 (`build.review` · `build.review_tool`)
구현을 마친 뒤, 구현 대화를 보지 않은 **새 문맥의 검토자**가 기획서 · 규칙 · 코드 diff만 보고 독립적으로 검토하게 할 수 있다. `build.review_tool`에 다른 AI 도구(`claude` · `codex` · `antigravity`)를 지정하면 구현한 도구와 다른 도구가 교차 검토한다.

```mermaid
flowchart LR
    B["구현 AI (예: Claude Code)"] --> P["lantern review pack (기획 · 규칙 · diff만)"]
    P --> R["독립 검토 AI (서브 에이전트 또는 Codex · Antigravity)"]
    R --> V["판정 자동 기록 · AI 회고"]
```

- `build.review: on`을 켜면 Claude Code에는 `.claude/agents/lantern-reviewer.md`가 설치되고, 다른 도구를 지정하면 `lantern review pack`이 그 도구의 독립 실행 명령(`claude -p` · `codex exec` · `agy --print`)을 안내한다.
- 검토 판정은 구현 AI가 다시 옮겨 적지 않고 스크립트가 원문에서 읽어 실행 기록에 남긴다.

### 개발 원칙 · 코드 컨벤션
`/l-init`에서 고른 프로젝트 종류와, 잰 규모(코드 줄 수 · 사람 수)에 맞는 설계 원칙과 코드 컨벤션을 표대로 고른다.

- **지원 언어:** Python · TypeScript · Swift · Rust · Go (핵심은 `AGENTS.md`, 자세한 설명은 `개발 원칙.md`)
- **모노레포 · 하위 영역 (`lantern parts`):** 패키지 설정 파일(`pyproject.toml` · `package.json` 등)을 따로 가진 폴더가 둘 이상이면 영역마다 `AGENTS.md`와 CI 검사를 따로 둔다. 하위 `AGENTS.md`를 직접 읽지 않는 도구(Codex · Antigravity)에는 hook이 건넨다.
- **기존 프로젝트 존중:** 이미 쓰는 린트 · 포맷 설정은 기록만 하고 바꾸지 않으며, CI에서는 경고로 시작해 정리된 뒤 `build.ci_lint: block`으로 올릴 수 있다 (무거운 영역은 `ci: false`로 제외).
- **성장에 따라 조정:** 코드가 자라 규모 경계를 넘으면 `lantern doctor`가 원칙을 한 단계 올릴지 묻는다. 코드 주석 언어는 `project.comment_language`로 문서 언어와 따로 정할 수 있다.
- **확인 명령:** `lantern principles show` · `lantern lint`

### 구현 방식 & 평가
- **축별 구현 방식 추천 (`lantern build-mode suggest`)**: 코드 크기 · 진행 중 작업 · 테스트 유무 · 지난 실행 기록을 보고 **반복 범위**(할 일마다 확인 ↔ 수락 기준 통과까지 자동 반복, `--apply`), **할 일 나눠 맡기기**(`[P]` 서브 에이전트), **작업 동시 진행**(worktree) 세 축을 따로 추천한다.
- **AI 작업 평가 (`lantern eval`)**: 실행 기록으로 스킬 · 모델 · 설정별 비용(시간 · 도구 호출)과 결과(마무리 때 양식 오류)를 비교한다. Claude Code에서는 MCP 서버 · 플러그인의 호출 · 실패 수도 보여 주며, 도입 이유와 기대는 구성 카드(`lantern scaffold component`)에 남긴다. 외부 시스템(`lantern integrations add hide`, `orca` · `t3code` · `herdr`도 이름만으로 등록)과 함께 한 작업을 LanternSpec만으로 한 작업과 나눠 비교한다.

### 디자인 도구 · 화면 확인
- **디자인 시스템 (`3. 현재 상태/규칙/디자인 시스템.md`)**: 화면이 있는 프로젝트에 색 · 글꼴 · 간격 · 공통 부품을 기록하고(`/l-design`이 시안 전에 읽음), 저장소에 표준 `DESIGN.md`가 있으면 그 파일을 기준으로 삼는다.
- **와이어프레임 · 시안 비교**: Claude Design(캔버스 직접 그리기)과 Figma · Canva(각 도구 MCP)를 지원한다. `lantern screen import`로 시안을 가져오고, `lantern screen compare`가 구현 화면과 시안의 차이를 먼저 찾아 보여 준다.
- **브라우저 확인**: `/l-build`가 구현한 화면을 AI 도구의 브라우저로 열어 확인하고, 할 수 없으면 "사람 확인 대기"로 남긴다 (`verify.browser`). 시안과 같은지는 사람이 정한다.

## 다른 SDD 도구와 비교

| | [Spec Kit](https://github.com/github/spec-kit) | [OpenSpec](https://github.com/Fission-AI/OpenSpec) | 🏮 **LanternSpec** |
|---|---|---|---|
| 흐름 | 프로젝트 원칙 → 명세 → 계획 → 할 일 → 구현 → 수렴 | 탐색 → 제안 → 적용 → 보관 | 아이디어 → 기획 → 설계 → 할 일 → 구현 (+ 배움 · 보고) |
| 남는 문서 | 기능마다 명세 · 계획 · 할 일 | 변경마다 제안 · 요구사항 · 설계 · 할 일 폴더 | 익숙한 개발 문서 양식 37종 (기획서 · 설계서 · 할 일 · 기록 …) |
| 끝난 뒤 | 수렴할 때까지 구현 반복 | 요구사항을 specs에 합치고 보관 | 현재 상태 문서에 승인 후 합치고 보관 |
| 강점 | 확장 · 프리셋 · 워크플로로 과정 바꿔 끼우기, 버그 수정 · 아이디어 평가 확장 | 가볍고 단계 강제 없음, 기존 코드 중심, 여러 저장소에 걸친 계획(베타) | Obsidian 시각화(칸반 · 타임라인), 지식 저장소 비교(이해 · 역량 · 기술 부채), 교차 도구 검토, 개발 원칙 자동 선택 |
| AI 도구 | 여러 코딩 에이전트 | 30개 이상 | Claude Code · Codex · Antigravity |
| 설치 | Python 3.11+ · uv | 단일 실행 파일 · npm · Homebrew | Python 3.12+ · uv |
| 문서 언어 | 영어 (README 다국어) | 영어 | 한국어 · 영어 |

## CLI 한눈에

대부분의 명령은 스킬 안에서 AI가 자동으로 실행한다. 사람이 터미널에서 자주 쓰는 명령은 아래와 같다.

```text
시작 · 점검   install [--language] [--tools] [--ci] · upgrade [--apply] · doctor · status
시각화 · 보호 obsidian plugins · hooks install · guard -- <도구> · docs-mode local|shared
분석 · 회고   report · eval · retro show <실행 ID> · scan · build-mode suggest · lint
```

<details>
<summary><b>전체 CLI 명령 목록 보기</b></summary>

```text
설치     install [--language] [--tools] [--ci|--no-ci] [--pr-template] [--commit-template] · upgrade [--apply] · doctor · build-mode suggest · guard -- <도구>
프로필   profile show|docs|write|set · principles show|detect · parts [add|ignore] · enums list|rename · sections list|rename|off|on
문서     scaffold init [--plan] | work | doc | idea | adr | component | meeting | custom · new-id · map · meta get|set
검사     check [--changed] [--epic W-012] · check-pr · lint [--ci] · check-dbml · dbml render|from-sql|diff
일       task next [--all]|start|done|reopen|ac|list|estimate · task add [--parallel] [--spike] · pack · screen import|compare · diagram new|show|set|add|connect|remove|render|keep
         work branch|start|list|overlap|finish|archive|stage|flow · plan understand · design approve · loop start|attempt|finish|status · review pack|record|status · unit-log add · idea find|status
배움     knowledge search|read|propose|write|areas|properties|setup · debt find|new|ask|resolve|promote|practice|known|status|list
보고     report [--views] [--summary] · status · resume [--session] [--more] · scan [--tests] [--ci] · sync adopt · eval · retro add|note|judge|confirm|review|show · integrations list|add|remove · obsidian plugins
양식     template list|show|lint|level|bump|outdated|diff|usage|new|migrate · legacy adopt [--apply]|todos · migrate openspec [--apply]
참고     ref list|check|index|read · tag|exclude|rules · terms|term|glossary|candidate · domain|describe|attach · convert [--apply]|preview
git      hooks install|uninstall|status · docs-mode local|shared
마무리   close <스킬>
```

</details>

## 라이선스

[MIT](https://github.com/Jungjihyuk/LanternSpec/blob/main/LICENSE)
