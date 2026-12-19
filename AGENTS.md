# AGENTS.md — LanternSpec 개발 규칙

이 저장소(LanternSpec 자체)의 코드를 고치는 사람과 AI 에이전트가 따르는 규칙이다.
사용자 프로젝트에 설치되는 규칙은 따로 있다: `src/lanternspec/resources/locales/<언어>/agents/AGENTS.md` (헷갈리지 말 것).

## 0. 이 프로젝트

아래 원칙과 컨벤션은 이 프로젝트의 모양에 맞춰 고른 것이다. 모양이 바뀌면 고른 것도 다시 본다.

| 항목 | 값 |
|---|---|
| 종류 | CLI 도구 + 바깥 도구(Claude Code · Codex · Antigravity · 지식 저장소)에 붙는 어댑터 |
| 규모 | 소규모 — 1인, 모듈 68개, 코드 약 1만 줄 (테스트 약 2천 줄) |
| 언어 | Python 3.12 이상 |
| 특징 | 문서 로직은 오래 그대로 가지만, 바깥 도구의 형식은 자주 바뀐다 |

그래서 **기본은 단순하게**, 바깥 도구에 붙는 곳만 **바꿔 끼우기 쉽게** 만든다.

## 1. 설계 원칙

### 핵심 흐름과 부가 기능
- **왜:** LanternSpec의 가치는 다섯 단계(아이디어 → 기획 → 설계 → 할 일 → 구현)가 끝까지 이어지는 데 있다.
  기능이 늘어도 이 흐름은 흔들리지 않아야 한다.
- **어디에:** 새 기능 · 스킬 · 명령 · 설정을 더하거나 바꿀 때. 아래 원칙들보다 먼저 판단한다.
- **세 층:**

  | 층 | 무엇 | 지킬 것 |
  |---|---|---|
  | 핵심 흐름 | `/l-init`, 그리고 `/l-idea` → `/l-plan` → `/l-design` → `/l-task` → `/l-build`(마무리 포함) | 다른 두 층이 없어도 처음부터 끝까지 동작한다. 단계의 순서와 문서 형식은 쉽게 바꾸지 않는다 |
  | 선택 지점 | 핵심 흐름 안에서 방법을 고를 수 있는 자리 (화면 시안 · 화면 확인 · 지식 저장소 · 반복 범위 · 작업 동시 진행) | `lantern.yaml` 값이나 스킬의 판단으로 고른다. 고른 것이 없거나 실패하면 사람에게 넘기는 기본 동작이 반드시 있다 |
  | 부가 기능 | 핵심 흐름이 필요로 하지 않는 기능 (보고 · 부채 장부 · 평가 · 구현 방식 추천 등) | 핵심 흐름의 스킬이 부가 기능을 거쳐야만 진행되게 만들지 않는다. 빼도 흐름은 동작한다 |

- **지키는 법:**
  - 더하기 전에 어느 층인지 먼저 정한다. 정하기 어려우면 부가 기능으로 둔다.
  - 직접 만들지 다른 도구에 맡길지도 먼저 정한다. LanternSpec 문서(명세 · 할 일 · 수락 기준 · 부채)를 원본으로 삼는 기능만 직접 만든다.
    격리 실행 · 여러 에이전트에 일 나눠 주기 · 에이전트 관제 화면처럼 다른 도구가 잘하고 빨리 바뀌는 일은 만들지 않고,
    그 도구가 가져다 쓸 수 있는 연결 지점(문서 형식 · hook · CLI)만 둔다. 애매하면 연결로 시작한다.
  - 선택 지점은 lantern 스킬이 실제로 부르는 일에만 만든다. 사용자가 설치한 다른 스킬 · MCP 사이의 우선순위는 lantern이 정하지 않는다.
  - 선택 지점의 구현이 하나뿐이면 인터페이스 · 레지스트리를 만들지 않는다 (아래 "확장 지점"의 규칙과 같다).
  - 핵심 흐름의 단계 순서나 문서 형식을 바꾸는 변경은 따로 제안하고 승인받은 뒤에 한다.
  - 개념의 이름과 뜻은 `CONCEPTS.ko.md`(개념 사전)를 따른다. 새 개념을 만들면 먼저 사전에 더한다.
  - 흐름 · 폴더 · 형식 · 판단 기준을 바꾸면 `RATIONALE.ko.md`(설계 근거)의 해당 절에 이유와 버린 대안을 함께 고친다.

