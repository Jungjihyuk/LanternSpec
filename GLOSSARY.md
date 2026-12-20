# 용어표 — LanternSpec 개발

LanternSpec이 이름을 쓰는 여러 곳(lantern.yaml 키 · enums.yaml 목록 · names.yaml 역할 · 스킬 · CLI 명령 · `Tool` · `Adapter` 계약)에서
**같은 낱말이 두 곳 이상에 나오는 것**을 모아 둔 표다. 새 이름을 만들기 전에 여기서 먼저 찾는다.

- 대부분은 한 개념을 여러 곳에서 쓰는 것이다 (`plan` = 기획 단계의 설정 · 문서 · 스킬).
- **⚠ 뜻이 다름**은 다른 개념이 낱말 하나를 나눠 쓰는 것이다. 읽거나 새로 쓸 때 어느 쪽인지 꼭 밝힌다.
- `tests/test_name_overlap.py`가 겹치는 이름이 이 표에 빠짐없이 있는지 확인한다. 겹침을 새로 만들면 테스트가 실패하니, 여기에 한 줄 더하거나 이름을 바꾼다.
  첫 칸의 `` `이름` ``만 읽는다 (단수 · 복수, `-` · `_`는 같은 것으로 본다).

## ⚠ 뜻이 다름

| 이름 | 뜻 | 쓰는 곳 |
|---|---|---|
| `language` · `languages` | `project.language` = 문서 · 스킬 · 메시지의 언어 (ko · en). `project.languages` = 코드의 프로그래밍 언어 목록 (python · typescript …) | lantern.yaml |
| `origin` | lantern.yaml `project.origin` = 새 프로젝트인가 (greenfield · brownfield). 보호 칸 `origin` = 부채 카드의 "어디서 나왔나" 칸 | lantern.yaml · names.yaml sections |
| `area` · `areas` | enums.yaml `area` = 부채의 주제 분류. `Adapter.areas()` = 지식 저장소 안의 영역(폴더) 목록 | enums.yaml · 지식 `Adapter` |
| `name` | lantern.yaml `project.name` = 프로젝트 이름. `Tool.name` · `Adapter.name` = 도구 · 저장소를 가리키는 키 (claude · obsidian) | lantern.yaml · `Tool` · `Adapter` |
| `hook` · `hooks` | `lantern hook` = AI 도구 · git이 부르는 내부 명령. `lantern hooks` = git hook 설치. lantern.yaml `git.hooks` = git hook의 세기 (warn · block). `Tool.hooks()` = AI 도구 설정에 넣는 hook 항목 | CLI · lantern.yaml · `Tool` |
| `rules` | lantern.yaml `references.rules` = 사람이 들이는 사내 규칙 자료의 경로 (안 · 밖). `lantern ref rules` = 밖에 둔 사내 규칙 중 승인한 것을 보여 주는 명령. names.yaml 폴더 `rules` = 문서 폴더 `3. 현재 상태/규칙` (협업 규칙 · 개발 원칙 같은 이 프로젝트의 규칙 문서) | lantern.yaml · names.yaml folders |
| `domain` | lantern.yaml `references.domain` · 폴더 `📚 도메인 지식/` = 도메인 지식 — 필요할 때만 한 절씩 읽는 참고서 (법령 · 업무 규칙 …). 색인은 `lantern ref domain`, 작업이 쓰는 절은 기획의 보호 칸 `domain_refs`. 기획 frontmatter `domain` = 그 작업의 업무 분야 한 단어 | lantern.yaml · names.yaml folders · CLI(`lantern ref domain`) · 기획 frontmatter |
| `deploy` | lantern.yaml `git.deploy` = 배포 때 PR로 올리는 브랜치. 문서 `deploy` = 현재 상태의 배포 문서 "배포" | lantern.yaml · names.yaml |
| `debt_status` | enums.yaml `debt_status` = 부채 카드 하나의 상태 값 목록. 문서 `debt_status` = 부채 전체를 보여 주는 자동 생성 문서 "부채 현황" | enums.yaml · names.yaml docs |
| `result` | names.yaml `acceptance.result` = 수락 기준 줄의 "결과:" 말(상황 · 행동 · 결과). `retro_attrs.result` = AI 회고 줄의 `[결과:: 통과]` 칸 (통과 · 중단) | names.yaml |

## 한 개념, 여러 곳

