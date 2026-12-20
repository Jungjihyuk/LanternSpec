<div align="center">

<img src="https://raw.githubusercontent.com/Jungjihyuk/LanternSpec/main/assets/Banner.png" alt="LanternSpec — Illuminate the unknown. Show the path taken. Spec-Driven Development for Agentic Software Engineering." width="100%">

<a href="https://pypi.org/project/lanternspec/"><img src="https://img.shields.io/pypi/v/lanternspec?label=release&color=007ec6" alt="PyPI release"></a>
<a href="https://github.com/Jungjihyuk/LanternSpec"><img src="https://img.shields.io/github/stars/Jungjihyuk/LanternSpec?style=social" alt="GitHub Stars"></a>
<a href="https://github.com/Jungjihyuk/LanternSpec/blob/main/LICENSE"><img src="https://img.shields.io/badge/license-MIT-97ca00" alt="license MIT"></a>
<img src="https://img.shields.io/badge/python-3.12%2B-007ec6" alt="python 3.12+">

**English** · [한국어](https://github.com/Jungjihyuk/LanternSpec/blob/main/README.ko.md)

[Visualizing in Obsidian](#visualizing-in-obsidian) · [Install](#install) · [Quick start](#quick-start) · [Skills](#flow-and-skills) · [Compare](#compared-with-other-sdd-tools) · [CLI](#cli-at-a-glance)

</div>

---

Hand the work to an AI agent and still be able to follow what was built, why, and how — all the way through.

- 📄 **Leaves familiar documents** — idea → plan → design → tasks → code, in the document formats teams already know
- 🏮 **Illuminates the unknown** — compares the technologies the AI used with your own knowledge base and tells you what to review and what to learn
- 📈 **Shows the path taken** — kanban, timeline, status report and debt views, all live inside Obsidian

## Visualizing in Obsidian

Open the `docs/` folder as an Obsidian vault and your project's flow, schedule and learning debt come alive with no external dashboard required. The screenshots below illustrate a sample project running two features in parallel (subscription checkout and audit logging).

### 1. Kanban (`Lantern Kanban`) — stages, active AI agents & human gates

<img src="https://raw.githubusercontent.com/Jungjihyuk/LanternSpec/main/assets/Obsidian_Kanban.png" alt="Obsidian Lantern Kanban — cards across Plan, Design, Tasks, Build, and Done columns with active AI model names, design approval gate, human check flags, work durations, and collapsed older days." width="100%">

- **Five-stage flow board** — Plan → Design → Tasks → Build → Done. Click any card to inspect its task table in a read-only modal.
- **Live AI visibility** — cards in Build highlight which task is running right now and which model is on it (`claude-opus-4-6`, `gpt-5.3-codex`, etc.).
- **Human gates stand out** — red badges flag designs awaiting approval; amber badges flag open questions and manual checks so bottlenecks are impossible to miss.
- **Compact Done column** — shows work durations as inline bars and keeps only four finished works open at first (a fuller day gets an `N more ▸` line). Earlier work folds into one-line summaries that grow from days to weeks, months, quarters and years the further back they are (`11/23 – 11/29 · 2 works · 1 h ▸`), and opens as a tree when clicked. You can also pick the unit yourself.
- **Works without Obsidian** — the same board is also written as a single file, `.lantern/kanban.html`. Open it in any browser or in an AI app's browser pane (e.g. Hide). It is rewritten whenever a work changes, so just reload; it stays out of git.

### 2. Timeline (`Lantern Timeline`) — stage bars, actual durations & drag-to-plan

<img src="https://raw.githubusercontent.com/Jungjihyuk/LanternSpec/main/assets/Obsidian_Timeline.png" alt="Obsidian Lantern Timeline — colored stage bars per work, striped active bars, dependency arrows, folded idle gaps, and a right-hand No date yet tray with draggable size chips." width="100%">

- **Stage bars and real time** — each work row shows when planning, design, task breakdown and build took place. Completed tasks show actual duration; active tasks render as striped bars extending to the vertical "now" line.
- **Fine-grained scale & folded idle gaps** — automatically scales to 5m–1h columns so fast AI bursts still read like a clear staircase, while idle gaps collapse into hatched strips (`⋯ 15 h ⋯`). Works that finished before the visible days fold into one `N earlier works ▸` row, so the chart doesn't grow taller as works pile up.
- **Dependencies & drag-to-plan** — `[after::]` prerequisites appear as curved arrows. Undated tasks wait with their size (`T05 · 1h`) in the right-hand **No date yet** column — drag one onto a slot or resize its ends to write `[planned::]` and `[due::]` directly back into `Tasks.md`.
- **Works without Obsidian** — like the kanban, the chart is also written as a single file, `.lantern/timeline.html`. That file is for looking only; drag tasks to plan them in Obsidian.

### 3. Status Report & Debt Status — 3-line summary and 🧠 Understanding · 🛠 Competency · 🧱 Technical debt

<img src="https://raw.githubusercontent.com/Jungjihyuk/LanternSpec/main/assets/Obsidian_Report_Debt.png" alt="Obsidian Status Report and Debt Status — at-a-glance summary, 3-line summary, report delta, Understanding/Competency/Technical debt matrix by topic, and open debt cards ranked by times asked." width="100%">

- **Pick right back up (`Status Report.md`)** — active work counts, task completion, designs awaiting approval, doc-code drift, a 3-line summary and deltas since the last report sit right at the top.
- **Three kinds of debt in one matrix (`Debt Status.md`)** — tracks **🧠 Understanding** (explained once, not yet internalized), **🛠 Competency** (understood in theory, not yet practiced hands-on) and **🧱 Technical** (code debt) across topics, highlighting non-zero counts at a glance.
- **Connected to your knowledge base** — open cards sort by times asked with status (`🌱 New` · `🤔 Asked again` · `✍️ Practicing`) and direct links to your notes so you know what to review or practice next.

<details>
<summary><b>Obsidian setup & recommended plugins</b></summary>

Opening `docs/` as an Obsidian vault already includes preconfigured styling (`docs/.obsidian/`).

```bash
lantern obsidian plugins     # downloads Dataview, Metadata Menu & Excalidraw official releases + installs bundled Lantern Timeline & Lantern Kanban
```

- **Stage folder colors, icons, callouts & mode indicator** — works cleanly on top of any Obsidian theme; the reading/editing toggle reflects the current mode instead of the next mode.
- **Table-like `Tasks.md`** — keeps plain one-line Markdown tasks in the file while aligning size, prerequisite and acceptance criteria into neat right-hand columns.
- **Choice menus from `enums.yaml`** — Metadata Menu dropdowns stay automatically synced when you rename statuses or kinds.
- **Edit diagrams in Obsidian** — Excalidraw opens the `.excalidraw` files in place. If a drawing file ever ends up empty or damaged, `lantern check` says so and shows the command that brings back the last good copy in git, so commit drawings often.
- **Works without plugins too** — enable community plugins (turn off restricted mode) when Obsidian first prompts; turn off any view in settings and reports fall back to standard Markdown tables and Mermaid charts. Plugin binaries and `workspace.json` stay out of git so teammates simply run the same command.

</details>

## Install

Requirements: Python 3.12+ · git · [uv](https://docs.astral.sh/uv/)

```bash
uv tool install lanternspec      # installs the lantern command
cd my-project
lantern install --language en    # installs skills, rules and hooks into this project (Claude Code by default)
```

Then call `/l-init` inside your AI tool (`$l-init` in Codex).

- **Language:** documents, skills, rules and CLI messages come in both **English** (`--language en`) and **Korean** (the default), chosen on first install and saved in `lantern.yaml`.
- **Using several AI tools:** `lantern install --language en --tools claude,codex,antigravity`
- **Skills live in your project:** they are written directly into the repository rather than installed as a global plugin — called without a prefix (`/l-init`) and shared with your team through git.
- **Upgrading to a new version:** `uv tool upgrade lanternspec` → `lantern upgrade`. If a release changes the document folder layout, it previews every move and stops — review it, then run `lantern upgrade --apply` (moves via `git mv` to preserve history, rewrites links, and creates a single commit).

## Quick start

```text
/l-init                       answer adaptive questions → lantern.yaml · docs/ · draft project definition · design principles
/l-idea dark mode support     record an idea right away → 1. Ideas/IDEA-001
/l-plan IDEA-001              what and why, with acceptance criteria → 2. Work/W-001 …/Plan.md
/l-design W-001               how — only the structure, screens and data that change; approved by you
/l-task W-001                 an ordered task list
/l-build W-001                implement → test → one commit per task, report with evidence → merge into current state
/l-pr                         open a pull request that fits the branch flow (if you use PRs)
/l-report                     kanban · timeline · debt · a three-line status report
```

`lantern` numbers every document sequentially.

| ID | Meaning |
|---|---|
| `IDEA-001` | idea #1 |
| `W-001` | work item #1 (one bundle from plan to build) |
| `W-001-T02` | the 2nd task of work item #1 |
| `D-001` · `ADR-001` | debt card · decision record |

### Commands for checking where you are

| Command | When to use it |
|---|---|
| `lantern status` | when picking work back up — shows active works, next task and open questions in three lines |
| `lantern doctor` | right after installing, or when something feels off — verifies install, config, folders, AI tool versions and hooks against `lantern.yaml` |
| `lantern --help` | when you forget a command — options per command with `lantern <command> --help` |

## Flow and skills

Concept definitions and cross-references live in [Concepts](https://github.com/Jungjihyuk/LanternSpec/blob/main/CONCEPTS.md). To modify LanternSpec itself, start with the [design rationale](https://github.com/Jungjihyuk/LanternSpec/blob/main/RATIONALE.md), which explains why the flow, folders and rules are shaped the way they are.

<img src="https://raw.githubusercontent.com/Jungjihyuk/LanternSpec/main/assets/Workflow.png" alt="LanternSpec workflow — /l-init once, then /l-idea → /l-plan → /l-design → /l-task → /l-build for each work, merged into the current state when done; when unfamiliar tech comes up /l-learn compares it with the knowledge base and records debt cards in the project; /l-report any time." width="100%">

### Core flow (these 6 skills run end-to-end on their own)

| Skill | What it does | What it leaves |
|---|---|---|
| `/l-init` | configures document structure, design principles and branch flow through adaptive questions (new or existing · team size · project type · server · knowledge base · design tool · tech stack) | `lantern.yaml`, `docs/`, project definition, MOC, design principles |
| `/l-idea` | captures an idea from conversation verbatim + summarized — each kind (feature · improvement · bug · experiment · tech review) has its own template, with outcomes filled in afterwards | `1. Ideas/IDEA-001 …` |
| `/l-plan` | what and why — creates a work folder and acceptance criteria | `2. Work/W-001 …/Plan.md` |
| `/l-design` | how — only the architecture, diagrams (complex logic), screens and data (DBML) that change, wireframes, behind an approval gate | `Design.md`, `Diagrams/`, `Screens/`, ADR |
| `/l-task` | an ordered task list (sizes `15m · 1h · 4h · 8h` · acceptance criteria · dependencies · spike tasks) | `Tasks.md` |
| `/l-build` | implement → test → one commit per task, report **with evidence**, verify screens in a browser, run optional independent review, then merge into Current State | code, `Log.md` |

<details>
<summary><b>14 additional skills (learning · references · checks · reports · collaboration · migration)</b></summary>

#### Learning & references
| Skill | What it does | What it leaves |
|---|---|---|
| `/l-learn` | compares unfamiliar tech with your knowledge base → 🟢 · 🟡 · 🔴, debt cards and draft study notes | `📒 Debt/Cards/D-001 …` |
| `/l-ref` | brings in company rules, glossaries and domain knowledge, indexes them by section and gets each section's use approved | index, company rules in `AGENTS.md`, `Glossary.md` |
| `/l-domain` | finds the matching section in the domain index and reads only that section verbatim | (the plan's "Domain Knowledge Used") |
| `/l-adr` | records decisions that are hard to reverse | `Decisions/ADR-001 …` |

#### Reporting, checks & continuity
| Skill | What it does | What it leaves |
|---|---|---|
| `/l-report` | kanban · timeline · domain · traceability · debt · doc-code alignment · AI evaluation (`eval`) + a 3-line summary | `4. Operations/Reports/Status Report.md` |
| `/l-check` | format check (required sections · values · links · versions · IDs · length · timestamps) | — |
| `/l-sync` | finds where documents and code disagree and brings them back in line | — |
| `/l-map` | updates the MOC (document map) | `Docs MOC.md` |
| `/l-resume` | carries on an earlier conversation — from any AI tool, right from where it stopped even if interrupted | — |

#### Collaboration, parallel works, templates & migration
| Skill | What it does | What it leaves |
|---|---|---|
| `/l-pr` | drafts the PR title and body matching your branch flow and opens it once confirmed (never merges) | — |
| `/l-parallel` | checks shared decisions and ordering across multiple works, records ADRs, then opens a git worktree per work | ADR |
| `/l-finish` | gathers manual checks in the base folder, merges finished parallel works one by one, then updates Current State, archives and reports once | Current State, `Archive/` |
| `/l-template` | create, refine and migrate templates without losing content | `0. Templates/…` |
| `/l-migrate` | migrates changes from another tool (OpenSpec) into archived works, active works or ideas (originals kept, previewed before applying) | `2. Work/` · `1. Ideas/` |

</details>

### How it works
- **Scripts handle the format, the AI writes the content.** Numbering, files, folders, checks and status changes all go through the `lantern` CLI; the AI only writes prose and code.
- **Every document starts from a template.** The AI fills in `{{blanks}}`; altering the required section structure is flagged immediately.
- **Every skill closes the same way.** Document-editing skills run `lantern close <skill>`: format check → map update → report refresh → run log. `/l-plan`, `/l-design`, `/l-task` and `/l-adr` can auto-commit their work docs (`docs.commit: auto | manual`).
- **Show before writing.** Designs and Current State updates are summarized and approved first (`/l-idea` is the only exception).
- **Your knowledge base is read-only by default.** Notes are written only after explicit approval.

## Document structure

Documents live in one folder per work item, while the MOC (document map) groups them by stage. Folder and file names match the language set in `lantern.yaml` (English or Korean).

```text
docs/
├─ Docs MOC.md           document map + view by stage (lantern map rewrites the marked block)
├─ 0. Templates/          templates you refine over time · _meta/enums.yaml (single source of status & kind names)
├─ 1. Ideas/              new · reviewing ideas (others auto-sorted into status folders: In Progress/ · Done/ …)
├─ 2. Work/W-001 …/       plan · design · tasks · log — the only place edited while working
│   └─ Archive/           archived works
├─ 3. Current State/     what the system looks like now — updated only when work finishes, after approval
│   └─ Rules/ (Tech Selection Criteria · Task Breakdown Rules · Repository File Rules · Design System · Development Principles · Glossary …)
│      · Diagrams/ (drawings and tables of complex logic, structures and concepts)
│      · Decisions/ (ADRs · Component Cards) · Deployment and Operations/
├─ 4. Operations/        reports · session logs · AI Retro/ · (teams of 2+) meeting notes
├─ 5. Legacy Docs/       (existing projects) original documents, kept untouched
├─ 📒 Debt/              one card per debt · Debt Status.md · Note Drafts/
└─ 📚 Domain Knowledge/  laws · policies · business rules (indexed in Domain Knowledge MOC)
```

Which documents are created depends on your `/l-init` answers (`lantern.yaml`; inspect with `lantern profile docs`).

- Projects with a UI add `Design System.md` (aligned with `DESIGN.md`); mobile apps add deployment and platform-integration docs.
- Teams of two or more add collaboration rules and meeting notes.
- To keep documents off the remote repository, use `lantern docs-mode local`. Documents stay on a `docs-local` branch whose push is blocked.
- Protected sections that `lantern` reads or writes (such as "Now" in a log) can still be renamed or removed — `lantern` won't re-insert them silently; `lantern check` asks whether the change was intentional (`lantern sections`). See `0. Templates/_meta/Protected Sections.md`.

### Branch flow & parallel works

One work item maps to one branch. `/l-init` lets you choose how finished work merges, and `lantern work flow` recommends a strategy based on existing branches and remotes.

| Flow | How it goes | Good for |
|---|---|---|
| A. Keep it simple | work → default branch | starting out, or shipping fast solo |
| B. Separate development from deployment | work → `dev`, then a PR from `dev` to the default branch when deploying | services that deploy automatically on default-branch pushes |
| C. A PR for each work | work → PR → base branch | teams using code reviews |
| D. Keep what you use now | records only where work merges; branches stay as they are | projects with an established git strategy |

Work branches default to `work/W-012` and can be customized via `git.branch` in `lantern.yaml`:

```yaml
git:
  branch: feature/{id}-{slug}   # → feature/W-012-login (blanks other than {id} are named per work)
```

To run multiple works concurrently, check shared files and record shared ADRs with `/l-parallel`, run `/l-build` in each work's git worktree, and merge them together from the base folder with `/l-finish`.

```mermaid
flowchart LR
    P["/l-parallel (overlap check · shared ADRs)"] --> W1["worktree W-011 (/l-build)"]
    P --> W2["worktree W-012 (/l-build)"]
    W1 --> F["/l-finish (collect human checks · merge)"]
    W2 --> F
    F --> C["Current State · Archive · Report"]
```

## Managing unfamiliar tech — knowledge base, debt & AI retro

LanternSpec draws a clean line between **what you don't know yet** (tracked as debt cards against your knowledge base) and **what the AI got stuck on** (tracked in the AI retro).

```mermaid
flowchart TD
    Q["Unfamiliar tech or blocker during work"] --> WHO{"Who hit it?"}
    WHO -->|"Human asked or chose to track"| KB["Compare with Knowledge Base (Obsidian · Folder · Notion)"]
    KB --> G["🟢 Note exists → link note"]
    KB --> Y["🟡 Asked again → review reminder (+1 count)"]
    KB --> R["🔴 No note yet → propose study note draft"]
    Y --> D["📒 Debt Card (🧠 Understanding · 🛠 Competency · 🧱 Technical)"]
    R --> D
    WHO -->|"AI got stuck while building"| RETRO["4. Operations/AI Retro/ (lantern retro note · show)"]
```

There are three kinds of debt:

| Kind | Meaning |
|---|---|
| 🧠 Understanding | you follow it when explained, but it isn't yours yet. Reopened automatically if you ask again after resolving it |
| 🛠 Competency | you understand it in theory but haven't built it yourself, or a blocked idea requires it. Practiced through exercises (`lantern debt promote`) |
| 🧱 Technical | debt left in the codebase (technical debt) |

Every knowledge base supports the same four operations: search · read · propose · write (`lantern knowledge …`).

| Knowledge base (`knowledge.type`) | How | Writing |
|---|---|---|
| `obsidian` · `folder` | reads Markdown files directly | creates notes after approval (drafts only with `propose_only`) |
| `notion` | searches page titles & properties; reads nested blocks | creates a page or database row after approval (drafts only with `propose_only`). Connect via `lantern knowledge setup notion` |

- **Exclude private folders (`knowledge.deny` · `lantern guard`)**: list folders the AI must not open in `knowledge.deny` (or allowlist via `knowledge.allow`). To stop the AI tool itself from opening excluded folders directly, launch it inside an OS sandbox with `lantern guard -- claude` (macOS and Linux with bubblewrap; works with `claude`, `codex` and `agy`).
- **AI Retro (`4. Operations/AI Retro/`)**: records AI build blockers (`lantern retro note`), loop failures and review issues as two-tier bullets (failure details + weakness/remedy/hypothesis judgment) in monthly logs; inspect any run with `lantern retro show <run-id>`.

## Supported AI tools

| Tool | Skills | Rules | Agent hooks & tool config |
|---|---|---|---|
| Claude Code | `.claude/skills` | `AGENTS.md` (adds `@AGENTS.md` to an existing `CLAUDE.md`) | `.claude/settings.json`, `.claude/agents/lantern-reviewer.md` (when `build.review: on`) |
| Codex | `.agents/skills` (`$l-…`) | `AGENTS.md` | `.codex/hooks.json`, `.codex/config.toml` (commit permissions & git hook protection) |
| Antigravity CLI (`agy`) | `.agents/skills` | `AGENTS.md` | `.agents/hooks.json` (excludes save-before-compaction — no compaction hook) |

- **Rules live in `AGENTS.md`.** LanternSpec manages only the `<!-- lanternspec:start -->` block and leaves everything outside it untouched. If a rules file exceeds what your installed tools read in full, `lantern doctor` warns you.
- **Codex and Antigravity share `.agents/skills`.** When both are installed, skill bodies use `/l-build` and `AGENTS.md` instructs Codex to use `$` instead.

## Keeping documents and code in line

LanternSpec wires deterministic script checks into git hooks, AI agent hooks and GitHub CI so documents and code stay aligned with the same rules every time.

```mermaid
flowchart LR
    A["AI chat: instant format check"] --> B["Pre-commit: schema log check"]
    B --> C["Commit msg: task ID check"]
    C --> D["Pre-push: block local docs"]
    D --> E["GitHub CI: docs · lint · tests · PR"]
    E --> F["On demand: lantern scan"]
```

| Stage | What it does | Example |
|---|---|---|
| While talking to the AI | injects current status at session start and validates format as soon as a document is written | flags immediately if the AI deletes a required plan section |
| Just before a commit | inspects staged changes to verify matching records exist | warns when database migrations changed without a note in `Log.md` |
| After the commit message | checks that the message links back to its task | warns when no task ID (e.g. `[W-001-T02]`) is present |
| Just before a push | prevents local-only branches from leaking to the remote | blocks pushing `docs-local` |
| After pushing to GitHub | runs the same checks on GitHub CI for every contributor | fails CI on broken doc format, lint, type checks or tests; checks work IDs in PR titles & commits |
| On demand | scans commit history to list doc-code drift (`lantern scan`) | lists documents whose linked code changed without a doc review |

- **Warnings by default.** Work is never blocked unless you set `git.hooks: block` in `lantern.yaml`.
- **Irreversible mistakes are always blocked.** Pushing a local-only documents branch is blocked regardless of settings.

```bash
lantern hooks install              # enables commit & push hooks (/l-init offers to install)
lantern install --ci               # adds GitHub Actions workflow (disable with --no-ci)
lantern install --pr-template      # adds a GitHub PR template
lantern install --commit-template  # adds and configures a commit message template
```

## References — company rules, terms & domain knowledge

Keep your existing material as-is and index it by section so the AI reads only the exact sections it needs (`/l-ref`). References can live inside or outside the repository (`~/…`).

| Material | When it is read | How |
|---|---|---|
| Company rules | always | each section's scope and strength are approved, then copied verbatim into the matching `AGENTS.md` |
| Terms | when needed | `lantern check` catches "words to avoid" from the glossary across your docs |
| Domain knowledge | only the needed section | sections picked from the `📚 Domain Knowledge/` index attach to a work's plan and load when their task starts |

- **External material never enters git.** Its paths, titles and index stay inside `.lantern/`.
- **Read sections by address.** `lantern ref read "Privacy#Retention period"`
- **Convert office & PDF files.** `lantern ref convert --apply` converts PDF, Word, PowerPoint and HWP into sectioned Markdown (and Excel/CSV into sheet/column/row cards) alongside the original, tagging conversion quality (e.g. scanned PDFs with no text). PDF conversion requires `pdftotext` (poppler).

## Design principles, build mode, cross-tool review & design tools

### Post-build cross-tool review (`build.review` · `build.review_tool`)
After a build finishes, a **fresh-context reviewer** can check the diff against your plan and rules without inheriting the builder's conversation or blind spots. Set `build.review_tool` (`claude`, `codex` or `antigravity`) to review with a different AI tool than the one that wrote the code.

```mermaid
flowchart LR
    B["Builder AI (e.g. Claude Code)"] --> P["lantern review pack (plan · rules · diff only)"]
    P --> R["Independent Reviewer AI (sub-agent or Codex · Antigravity)"]
    R --> V["Verdict parsed & logged · AI Retro"]
```

- Enabling `build.review: on` installs `.claude/agents/lantern-reviewer.md` for Claude Code; setting a different `build.review_tool` prints the exact fresh-context command (`claude -p`, `codex exec`, `agy --print`) via `lantern review pack`.
- Verdicts are parsed directly from the reviewer's output by code — never paraphrased by the builder agent.

### Design principles & code conventions
Selects design principles and code conventions from curated tables based on the project type chosen in `/l-init` and measured codebase size (LOC and team size).

- **Supported languages:** Python · TypeScript · Swift · Rust · Go (essentials go into `AGENTS.md`; full rationale goes into `Development Principles.md`).
- **Monorepos & sub-projects (`lantern parts`):** when multiple subfolders have their own package file (`pyproject.toml`, `package.json`, …), each part gets its own `AGENTS.md` and CI checks, and hooks deliver folder-level rules to tools that don't load nested `AGENTS.md` natively (Codex · Antigravity).
- **Brownfield-friendly:** existing lint and format configs are recorded, never overwritten. Existing projects start with warning-only CI lint and can switch to `build.ci_lint: block` once clean (skip heavy parts with `ci: false`).
- **Scales with your codebase:** when the project crosses a size threshold, `lantern doctor` asks whether to step principles up a level. Set code comment language separately with `project.comment_language`.
- **Commands:** `lantern principles show` · `lantern lint`

### Build mode & evaluation
- **Per-axis recommendations (`lantern build-mode suggest`)**: analyzes codebase size, active works, test coverage and past runs to recommend one axis at a time — **loop scope** (per-task check vs. auto-loop until acceptance tests pass, `--apply`), **task delegation** (`[P]` sub-agents) and **parallel works** (worktrees).
- **AI evaluation (`lantern eval`)**: compares cost (time · tool calls) and quality (wrap-up format errors) across skills, models and settings. For Claude Code it also tracks MCP server and plugin calls/failures; record why each component was added on a component card (`lantern scaffold component`). It also compares works done with an outside system (`lantern integrations add hide`; `orca` · `t3code` · `herdr` are known by name too) against works done with LanternSpec only.

### Design tools & screen verification
- **Design System (`3. Current State/Rules/Design System.md`)**: captures shared colors, typography, spacing and components for UI projects (read by `/l-design` before mockups) and follows `DESIGN.md` if already present in the repo.
- **Wireframes & visual diff**: supports Claude Design (drawing directly on a canvas in Claude Code) plus Figma and Canva via MCP. Import mockups with `lantern screen import` and highlight visual diffs with `lantern screen compare`.
- **Browser checks**: `/l-build` opens built screens in the AI tool's browser to verify acceptance criteria, leaving "Waiting for a person" when it can't (`verify.browser`). Final visual sign-off against mockups is always your call.

## Compared with other SDD tools

| | [Spec Kit](https://github.com/github/spec-kit) | [OpenSpec](https://github.com/Fission-AI/OpenSpec) | 🏮 **LanternSpec** |
|---|---|---|---|
| Flow | constitution → specify → plan → tasks → implement → converge | explore → propose → apply → archive | idea → plan → design → tasks → build (+ learn · report) |
| Documents | spec · plan · tasks per feature | proposal · requirements · design · tasks folder per change | 37 familiar document templates (plan, design, tasks, log …) |
| When done | repeat implementation until converged | merge requirements into specs and archive | merge into Current State docs after approval, then archive |
| Strengths | swap processes via extensions, presets and workflows; bug-fix and idea-assessment extensions | lightweight, no enforced phases, brownfield-first, cross-repo planning (beta) | Obsidian visualization (kanban · timeline), knowledge-base comparison (understanding · competency · tech debt), cross-tool review, automatic design principles |
| AI tools | many coding agents | 30+ | Claude Code · Codex · Antigravity |
| Install | Python 3.11+ · uv | single binary · npm · Homebrew | Python 3.12+ · uv |
| Document language | English (README in several languages) | English | Korean · English |

## CLI at a glance

Most commands are invoked automatically by skills. The ones you'll run directly in your terminal:

```text
setup & check   install [--language] [--tools] [--ci] · upgrade [--apply] · doctor · status
visual & guard  obsidian plugins · hooks install · guard -- <tool> · docs-mode local|shared
report & retro  report · eval · retro show <run-id> · scan · build-mode suggest · lint
```

<details>
<summary><b>Full CLI command reference</b></summary>

```text
setup      install [--language] [--tools] [--ci|--no-ci] [--pr-template] [--commit-template] · upgrade [--apply] · doctor · build-mode suggest · guard -- <tool>
profile    profile show|docs|write|set · principles show|detect · parts [add|ignore] · enums list|rename · sections list|rename|off|on
documents  scaffold init [--plan] | work | doc | idea | adr | component | meeting | custom · new-id · map · meta get|set
checks     check [--changed] [--epic W-012] · check-pr · lint [--ci] · check-dbml · dbml render|from-sql|diff
work       task next [--all]|start|done|reopen|ac|list|estimate · task add [--parallel] [--spike] · pack · screen import|compare · diagram new|show|set|add|connect|remove|render|keep
           work branch|start|list|overlap|finish|archive|stage|flow · plan understand · design approve · loop start|attempt|finish|status · review pack|record|status · unit-log add · idea find|status
learning   knowledge search|read|propose|write|areas|properties|setup · debt find|new|ask|resolve|promote|practice|known|status|list
reports    report [--views] [--summary] · status · resume [--session] [--more] · scan [--tests] [--ci] · sync adopt · eval · retro add|note|judge|confirm|review|show · integrations list|add|remove · obsidian plugins
templates  template list|show|lint|level|bump|outdated|diff|usage|new|migrate · legacy adopt [--apply]|todos · migrate openspec [--apply]
references ref list|check|index|read · tag|exclude|rules · terms|term|glossary|candidate · domain|describe|attach · convert [--apply]|preview
git        hooks install|uninstall|status · docs-mode local|shared
wrap-up    close <skill>
```

</details>

## License

[MIT](https://github.com/Jungjihyuk/LanternSpec/blob/main/LICENSE)