### 원칙이 부딪힐 때의 순서
1. **단순함이 기본이다.** 요청한 만큼만, 지금 필요한 만큼만 만든다.
2. **단일 책임 · 단일 출처 · 의존 방향은 어디서나 지킨다.** 단순함과 부딪히지 않고, 오히려 코드를 찾기 쉽게 만든다.
3. **개방-폐쇄 · 계약 지키기는 아래 "확장 지점"에서만 쓴다.** 다른 곳에 끼워 넣는 자리를 미리 만들지 않는다.
   새 확장 지점은 *두 번째 구현이 실제로 생길 때* 만든다.

### 단순함 (KISS · YAGNI)
- **왜:** 1인 소규모 프로젝트라 추상화의 비용(따라가기 어려움)이 이득보다 크기 쉽다.
- **어디에:** 모든 코드의 기본값.
- **지키는 법:**
  - 지금 쓰이지 않는 옵션 · 추상화 · 일반화는 넣지 않는다.
  - 한 번만 쓰이는 코드에 계층을 만들지 않는다. 200줄로 쓴 것이 50줄로 되면 다시 쓴다.

### 단일 책임 (SRP) — 바뀌는 이유가 하나
- **왜:** 고칠 일이 생겼을 때 고칠 곳이 한눈에 보여야 한다. 바깥 도구 하나의 형식이 바뀌면 그 도구 파일 하나만 고치면 되게 한다.
- **어디에:** 폴더 · 모듈 · 클래스 · 함수 모두.
- **점검 질문:** *"이 변경 이유 하나 때문에 고쳐야 하는 파일이 몇 개인가?"* 둘 이상이면 책임이 흩어졌다는 신호다.
- **폴더 = 바뀌는 이유:**

  | 폴더 | 책임 | 여기를 고치는 이유 |
  |---|---|---|
  | `core/` | 문서 형식의 바탕 (프로필 · frontmatter · 템플릿 채우기 · ID · enums …) | 문서와 프로필의 *형식*이 바뀔 때 |
  | `work/` | 일하는 선로 (아이디어 → 기획 → 설계 → 할 일 → 구현) | 일하는 순서나 단계의 규칙이 바뀔 때 |
  | `learn/` | 배우는 선로 (부채 장부 · 지식 연결기) | 부채를 세는 규칙, 지식 저장소와 주고받는 방식이 바뀔 때 |
  | `refs/` | 사람이 들이는 참고 자료 (사내 규칙 · 용어 · 도메인 지식 — 위치 · 색인 · 절 읽기) | 참고 자료를 찾고 · 색인하고 · AI에게 건네는 방식이 바뀔 때 |
  | `report/` | 읽어서 보여 주기 (보고 · 지금 상황 · 문서-코드 어긋남 · MOC) | 무엇을 어떻게 보여 줄지가 바뀔 때 |
  | `check/` | 검사와 양식 관리 (양식 검사 · git hook · doctor · 템플릿 버전) | "맞다 · 틀리다"의 기준이 바뀔 때 |
  | `tools/` | AI 도구 연결 (스킬 · 규칙 · 에이전트 hook 설치와 처리) | AI 도구의 형식이 바뀔 때 |
  | `cli/` | 명령 (그룹마다 한 파일) | 명령의 이름 · 옵션 · 출력이 바뀔 때 |
  | `resources/` | 코드가 아닌 원본 데이터 (이름표 · 원칙 기준표 · 컨벤션, 언어 묶음 `locales/<언어>/`의 템플릿 · 스킬 원본 · 규칙 원본, Obsidian에 복사되는 `obsidian/` 플러그인, 그 플러그인을 브라우저에서 돌리는 `web/`) | 사용자에게 설치될 글이 바뀔 때 |

- **지키는 법:**
  - hook이 *하는 일*은 `tools/agent_hooks.py`, 도구별 *입출력 형식*은 그 도구 파일에 둔다.
  - 새 CLI 명령은 맞는 그룹의 `cli/<그룹>.py`의 `register()`에 넣는다. `cli/__init__.py`는 조립만 한다.
  - 모듈 docstring의 `하지 않는 일`을 지킨다. 거기 적힌 일이 필요하면 그 일을 맡은 파일을 고친다.