| 이름 | 뜻 | 쓰는 곳 |
|---|---|---|
| `pr` | PR — 합치기 전에 변경을 확인하는 요청 | lantern.yaml(`git.pr`) · 스킬(`/l-pr`) |
| `idea` · `ideas` | 아이디어 — 아직 작업이 아닌 생각 | lantern.yaml(`idea.capture`) · 문서 · 폴더 · CLI · 스킬 |
| `plan` | 기획 — 작업의 무엇 · 왜 · 수락 기준 | lantern.yaml(`plan.*`) · 문서 · CLI(이해 표시 기록) · 스킬 |
| `design` | 설계 — 기획을 어떻게 만들지, 승인 | lantern.yaml(`design.*`) · 문서 · CLI(승인 기록) · 스킬 |
| `task` · `tasks` | 할 일 — 작업 안의 한 줄 단위 일 | 문서 · CLI · 스킬 |
| `build` | 구현 단계. lantern.yaml `build.*`는 구현 때 쓰는 설정 (확인 명령 · 보고 주기 · 루프) | lantern.yaml · 스킬 |
| `loop` | 구현 반복 — 수락 기준 테스트가 통과할 때까지 자동으로 도는 것. lantern.yaml `build.loop`는 사람이 바라는 것(의도)이고, `lantern loop`는 반복이 실제로 돈 사실(시작 · 시도 · 회차)을 실행 기록에 쓴다. 이후 단계는 설정이 아니라 그 기록을 읽는다 | lantern.yaml · CLI(`lantern loop`) · 스킬 |
| `review` | 구현 뒤 검토 — 테스트를 통과한 구현을 새 문맥의 검토자가 기획 · 설계 · 규칙에 비추어 확인하는 것. lantern.yaml `build.review`(off · on) · `build.review_limit` · `build.review_tool` · `build.review_model`이 설정이고, `lantern review`가 꾸러미 · 판정 기록 · 현황을 맡는다. 코드 리뷰(PR 검토)나 이해 표시와는 다른 것 | lantern.yaml(`build.review*`) · CLI(`lantern review`) · 서브 에이전트(`lantern-reviewer`) · 스킬 |
| `retro` | AI 회고 — 자율 반복이 끝날 때 첫 시도에 통과하지 못한 수락 기준 · 검증과, 구현하다 AI가 막힌 것(`lantern retro note`)을 한 줄씩 쌓는 운영 기록. 폴더 `4. 운영 기록/AI 회고/`(달마다 파일 하나), 문서 `AI 회고`, 줄의 칸 `retro_attrs`, 목록 `retro_*`(enums.yaml), 명령 `lantern retro`. 개발 회고나 작업 기록과는 다른 것 | 폴더 · 문서 · names.yaml · enums.yaml · CLI(`lantern retro`) · 스킬 |
| `integration` · `integrations` | 외부 연동 — 에이전트가 함께 일하는 외부 시스템 (에이전트를 여럿 돌리는 작업 공간 · 이슈 관리 도구 …). lantern.yaml `integrations`에 쓰는 시스템의 이름을 적고(알려진 시스템의 알아보는 법 `commands` · `tools` · `prompts` · `env`는 `resources/integrations.yaml`에서 온다), `lantern integrations add · remove`로 등록 · 해제하며, 실행 기록이 시스템별 호출 · 실패 · 시간 · 그 시스템이 깨운 턴을 남긴다. AI 회고 줄의 칸 `retro_attrs.integration`(`[연동:: hide]`)은 외부 연동 줄의 시스템, 또는 막힘 줄에서 막히게 한 시스템. `project.external`(이 프로젝트의 코드가 바깥 도구 · 서비스에 붙나 — 설계 원칙을 고르는 값)과는 다른 것 | lantern.yaml · names.yaml retro_attrs · CLI(`lantern integrations` · `lantern retro note --integration`) · 실행 기록 |
| `finish` | 작업 마무리 — 합치기와 정리. `lantern work finish`는 작업 하나를 합치고, `/l-finish`는 동시 작업 여러 개를 합친 뒤 현재 상태를 맞춘다 | CLI · 스킬 |
| `work` · `works` | 작업 — 기능 · 변경 하나 = 폴더 하나 | 폴더 · CLI |
| `check` | 문서 양식 검사. lantern.yaml `check.*`는 그 기준 (최대 줄 수) | lantern.yaml · CLI · 스킬 |
| `report` · `reports` | 현황 보고 | lantern.yaml(`report.views`) · 문서 · 폴더 · CLI · 스킬 |
| `learn` | 배우는 선로 — 이해 부채를 지식 저장소와 비교 | lantern.yaml(`learn.*`) · 스킬 |
| `knowledge` | 지식 저장소 (Obsidian · 폴더 · Notion)와 그 연결기 | lantern.yaml · CLI |
| `debt` | 이해 부채와 그 장부 | 폴더 · CLI |
| `debt_card` · `debt_cards` | 부채 카드 — 부채 하나 = 문서 하나 | 문서 · 폴더 |
| `adr` | 결정 기록 (ADR) | 문서 · 스킬 |
| `map` | 문서 지도 (MOC) 갱신 | CLI · 스킬 |
| `part` · `parts` | 영역 — 저장소 안의 하위 프로젝트: 패키지 설정 파일(pyproject.toml · package.json 등)과 자기 AGENTS.md를 가진 폴더. 둘 이상일 때만 영역마다 규칙이 생긴다. 지식 저장소의 `areas`와는 다른 말 | lantern.yaml(`code.parts`) · CLI(`lantern parts`) |
| `ref` · `references` | 참고 자료 — 사람이 들이는 사내 규칙 · 용어 · 도메인 지식 (안 · 밖 경로). 개인 지식 저장소 `knowledge`와는 다른 것 | lantern.yaml(`references.*`) · CLI(`lantern ref`) · 스킬(`/l-ref`) |
| `resume` | 지난 대화 이어 가기 — 어느 AI 도구의 대화든 멈춘 곳부터 | CLI(`lantern resume`) · 스킬(`/l-resume`) |
| `sync` | 문서와 코드 맞추기 | CLI · 스킬 |
| `template` · `templates` | 양식 | 폴더 · CLI · 스킬 |
| `legacy` | 브라운필드의 기존 문서 | 폴더 · CLI |
| `migrate` | 옮기기 — 내용을 잃지 않고 우리 양식으로 옮긴다. `lantern template migrate`는 문서 하나를 양식 하나로, `lantern migrate openspec` · `/l-migrate`는 다른 도구(OpenSpec)의 문서 묶음을 작업 · 아이디어로 옮긴다. 맞는 칸이 없는 내용은 보호 표시 `migrate_bin`("옮기지 못한 내용")에 모인다. DB 마이그레이션 파일과는 다른 것 | CLI · 스킬 · 표시 |
| `principle` · `principles` | 개발 원칙 (설계 원칙 · 코드 컨벤션) | 문서(자동 생성) · CLI |
| `section` · `sections` | 보호 칸 — lantern이 제목으로 찾아 읽고 쓰는 `##` 칸 | lantern.yaml(`docs.sections`) · CLI |
| `glossary` | 용어집 — 이 프로젝트의 용어 · 뜻 · 쓰지 말 표현 표 (`3. 현재 상태/규칙/용어집.md`). 사내 용어집은 `references.terms`로 들인다. 이 저장소의 `GLOSSARY.md`(개발용 이름 표)와는 다른 것 | 문서 · 보호 칸 · CLI(`lantern ref terms`) |
| `unit_log` | 작업 단위 기록 — 사람이 `/l-plan`의 작업 단위 추천을 바꾼 이유 | 문서 · 보호 칸 · CLI(`unit-log`) |
| `data` | 데이터 문서와 그 폴더 (현재 상태 안) | 문서 · 폴더 |
| `screen` · `screens` | 화면 시안 — 문서 · 폴더 · 할 일 줄의 칸 · CLI | 문서 · 폴더 · 할 일 칸 · CLI |
| `diagram` · `diagrams` | 다이어그램 — 복잡한 로직 · 구조 · 개념을 그림 하나와 표로 적은 문서. 폴더 `3. 현재 상태/다이어그램/`(작업 중에는 작업 폴더의 `다이어그램/`), 그림을 고치는 명령 `lantern diagram` | 문서 · 폴더 · CLI |
| `meeting` · `meetings` | 회의록 | 문서 · 폴더 |
| `session` · `sessions` | 세션 기록 — 진행 중인 작업이 없을 때, 대화가 요약되기 직전의 상황을 남기는 문서 (하루 하나) | 문서 · 폴더 |
| `size` | 크기 — 할 일 줄의 `[크기:: 4h]`과 그 값 목록 (15m · 1h · 4h · 8h) | enums.yaml · 할 일 칸 |