### 단일 출처 (DRY · SSOT) — 같은 사실은 한 곳에만
- **왜:** 같은 사실이 두 곳에 있으면 언젠가 둘이 달라지고, 하나를 바꿀 때 여러 파일을 찾아 고쳐야 한다.
- **어디에:** 이름 · 경로 · 아이콘 · 설정값처럼 여러 곳에서 쓰는 사실 모두.
- **출처 목록:**

  | 사실 | 단 하나의 출처 | 거기서 만들어지는 것 |
  |---|---|---|
  | 상태 · 종류의 이름 · 아이콘 | `enums.yaml` | 코드의 값 · 출력, 스킬 글, 템플릿 칸, 검사 |
  | 폴더 · 문서 · 할 일 칸 이름, 보호 칸 | `resources/names.yaml` (이름은 언어마다 `ko:` · `en:`) | 코드의 경로 · 찾기, 스킬 글, `보호 칸.md` |
  | 스킬 내용 | `resources/locales/<언어>/skills/l-*/SKILL.md` (언어마다 한 벌) | 도구별 스킬 파일 (`lantern install`, 프로젝트 언어의 것만) |
  | 기본 문서 양식 | `resources/locales/<언어>/templates/` | 프로젝트의 `docs/0. 템플릿/` |
  | 설계 원칙 · 코드 컨벤션 기준 | `resources/principles.yaml` · `resources/conventions/<언어>.yaml` (글은 언어마다 `ko:` · `en:`) | 사용자 프로젝트 AGENTS.md의 개발 원칙 · `개발 원칙.md` |
  | 명령 출력 · 만들어지는 문서의 문구 | `resources/messages.yaml` (영어 문구 → 언어마다 번역) | `msg("…")`가 프로젝트 언어로 돌려주는 글 |
  | 사람이 정한 프로젝트 설정 | `lantern.yaml` | 켜질 문서, 스킬에 들어가는 값, 보호 칸을 바꾼 · 쓰지 않는 결정 |
  | 알려진 외부 시스템을 알아보는 법 | `resources/integrations.yaml` | 실행 기록의 외부 연동 칸 · 세션 시작 때 등록 질문 (프로젝트는 `lantern.yaml`에 이름만) |
  | AI 도구가 쓰는 설정 폴더 | 각 `Tool.config_paths` | 문서-코드 어긋남 · 작업 방식 추천에서 "코드가 아닌 것" 판단 |

- **지키는 법:**
  - 상태 · 종류의 이름은 코드 · 스킬 · 템플릿에 직접 쓰지 않고 역할(role)로 찾는다.
    코드 `project.enums.value("debt_status", "resolved")` · 스킬 `<<debt_status.resolved.label>>` · 템플릿 `${work_status.plan}`
  - 폴더 · 문서 · 칸 이름도 같다. 코드 `project.folder("works")` · `project.doc_path(work, "plan")` · `project.names.attr("size")`,
    스킬 `<<folder.current>>` · `<<file.record>>` · `<<section.now>>`. `tests/test_names.py`가 코드에 적힌 이름을 잡는다.
  - 글을 언어별로 두는 법: 긴 글 문서(스킬 · 템플릿 · 규칙)는 `locales/<언어>/`에 파일째, 표 안의 짧은 글(이름 · 원칙 설명 · 규칙 문장)은
    그 자리에 `ko:` · `en:`으로 둔다 — 기준은 한 벌만 두고, 하나를 더할 때 고치는 곳이 한 곳이게.
  - 사람에게 보이는 문구(출력 · 오류 · 도움말 · 만들어지는 문서의 글)는 코드에 영어로 `msg("Work {work_id} not found", work_id=…)`처럼 쓰고,
    번역은 `messages.yaml`에 같은 영어 문구를 키로 더한다. 모듈 상수의 글은 영어로 두고 쓰는 자리에서 `msg()`로 감싼다.
    `tests/test_messages.py`가 번역이 빠진 문구 · 칸(`{…}`)이 다른 번역 · 쓰지 않는 번역 · 코드에 남은 한국어를 잡는다.
  - 코드는 일반 섹션 제목을 읽지 않는다. 읽거나 써 넣어야 하는 칸은 `names.yaml`의 보호 칸(`sections`)으로 두고 `core/sections.py`로 찾는다.
    칸이 없으면 새로 만들지 말고 그 기능만 건너뛴다 (`lantern check`가 사람에게 묻는다).
  - 만들어진 파일(스킬 · 보고 · MOC)은 손으로 고치지 않는다. 출처를 고치고 다시 만든다.
  - 이름 · 경로 · 아이콘을 문자열로 다시 쓰고 싶어지면, 먼저 그 출처를 찾아 거기서 가져온다.
  - 새 이름(설정 키 · 목록 · 역할 · 명령 · 계약의 공개 이름)을 만들기 전에 `GLOSSARY.md`(용어표)에서 찾는다.
    다른 곳의 이름과 겹치면 표에 한 줄 더하고, 뜻이 다르면 "뜻이 다름"에 둔다. `tests/test_name_overlap.py`가 빠진 겹침을 잡는다.

### 의존 방향 (DIP) — 안쪽은 바깥을 모른다
- **왜:** 아래 층이 위를 모르면 아래 층을 따로 이해하고 테스트할 수 있다. 바깥 도구가 바뀌어도 안쪽은 그대로다.
- **어디에:** 그룹 사이의 import, 그리고 판단과 바깥 일(파일 · git · 네트워크 · 시각)의 경계.
- **지키는 법:**
  - 의존은 한 방향으로만 흐른다: `cli` → 각 그룹(`work` · `learn` · `report` · `check` · `tools`) → `core`.
    `core`는 위를 import하지 않는다. 그룹끼리 서로 필요하면 함수 안에서 import해 순환을 피한다.
  - 공유 코드는 계약(`Tool` · 지식 `Adapter`)만 알고, Claude · Notion 같은 구체적인 것은 모른다.
  - 판단은 순수 함수로, 바깥 일은 가장자리로 뺀다.
    예: `enums.rename_in_text`(글 → 글, 순수)와 `meta.rename_enum_value`(파일을 읽고 씀). 순수한 쪽은 Example · 테스트가 쉽다.

### 확장 지점 — 개방-폐쇄 (OCP) · 계약 지키기 (LSP · ISP)를 쓰는 곳
- **왜:** 이 프로젝트에서 구현이 여럿이거나 자주 바뀌는 곳들이다. 여기서만큼은 더할 때 기존 코드를 고치지 않게 한다.
- **어디엔 안 씀:** 아래 표에 없는 곳. 구현이 하나뿐인 곳에 인터페이스 · 레지스트리 · 분기 테이블을 만들지 않는다.
- **확장 지점:**

  | 지점 | 지금 구현 | 더하는 법 |
  |---|---|---|
  | AI 도구 | Claude Code · Codex · Antigravity | `tools/<도구>.py`(`Tool` 구현) + `tools/__init__.py`의 `REGISTRY` 한 줄 |
  | 지식 저장소 | obsidian · folder · notion | `learn/knowledge/<저장소>.py`(`Adapter` 구현) + `adapter_for`의 분기 + `core/profile.py`의 선택지 (아직 한 곳으로 모이지 않음) |
  | 상태 · 종류 값 | `enums.yaml`의 목록들 | `enums.yaml`에 한 줄 (코드 수정 없음) |
  | 언어 | ko · en | `resources/locales/<언어>/` 폴더 하나(`skills/` · `templates/` · `agents/AGENTS.md`) + `names.yaml` · `principles.yaml` · `conventions/*.yaml` · `messages.yaml`의 글마다 그 언어 칸 |
  | 외부 시스템 | hide · orca · t3code · herdr | `resources/integrations.yaml`에 한 덩어리 (코드 수정 없음) |
  | CLI 명령 | 7개 그룹 | 그룹 파일의 `register()`에 추가 |

- **계약을 지키는 법:**
  - 같은 계약의 구현은 **어디에 끼워도** 같은 약속을 지킨다.
    - 에이전트 hook은 어떤 입력에도 에이전트를 멈추게 하지 않는다 (오류는 삼키고 알린다 — `cli/tools.py`의 `cmd_hook`).
    - `respond`는 늘 그 도구가 받아들이는 형식으로 답한다 (예: Antigravity는 할 말이 없어도 `{}`).
    - 쓸 수 없는 저장소의 `write`는 조용히 넘어가지 않고 `KnowledgeError`로 거절한다.
  - 계약은 작게 둔다. 모든 구현이 쓰지 않는 기능은 기본 구현을 두어, 필요한 구현만 덮어쓰게 한다
    (예: `Tool.install_config` · `written_paths`의 기본값, `Adapter.areas`).
  - 확장 지점에서 `if 종류 == "…"` 분기를 여러 곳에 더하고 있다면 계약이 모자란다는 신호다 — 먼저 계약을 고친다.

## 2. 코드 컨벤션 (Python)

### 도구
모든 명령은 **uv로 실행한다** (`uv run …`). `.venv/bin/…`을 직접 부르거나 `pip`으로 설치하지 않는다.
`uv run`이 `pyproject.toml`의 의존성과 `[dependency-groups] dev`(개발 도구)를 알아서 맞춰 준다.
의존성을 더하거나 빼면 `uv add` · `uv remove`(개발 도구는 `--dev`)를 쓰고, 바뀐 `uv.lock`도 함께 커밋한다.

코드를 고친 뒤에는 늘 아래를 돌린다. 설정은 모두 `pyproject.toml`에 있다.

```bash
uv run ruff format src tests        # 코드 모양 맞추기 (black과 같은 역할)
uv run ruff check src tests         # 린트: pyflakes · pycodestyle · import 정렬 · bugbear · 최신 문법 · 타입 힌트 · docstring
uv run pyright                      # 타입 검사 (standard 모드)
uv run pytest                       # 테스트 + docstring Example
```

- 한 줄은 140자까지. 포맷터가 자르지 못하는 긴 문자열은 이어 붙는 조각(`"앞" "뒤"`)으로 나눈다.
- Python 3.12 이상을 지원한다 (`requires-python >= 3.12`, 개발 버전은 `.python-version`). 3.12까지의 문법은 자유롭게 쓴다.

### 배포
PyPI 업로드는 `.github/workflows/release.yml`이 한다 (Trusted Publishing — 토큰 없음). 사람이 하는 일은 태그까지다.
main에 push하거나 PR을 열 때마다 `.github/workflows/ci.yml`이 같은 확인 네 가지를 돈다 (배포는 하지 않는다).

변경할 때마다는 커밋 · push만 한다 (버전 · 태그는 그대로). 배포할 때만 두 단계를 밟는다:

```bash
/release-notes                  # (Claude Code) 마지막 태그 이후 변경 → CHANGELOG [Unreleased] · README 초안 → 승인 → 커밋
make release VERSION=0.2.0      # 안전 확인 → 확인 네 가지 → CHANGELOG에 버전 찍기 → uv version → 커밋 · 태그 → (묻고) push
```

- 내용(무엇이 바뀌었나)은 스킬이, 형식(버전 · 날짜 · 링크 · 커밋 · 태그)은 `Makefile` · `scripts/changelog.py`가 맡는다.
- `make release`는 main이 아니거나, 커밋하지 않은 변경이 있거나, GitHub에 이쪽에 없는 커밋이 있거나, 같은 태그가 있거나, `[Unreleased]`가 비었으면 멈춘다. 아직 안 올린 커밋은 배포 push 때 같이 올라간다.
- 태그와 `pyproject.toml`의 버전이 다르거나 확인 네 가지 중 하나라도 실패하면 배포하지 않는다.
- 올리기 전에 실패했으면 고친 뒤 태그를 지우고(`git push --delete origin v0.1.1` · `git tag -d v0.1.1`) 다시 단다.
  이미 PyPI에 올라간 버전은 다시 올릴 수 없으니, 그 뒤의 수정은 버전을 올려 새 태그로 낸다.

### 타입 힌트
- 함수 · 메서드의 모든 인자와 반환값에 타입 힌트를 단다 (`ruff`의 `ANN`이 검사한다. 테스트 함수는 빼고).
- 3.12의 표기를 쓴다: `dict[str, int]` · `list[str]` · `X | None` · `collections.abc`의 `Callable` · `Iterator`.
  `typing.Dict` · `List` · `Optional` 같은 옛 표기는 쓰지 않는다 (`ruff`의 `UP`이 검사하고 `--fix`로 바꿔 준다).
- 모양이 정해지지 않은 데이터(YAML · JSON)에는 `Any`를 써도 된다.
- `pyright`는 0건을 유지한다. 피할 수 없는 경우만 줄 끝에 `# pyright: ignore[규칙]`과 이유를 적는다.

### docstring
기준 예시: `src/lanternspec/core/enums.py` — 새로 쓰거나 고칠 때 이 파일처럼 쓴다.

- **언어:** docstring은 **영어**로 쓴다 (해외 기여자도 읽을 수 있게). 다만 실제 파일 · 폴더 · 칸 이름(`기록.md`, `"지금 상황"`)과 Example의 데이터(`'해결'`)는 프로그램이 쓰는 그대로 한국어로 둔다.
  `#` 주석도 같은 기준을 따른다. 사용자에게 보이는 글(출력 메시지 · 스킬 · 템플릿)은 docstring이 아니므로 이 규칙과 상관없다.
- **모듈 (파일):** 첫 줄에 이 파일의 책임 한 줄. 한 줄로 부족하면 `Responsibilities:`와 `Not here:`를 나눠 적고,
  `Not here`에는 그 일을 맡은 파일을 함께 적는다.

  ```python
  """Read enums.yaml and provide the choice lists such as statuses and kinds.

  Responsibilities:
      - read enums.yaml (the project's, else the default bundled with the package)
      - find names and icons by role

  Not here:
      - changing values written in documents → core/meta.py (rename_enum_value)
  """
  ```

- **공개 함수 · 클래스:** Google 스타일로 요약 · (필요하면) 부연 · Args · Returns · Raises · Example을 모두 쓴다.
  클래스는 `Attributes`를 쓴다. Args에는 인자를 빠짐없이 적는다.

  ```python
  def rename_in_text(text: str, enum: str, old: str, new: str) -> str:
      r"""Rename one value in the text of enums.yaml.

      Only the value line inside that list's block changes; comments, order, icons and roles stay.

      Args:
          text: The whole text of enums.yaml.
          enum: List name.
          old: Current name.
          new: New name.

      Returns:
          The enums.yaml text with the value renamed.

      Raises:
          LookupError: The list or the value does not exist.

      Example:
          >>> text = "debt_status:\n  values:\n    되물음: {icon: 🤔, role: asked_again}\n"
          >>> print(rename_in_text(text, "debt_status", "되물음", "다시 물음"), end="")
          debt_status:
            values:
              다시 물음: {icon: 🤔, role: asked_again}
      """
  ```

- **Example은 실제로 돌아가야 한다:** `pytest`가 `--doctest-modules`로 모든 Example을 실행한다. 틀린 예시는 테스트 실패다.
  코드를 바꿔 결과가 달라지면 Example도 같이 고친다. `\n` 같은 이스케이프가 든 docstring은 `r"""`로 연다.
- **예외:**

  | 대상 | 쓰는 법 |
  |---|---|
  | 내부 함수 (`_`로 시작) | 무엇을 하는지 **한 줄**. 이름만으로 뻔하면 생략해도 된다 |
  | CLI 명령 함수 (`cli/` 의 `cmd_*` · `register`) | **한 줄** — 인자가 argparse 결과 하나라 Args · Example이 반복일 뿐이다 |
  | 프로젝트 폴더 · git · 네트워크가 있어야 도는 Example | 줄 끝에 `# doctest: +SKIP`을 붙여 읽기용으로 둔다 |

- **검사:** ruff의 docstring 규칙(`D`, google)이 `src` 전체에 켜져 있다 (테스트는 뺀다).
  ruff는 docstring이 *있는지*와 모양만 본다. Args · Returns · Example을 빠짐없이 쓰는 것은 사람과 리뷰가 지킨다.
- **명세 번호를 쓰지 않는다:** 기획 문서의 번호(결정 · 요구사항 번호 등)는 코드 · 주석 · 테스트 · 스킬 · 템플릿 어디에도 적지 않는다.
  그 번호를 모르는 사람도 읽을 수 있게, 무엇을 하는지를 말로 쓴다 (스킬 이름 `/l-check`처럼 사용자가 보는 이름은 괜찮다).

## 3. 작업 방식

AI와 함께 코드를 고칠 때 흔히 생기는 실수(카파시가 지적한 LLM 코딩의 문제들)를 막는 규칙이다.

### 코딩 전에 생각한다
- 가정과 모르는 것을 먼저 말한다. 해석이 여럿이면 하나를 몰래 고르지 말고 묻는다.
- 더 단순한 방법이 있으면 말한다. 요청이 이 문서의 원칙과 부딪히면 그 점을 먼저 짚는다.
- 기억에 기대지 않는다. 외부 도구 형식(Claude Code · Codex · Antigravity 설정 등)은 설치된 도구나 공식 문서에서 확인한다.

### 필요한 곳만 고친다
- 요청과 관련된 줄만 고치고, 주변 코드의 이름 · 주석 · 모양을 따른다.
- 관련 없는 정리 · 이름 바꾸기 · 리팩터링을 끼워 넣지 않는다. 보이면 따로 말한다.
- 내 변경 때문에 쓸모없어진 import · 함수는 지운다. 원래 있던 죽은 코드는 말만 하고 그대로 둔다.

### 목표로 검증한다
- 시작 전에 "무엇이 되면 끝인가"를 정한다. 가능하면 실패하는 테스트를 먼저 쓴다.
- 끝났다는 말 대신 결과를 보인다 — 2장의 도구 네 가지가 모두 통과해야 끝이다.
- 확인하지 못한 것(예: 로그인이 없어 실제로 돌려 보지 못한 도구)은 숨기지 않고 그렇다고 말한다.
