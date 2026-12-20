# Changelog

**English** · [한국어](https://github.com/Jungjihyuk/LanternSpec/blob/main/CHANGELOG.ko.md)

All notable changes to this project are recorded here, version by version.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.6.5] - 2026-12-20

Upgrade: `uv tool upgrade lanternspec` → `lantern upgrade` in each project (refreshes the `/l-init` · `/l-design` · `/l-build` skills, the Design and Architecture templates and the Obsidian settings, and adds the Diagram template). To edit drawings in Obsidian, run `lantern obsidian plugins` once more to get Excalidraw

### Added
- **Diagrams for complex logic** — decisions with many branches, tangled structures and concepts that need explaining are kept as Excalidraw drawings in one fixed frame. The drawing has only short words and a table has the exact conditions, joined by numbers such as `D1`. While a work is in progress they sit in `Design.md`; if the code still works that way afterwards, they stay in `3. Current State/Diagrams/`
- **`lantern diagram new|show|set|add|connect|remove|render|keep`** — makes and edits drawings. The command finds the place of each box and never rearranges a layout a person made. It also writes the `.svg` that documents and GitHub show
- **`/l-design` · `/l-build` look after diagrams** — logic with three or more branches is drawn during design, and when the work ends the AI checks whether to keep it in the current state
- **Following drawings a person changed** — after you edit a drawing in Excalidraw, `lantern close` makes the `.svg` again and says when the numbers in the drawing and the table differ
- **Empty or damaged drawings are reported** — when a drawing file is empty or damaged, `lantern check` · `lantern close` · the git hook say so and, if git has a good copy, show the command that brings it back. `lantern close` doesn't commit such a drawing, and a work that has one isn't archived

### Changed
- **Excalidraw joins the recommended Obsidian plugins** — the plugin question in `/l-init` and `lantern obsidian plugins` now get Excalidraw too, so drawings open in Obsidian for editing
- **Obsidian's file list shows `.excalidraw` · `.dbml` files too** — files Obsidian can't open itself are now listed. If you turned this setting off yourself, it stays off

## [0.6.4] - 2026-12-19

Upgrade: `uv tool upgrade lanternspec` → `lantern upgrade` in each project (refreshes the `/l-report` skill and the Obsidian timeline plugin; run `lantern report` once afterwards to create the HTML files)

### Added
- **Kanban and timeline without Obsidian** — `lantern report` also writes `.lantern/kanban.html` and `.lantern/timeline.html`. Open them in any browser or in an AI app's browser pane to see the same charts as in Obsidian. They are rewritten whenever a work changes, so just reload, and they stay out of git. They are for looking only; drag tasks to plan them in Obsidian
- **`/l-report` opens the chart for you** — ask to see the kanban or the timeline and the AI opens that file in the browser pane of the app the conversation is in, else in the default browser
- **Register Orca · T3 Code · Herdr by name alone** — with just `lantern integrations add orca` (or `t3code` · `herdr`), calls and waiting time are recorded. When a session starts inside one of these tools and it is not registered, the AI asks once whether to register it. Orca notices covering several messages and messages from the terminal version of Herdr cannot be recognised, so the wait before them counts as waiting on a person

### Fixed
- **AI working time showing 0 minutes or far too little** — a turn that opened before the first task started or ended after the last task was done was dropped entirely from the AI retro and from `lantern eval`'s comparison of works done with and without other tools. It now counts for the part that overlaps the work. `lantern eval` recalculates past works from the log it has, but AI retro rows already written do not change
- **The turn that wraps up a work was missing from the AI retro** — the calls · failures · time of that still-running turn are now counted too
- **The timeline's fold marks were not showing** — the ▸ ▾ before each work's name are back

## [0.6.3] - 2026-12-11

Upgrade: `uv tool upgrade lanternspec` → `lantern upgrade` in each project (refreshes the `/l-build` skill, the hooks and the Obsidian kanban plugin)

### Added
- **Work with outside systems is recorded** — when the AI works with an outside system (e.g. Hide), the run log keeps each system's calls · failures · time in calls, the turns that system opened and the wait before them, and whether a session or task ran under that system
- **`lantern integrations list|add|remove`** — register and remove outside systems. A known system (for now `hide`) needs only its name, and only the name goes into `integrations:` in `lantern.yaml`; for others, say how to recognise them with `--command` · `--tool` · `--prompt` · `--env`
- **Registration question** — when a session starts inside a known system that is not registered, the AI asks once whether to register it
- **Outside-system rows in the AI retro** — when a work wraps up, each outside system it used gets one row: calls · failures · time in calls · time waiting on it · time the AI worked · total time. Note what an outside system got you stuck on with `lantern retro note … --integration <system>`
- **Outside-systems section in `lantern eval`** — compares works done with outside systems · with LanternSpec only · unknown (no record) by elapsed time · AI working time · outside wait · person wait · failures · first-try pass rate · review rounds, with totals per system
- **Worktree hook warning** — when a worktree has no hook settings for the AI tool (git does not track them), `lantern doctor` and `lantern integrations add` warn that agents in that checkout are not recorded

### Changed
- **One run log in the main checkout** — agents working in worktrees now log to the main checkout's `.lantern/runs.jsonl`. Each line says which checkout wrote it, and the log survives removing a worktree

### Fixed
- **Clicking a kanban work card showed only its header** — in 0.6.2 the window of a work with a design approval date stopped before the progress, next step and task table. They show again

## [0.6.2] - 2026-12-08

Upgrade: `uv tool upgrade lanternspec` → `lantern upgrade` in each project (refreshes the Obsidian kanban plugin; run `lantern report` once afterwards to bring in the new labels)

### Added
- **Period grouping in the kanban Done column** — finished works are grouped in larger units the longer ago they finished: days for the last 7 days, weeks up to a month, months up to three months, quarters up to a year, and years before that. Clicking a line opens it one unit finer, and opened periods are joined by tree lines
- **Pick the Done column's unit** — choose one of `Auto · Day · Week · Month · Quarter · Year` above the Done column to group by that unit only; the choice is remembered per vault

### Changed
- **Period lines replace the "N works from before" line** — older works show up as period lines too. The number in the Done column header now counts every finished work

### Fixed
- **Kanban showing raw JSON after upgrading to 0.6.1** — until the report was regenerated, the new plugin lacked a label it needed and couldn't draw the board. It now falls back to a default label
- **Closing an open day opened other days** — closing one day now leaves the others as they are

## [0.6.1] - 2026-12-08

Upgrade: `uv tool upgrade lanternspec` → `lantern upgrade` in each project (refreshes the `/l-build` · `/l-finish` skills, the Obsidian kanban and timeline plugins, and the document styles)

### Added
- **Earlier works fold on the timeline** — works that finished before the visible days fold into one "N earlier works ▸" row at the top, which opens on a click. It is worked out again once scrolling stops, so going back in time brings those works back

### Changed
- **Kanban Done column shows four rows** — only four finished works show at first. A day with more than four shows four and an "N more ▸" line that opens the whole day; earlier days fold into one line of date · count · time worked
- **Non-zero debt counts stand out** — open debt counts are bold in the debt status, and in Obsidian table headers are tinted and non-zero cells highlighted. The kind column of the open debt card table gets its icon

### Fixed
- **Documents left uncommitted after a work wrapped up** — `/l-build` and `/l-finish` archived a work without committing its documents, so `lantern upgrade --apply` stopped on uncommitted changes. Now `lantern close … --commit` runs last and commits the work moved to the archive, the files gone from its old place, idea cards moved to their status folder, and the documents that link into it (current state · debt cards) together (`docs: W-012 Archive [W-012]`). The same holds when documents live on their own branch (`docs-local`)

## [0.6.0] - 2026-12-06

**How to move:** commit your docs, then run `lantern upgrade --apply` — idea cards move into status folders (one commit), `In Work` is renamed `In Progress`, and ideas whose works already finished become `Done`. Links to `1. Ideas/IDEA-…` paths from outside docs are not rewritten.

Upgrade: `uv tool upgrade lanternspec` → `lantern upgrade --apply` in each project (moves idea cards into status folders and refreshes the Obsidian kanban plugin and the `/l-idea` · `/l-build` skills)

### Added
- **Idea status `Done`** — when `lantern work archive` archives a work and every work the idea became is done, the idea becomes `Done` by itself. An idea split over several works is done when the last of them is
- **Idea counts per status in the MOC** — the ideas section of the docs MOC starts with one line of counts per status, and its table is split by status

### Changed
- **Idea cards live in status folders** — new and reviewing cards sit right under `1. Ideas/`; the rest move by themselves into a subfolder named after their status (`In Progress/` · `Done/` · `On Hold/` · `Blocked/` · `Dropped/`), with links to the card rewritten. Renaming a status with `lantern enums rename` renames its folder too
- **`In Work` → `In Progress`** — the status of an idea that became a work in planning is renamed (Korean `작업됨` → `작업 중`)
- **A shorter done column in the kanban** — the done column shows whole days open while they fit in eight rows (the newest day always), and folds earlier days into one line of date · count · time worked that opens on a click

## [0.5.2] - 2026-12-02

Upgrade: `uv tool upgrade lanternspec` → `lantern upgrade` in each project (refreshes the `/l-build` skill and the AI retro template)

### Added
- **`lantern retro show <run ID>`** — shows one run's retro entries and its run log (loop rounds and each review round's issue list) in one place. `retro add` now also shows the failure or review issues next to each entry to judge

### Changed
- **AI retro entries come in two tiers** — the top line holds the time, the work (with its title), tries, result and run; under it a `detail` line says what failed (failing tests or a summary of review issues) and a `judgment` line holds the weakness, remedy, hypothesis, suggestion and confirmation. Old one-line entries are still read
- **`/l-build` fills in the retro before stopping** — when the loop stops as invalid or at its round limit, or the build review hits its round limit, the AI fills in the retro judgment first and then hands over to the person
- **The review retro entry is named `구현 검토`** — in newly created Korean projects review entries are written as `[검증:: 구현 검토]` (an existing project's `enums.yaml` is left as it is)

## [0.5.1] - 2026-12-02

Upgrade: `uv tool upgrade lanternspec` → `lantern upgrade` in each project (refreshes the `/l-build` skill and the `lantern-reviewer` sub-agent install)

### Added
- **Post-build review with another AI tool — `build.review_tool`** — set it to `claude`, `codex` or `antigravity` and a tool other than the one that built the work reviews it in a fresh context (e.g. build with Claude, review with Antigravity). `lantern review pack` prints that tool's command (`claude -p` · `codex exec` · `agy --print`), and `review record --tool` and `review status` keep which tool reviewed. Left empty, the building tool reviews as before

### Changed
- **Creating a document moves the work's stage forward** — making a design or task document with `lantern scaffold doc`, or approving with `lantern design approve`, moves the work's documents up to that stage. They never move back
- **The kanban and timeline refresh right away** — creating a work or a document, approving a design, `task start|done|reopen` and `work stage|archive` rewrite `현황.md` at once. The docs-vs-code drift is not scanned again; the last count is kept. Skipped inside a parallel work's folder
- **`/l-build` review step** — when the review command cannot run (sandbox block, not installed, not signed in), the AI does not review on its own but hands the command to the person

### Fixed
- **Claude Code sub-agent review verdicts were not recorded** — newer Claude Code sub-agents hand their answer back through `SubagentHandback`, so the hook got an empty answer. The answer is now read from the sub-agent's transcript

## [0.5.0] - 2026-11-25

**How to move:** `lantern mcp` and `lantern install --mcp` are gone. Take `--mcp` out of your scripts and reach the knowledge base with `lantern knowledge …`. `lantern upgrade` takes the registered `lantern-knowledge` out of the AI tools' settings; an entry you edited stays and is named, so take it out by hand. If a script of yours calls `lantern debt new` · `ask`, add `--by "<person>"`.

Upgrade: `uv tool upgrade lanternspec` → `lantern upgrade` in each project (refreshes the skills, templates, agent hooks and Obsidian plugins, and adds the missing lists to `enums.yaml`)

### Added
- **Connecting Notion — `lantern knowledge setup notion`** — run in your own terminal, it guides you through making the integration, its permissions, the token and the place for notes, checks each step and saves them in `lantern.yaml`. On macOS the Keychain asks for the token itself. `/l-init` offers Notion as a knowledge base too
- **Notes as rows of a Notion database** — when `knowledge.path` is a database, a note becomes a new row. `lantern knowledge properties` lists what can be filled and `propose --property "name=value"` passes the values. A property or choice that isn't there is refused
- **Component cards — `lantern scaffold component "<name>" --kind mcp|plugin|skill|hook`** — why it was added, what to expect and what to measure. When a new MCP server or plugin shows up in Claude Code, the AI asks once whether to leave a card
- **MCP calls in `lantern eval`** — for Claude Code, the sessions, calls and failures of each MCP server and plugin, and what was added or dropped between sessions
- **Skill run times** — the run log keeps how long each skill ran, from its start to `lantern close`, and how long the AI worked
- **`lantern task start --by`** — who is on a task is kept from its start, and the kanban shows the AIs at work now
- **How to open a feature (CLI · REST API · MCP) in the tech selection criteria** — how to choose a way to open a feature to people, other programs and AI tools
- **`lantern retro note` — what the AI got stuck on goes to the AI retro** — one line for what the AI got stuck on while building, even with the automatic loop off (`lantern retro note W-005-T02 --stuck "…" --solved "…"`). The weakness, remedy and hypothesis can come along, and a person confirms with `lantern retro review`. `/l-build` writes it whenever it gets stuck
- **`asked_by` on a debt card** — who asked is kept

### Changed
- **`lantern mcp` and `install --mcp` are gone** — the knowledge base is reached only with `lantern knowledge …`
- **Searching Notion** — property values are searched as well as titles, and the result says which property matched and gives the page's address. The list of pages is reused for 10 minutes
- **Writing notes to Notion** — callouts, bold, code languages, tables, checkboxes, formulas and more become Notion's own blocks. A title already there is refused
- **The Notion token is looked for in the Keychain first** — then in the environment variable
- **The timeline draws a bar for each stage** — a work's row shows when planning, design, splitting into tasks and the build happened
- **Colors of the kanban and the timeline** — easier to tell apart; the timeline says who did a task on hover instead of by color
- **Task times to the second** — under a minute is said as "under 1 min", and quick tasks count when sizes are measured
- **`lantern check` looks at times** — it reports a finish before its start and a time more than a day in the future
- **`lantern eval` prints aligned tables on a terminal** — a file or a pipe still gets Markdown
- **The table of what kind of project it is, in the project definition** — `lantern scaffold init` and `upgrade` rewrite it from `lantern.yaml`
- **Debt is only what a person asked or chose to keep** — `lantern debt new` · `ask` take who asked with `--by`; the name of an AI (a model's, or a tool's such as `claude` · `Codex` · `AI`; each name of a comma list) is refused, with a pointer to `lantern retro note`. A person running it at a terminal needs no `--by`. If a script of yours calls it, add `--by "<person>"`

### Fixed
- **A task that ended in the minute it began is no longer drawn as 30 minutes long**
- **A model name written with spaces is no longer counted as a person** — such as `Gemini 4 Neon`; a tool's name alone, such as `claude`, is an AI too
- **Notion pages are read all the way in** — text under toggles, lists and headings, links, tables and a row's properties; a rate limit is waited out and tried again
- **A Notion title that ends in a space is found as an exact match**
- **The lists an older project's `enums.yaml` lacks are added** — in a project made with 0.3.3 or earlier, the automatic loop's retro judgment was refused

## [0.4.0] - 2026-11-18

Upgrade: `uv tool upgrade lanternspec` → `lantern upgrade` in each project (installs the new `/l-migrate` skill). If a script of yours calls `lantern legacy adopt`, add `--apply`

### Added
- **The `lantern migrate openspec` command and the `/l-migrate` skill** — bring OpenSpec changes over as LanternSpec works and ideas. An archived change becomes a finished work in `2. Work/Archive/`, an open change a work in `2. Work/` (archived when all its tasks are done), and one that is only a note an idea in `1. Ideas/`. The sections of `proposal.md` · `design.md` · `tasks.md` go into the matching sections of `Plan` · `Design` · `Tasks`, scenarios become acceptance criteria, and content with no matching section is gathered under "Not moved". The capabilities under `specs/` each add a row to the `Feature List`, and the originals are kept in `5. Legacy Docs/openspec/`. It previews by default and `--apply` leaves one commit. `--archive` · `--work` · `--idea` change where an open change goes
- **The design system document (`3. Current State/Rules/Design System.md`)** — holds the colors · type · spacing · corners · shared parts every screen follows. Projects with screens get it, and `/l-design` reads it before making screen mockups. Its sections come in the order of the standard `DESIGN.md`, and when the repository already has a `DESIGN.md`, that file is the reference. Add it to a project you already have with `lantern scaffold init`
- **The AI Context Files section of `Repository File Rules`** — lists the files an AI tool reads by itself (`AGENTS.md` · `CLAUDE.md` · `SKILL.md` · `DESIGN.md` …) in a table of file · who defined it · what goes in it. The standard and the LanternSpec way come filled in; an existing project (brownfield) also gets before · after tables, which `/l-init` fills in by reading the files that were already there. It shows what would change and gets approval before changing a file. For a document you already have: `lantern template migrate "Repository File Rules"`
- **`docs.keep` in `lantern.yaml`** — lists files · folders `lantern legacy adopt` leaves where they are (e.g. `[updates/]`)

### Changed
- **Obsidian's mode button shows the mode the note is in** — a book while reading, a pen in the accent color on a pale background while editing. Obsidian's default shows the mode a click switches to, so a pencil appeared while reading. `lantern upgrade` rewrites the CSS snippet with it
- **A finished work is not asked for task sizes or criterion links** — `lantern check` no longer reports "has no size" · "No task is linked" · "consider splitting the work" for a `Tasks.md` in the done stage or for tasks already finished
- **`lantern legacy adopt` shows a preview by default** — it only shows move · keep and the reason for each item, and moves with `--apply`. The move needs the documents to have no uncommitted changes, uses `git mv` and leaves one commit (one `git revert` undoes it)
- **It finds what must stay** — items whose path a script · setting · code file outside the documents folder uses (e.g. `docs/updates/` read by a release script) and GitHub Pages files (`index.html` · `CNAME` · `_config.yml`) are not moved. When prose outside the documents (the README …) points at a path that moves, the places are listed
- **The brownfield step of `/l-init`** — shows the preview and moves only after the person confirms

### Fixed
- **A folder or MOC that only shares the name no longer stays** — a `0. Templates/` folder or `Docs MOC.md` that was there before LanternSpec is moved to the legacy documents even though the name matches. Whether LanternSpec made it is told by `_meta/enums.yaml` and the MOC's frontmatter

## [0.3.3] - 2026-11-14

Upgrade: `uv tool upgrade lanternspec` → `lantern upgrade` in each project (refreshes skills, templates and Obsidian settings). The new idea templates work without being copied; to edit them, `lantern scaffold init` puts them in `0. Templates/`

### Added
- **An idea template per kind** — feature, improvement, bug, experiment and tech review each have their own. `lantern scaffold idea --kind <kind>` makes the card from that kind's template (`Idea - <kind>`), and from the plain `Idea` template when the kind has none
- **A table filled in when recording** — what to ask is fixed per kind. A bug gets what was seen and steps to reproduce, an experiment its expectation and success bar, a tech review a table with the current way and the candidates side by side. Cells with a fixed choice (how often · how bad · verdict …) list their options
- **A table filled in afterwards** — Feature `Result` · Improvement `Improvement result` · Bug `Cause and fix` · Experiment `Result` · Tech Review `Conclusion`. `/l-build` fills it on the idea card the work came from when it applies the work to the current state, so cards read together show what was added and what was tried and didn't work
- **Closed folders of the knowledge store** — lantern neither searches, reads nor writes the folders listed under `knowledge.deny` in `lantern.yaml`. List folders under `knowledge.allow` instead and only those are open. Once any folder is closed, hidden folders such as `.git` are closed with it (Obsidian · folder stores)
- **`lantern guard -- <tool>` (macOS · Linux)** — starts the AI tool inside the operating system's sandbox, so the tool can't open the closed folders directly with its file tools, commands or scripts either. Works with Claude Code, Codex and Antigravity. In a session started this way `lantern.yaml` can't be changed. Linux needs bubblewrap, and on macOS the tool's own sandbox has to be off (lantern turns Codex's off itself)
- **`/l-init` asks which folders to close** — when you connect a knowledge store it asks whether there are folders the AI must not open and, on macOS, whether to also stop the AI from opening the files itself

### Changed
- **`/l-idea` notices more** — beyond wishes, it offers to keep annoyances, odd behavior, a technology to look into and experiments to try, even when they don't fit a kind exactly
- **Writing notes are folded** — the `> [!guide]` notes in every template come folded, with a heading that says how the section is filled (`✍️ How to write` · `⚙️ Generated section` · `🔁 Updated section`). In Obsidian they are small and faint, so the document's own content stands out

### Fixed
- **`❓ Needs answer` inside a note isn't counted** — a marker written as an example in a writing note, even one spanning several lines, no longer shows up in `lantern check` or the "open questions" count

## [0.3.2] - 2026-11-11

Upgrade: `uv tool upgrade lanternspec` → `lantern upgrade` in each project (refreshes skills, templates, Obsidian settings and the bundled plugins). `lantern upgrade --apply` renames 0.3.1's sizes (`half` · `1d`) to `4h` · `8h`

### Added
- **Lantern Kanban (Obsidian)** — works as cards in stage columns (plan · design · tasks · build · done); clicking a card opens that work's tasks in a window. It shows works waiting for a person, blocked tasks, and what finished in the last 2 weeks with the time worked. Read only
- **Timeline: a "no date yet" column** — a task with neither actual times nor planned dates waits, with its size, in a column on the right instead of on the time axis; drag it onto a day to plan it. Drag a planned bar back to that column to take its dates off
- **Planned times** — write `[planned:: 2026-11-12 14:00]` with a time and it is drawn at that time. On a 10-minute or hour chart a dropped chip starts at the column it lands on and lasts as long as its size, and moves by columns
- **Who did it `[by:: …]`** — the people and the exact AI model names (`claude-opus-5-5` …) that actually did a task. `lantern task done --by` writes it and `/l-build` leaves its own model name. The timeline and kanban color tasks by people · people with AI · AI

### Changed
- **Task size names** — `15m · 1h · half · 1d` → `15m · 1h · 4h · 8h`. The name is the time: the hours a person would put into the task, added up. Split anything bigger than `8h`
- **Only real times on the timeline** — it draws when work was actually done and dates a person planned. Undated tasks are no longer drawn with a length guessed from their size, so they no longer switch the chart to whole days
- **Note width** — with readable line length on, notes widen to 960px (Obsidian's default is 700px)
- **Plugins turned off stay off** — a bundled plugin is turned on only when it first arrives, and `lantern upgrade` no longer turns one back on. When it is off, reports draw without it
- **The report follows every skill** — `lantern close` remakes the status report, so the kanban and timeline keep up with each skill. Only `/l-report` writes new summary lines
- **Timeline bars and text** — bars are a tint with a solid left edge, and the text always starts where the bar does. A planned bar says how long it is planned for, and changes as it is dragged
- **Order lines** — the arrow is named "Order (before → after)" and its warning "Out of order". Plans by date are compared by date, so the same day is in order
- **Following edits** — change or delete planned dates in `Tasks.md` and the timeline follows without a new report

## [0.3.1] - 2026-11-11

Upgrade: `uv tool upgrade lanternspec` → `lantern upgrade` in each project (refreshes skills, the tasks template and Obsidian settings). `lantern scaffold init` makes the new rules document, and `lantern upgrade --apply` writes older sizes (S · M · L) with the new names

### Added
- **Task Breakdown Rules document** — `Rules/` gets the size table with "split anything bigger than 1d", where an unknown goes (idea · design decision · spike task · needs answer) and how spike tasks work. `/l-task` · `/l-build` read and follow it
- **Spike tasks** — `lantern task add --spike` puts `[spike]` before the title. Its size is a time limit, and its conclusion goes in an ADR or the log
- **The task list as a table (Obsidian)** — task names on the left, size · after · criteria in columns on the right. The file keeps one line per task
- **Timeline: idle time folded** — stretches with no task for an hour or more fold into `⋯ 5 h ⋯`. Column size (5 minutes to an hour) fits the note's width, and a date list moves between days
- **Timeline: time taken** — `T01 · 7 min` beside a finished task, and the total time worked beside a finished work

### Changed
- **Task size names** — `S · M · L` → `15m · 1h · half · 1d` (`반나절` in Korean). The time a person would take with focus; older names are still read
- **Timeline lines** — only "must finish first" is drawn, and in a finished work it appears when a task is pointed at. A bar's tooltip lists what must finish first
- **Timeline legend and marks** — the legend shows only what the chart has, after "one column = 10 min"; the hour row has units; a work's span is a bracket (├──┤); short task names sit beside their bars
- **Empty report views** — a kanban, debt status or timeline with nothing to show is left out, heading and all, and the "views:" line lists only what is shown
- **`lantern enums rename`** — renaming a size renames it on task lines too

### Fixed
- **Tasks piling up on the timeline** — tasks an AI finished in minutes piled into one column with tangled lines
- **Document links in kanban cards** — a task's card carried links like `— [[Design#…]]`

## [0.3.0] - 2026-11-10

**How to move:** `lantern harness suggest` is now `lantern build-mode suggest` (the old name still works for now, with a notice). Where you called `lantern work start` directly while another work was running, go through `/l-parallel` or add `--skip-check`. Codex reads the new permission profile only after the project is trusted, and a `sandbox_mode` in your own settings wins over it (`lantern doctor` points this out).

Upgrade: `uv tool upgrade lanternspec` → `lantern upgrade` in each project (installs `/l-parallel` · `/l-finish` and adds two rules documents, the skills, the project rules and the Codex permission profile)

### Added
- **`/l-parallel` — check before parallel works** — finds what the works must decide together (shared tables · sessions · tokens · permissions · caches) and their order, has a person decide, records it as ADRs, then starts the works. When only one work can start now, it goes in order without a worktree
- **`/l-finish` — wrap up parallel works** — in the base folder, gathers person checks, looks for the same job built two ways, then merges the works one at a time. The current-state update, archive and report happen once, and merged branches are deleted
- **`lantern work overlap`** — shows the tables, files and decision records works share, code files they changed in common, and dependencies they added, without starting anything
- **Tech Selection Criteria document** — `Rules/` gets evaluation criteria, a decision tree and technology comparison tables. `/l-init` recommends a new service's or app's stack by the tree, and `/l-adr` notes the criteria, date and template version
- **Repository File Rules document** — comment structure for `.gitignore` · `docker-compose.yml`, README · CHANGELOG formats by project lifespan, a license chosen by questions, and folder structure. The project AGENTS.md follows it when these files are first created
- **New `/l-init` questions** — how long the project will run (`project.lifespan`), whether the repository is public (public ones get a LICENSE), and, when building a server, whether to set up the development environment with Docker
- **Screen check** — `/l-build` opens and captures each screen task with the AI tool's browser and checks its acceptance criteria. When it can't, it leaves a "waiting for a person" line and carries on, and these are gathered for a person before merging. Setting: `verify.browser`
- **Document auto-commit** — `/l-plan` · `/l-design` · `/l-task` · `/l-adr` commit only their work's documents when they finish (the work folder, the decision records the design follows, linked idea cards). Setting: `docs.commit: auto | manual`; command: `lantern close --commit`
- **Wireframes in `/l-design`** — draws wireframes on the Claude Design canvas and saves them in `Screens/`, keeping the screen before a change in `Screens/Current/`. With an existing UI, `/l-init` mentions `/design-sync` once
- **`lantern template show`** — reads a bundled template the project doesn't have yet
- **One work on another branch** — `lantern work branch · start --into <branch>` starts that work from another branch and merges it there; `--here` commits straight to the current branch with no work branch
- **Codex permission profile** — `lantern install` · `upgrade` add a `lantern` profile to `.codex/config.toml` so Codex can commit, keeping git hooks and config read-only. `lantern work start` shows the command to open the worktree in each tool

### Changed
- **`lantern harness` → `lantern build-mode`** — suggests loop scope, task delegation and parallel works separately. `--apply` changes only the loop scope
- **`/l-plan` lists the screens needed** — it no longer asks for mockups. The "matches the mockup" acceptance criterion is added at design time, and the missing-mockup warning comes only after the design is approved
- **`/l-design` follows earlier decisions** — reads related decision records instead of asking again, and lists the decisions it follows in the design's `adr`
- **Parallel works start after a check** — when two or more works would run at once, `lantern work start` won't start without `--skip-check`
- **`/l-build` in a worktree** — commits only its own tasks and log and stops; `/l-finish` in the base folder wraps up
- **Postponed archiving** — while a work running in another worktree links to it, `lantern work archive` only marks the work done and keeps its folder; `--now` archives it anyway
- **`lantern work list` marks** — shows works waiting for `/l-finish`, branches already merged (with the delete command), worktrees left after a work finished, and works waiting to be archived
- **`/l-init` question order** — asks what you're building before where it's used, in plain choices, and asks to choose only when there are two or more candidates

### Fixed
- **Records mixed between worktrees** — the record saved before a conversation is summarized goes only to that worktree's work, and each worktree keeps its own daily session document
- **The local-mode `docs` link showing as a new file** — it's added to the repository's exclude file so git ignores it
- **Merge conflicts in generated documents** — the base side is taken, and `/l-build` has an order for resolving document, data and code conflicts
- **Finishing a work** — merges in the folder where the base branch is open, leaves a worktree it can't delete whole, and says a failed merge is not a conflict when nothing conflicts

## [0.2.10] - 2026-11-04

Upgrade: `uv tool upgrade lanternspec` → `lantern upgrade` in each project (installs `/l-pr` and puts the new rules in the skills). To use `dev` or PRs, set it like `lantern profile set git.pr=deploy`, then run `lantern upgrade` once more

### Added
- **`/l-pr` — open a pull request** — finds the direction that fits the branch flow, writes the title and body from the commits and work documents, and pushes and opens the PR once confirmed. Only a person can call it, and it never merges
- **Branch flow question in `/l-init`** — choose how work gets merged, out of four: keep it simple · separate development from deployment · a PR for each work · keep what you use now. `lantern work flow` works out the recommendation from the branches and remote
- **Branch settings** — `lantern.yaml` now has `git.branch` (naming rule) · `git.pr` (PR flow) · `git.deploy` (deploy branch). The defaults behave as before
- **Branch naming rule** — set a rule like `feature/{id}-{slug}` and it is followed, and names that break it are refused. A name without the work ID is tied to its work by `branch` in the plan document. `lantern scaffold work --branch` · `lantern work branch --name`
- **Handling what comes up outside the plan** — `/l-build` sorts what isn't in the design: a big change goes to design, a small difference goes in the documents, something outside the purpose becomes an idea card instead of being fixed, and something that must come first stops the work and asks which branch to start from
- **Task order changed by a person** — `lantern task next` warns when the order differs from the last commit, and `/l-build` asks why and goes on once agreed
- **PR title and commit check** — `lantern check-pr` looks for work IDs in the PR title and code commits. It is part of the GitHub check from `lantern install --ci`, warns by default, and fails under `git.hooks: block`
- **PR and commit templates** — `lantern install --pr-template` · `--commit-template` write the template files, and leave existing ones alone

### Changed
- **Install and upgrade output** — the long single line of settings is now one line per file, and "Merged settings" says what actually happens
- **New work branches start from the base branch** — `lantern work branch` branches from `git.base` instead of the current position, so another work's unfinished code doesn't come along. It stops when on another branch; use `--from <branch>` to build on it
- **Finishing a work** — `lantern work finish` brings the base branch into the work branch first, tests that result, then merges. This may add a merge commit on the work branch. It warns when the remote base branch is ahead
- **No AI marks** — commit messages from `/l-build` · `/l-pr` and PRs carry no mark that AI did the work
- **Reading an idea card's source** — `/l-plan` reads only the items a card names from the source document it links

### Fixed
- **A task of another work as a prerequisite** — `lantern task add --after` cut off the work number and pointed at this work's task; it now refuses with an error

## [0.2.9] - 2026-11-03

Upgrade: `uv tool upgrade lanternspec` → `lantern upgrade` in each project (adds the Lantern Timeline plugin to vaults that use Obsidian plugins and turns off a Metadata Menu notice; close Obsidian first, and both apply when it reopens) → `lantern report` to make the report again

### Added
- **A readable timeline plugin** — in projects that use Obsidian plugins, the report's timeline is drawn by the Lantern Timeline plugin: works and tasks on the left, bars by day on the right. Works fold, and clicking a task's name opens its `Tasks.md`. Color and dashes show each state, today and weekends are marked, and a legend explains the marks. Projects without the plugin keep the Mermaid chart
- **Plan by dragging on the timeline** — drag a task that has not started to move it, or drag its ends to change its length. The dates are saved in its planned and due attributes on the task line; its actual start and finish times never change
- **What-comes-after arrows on the timeline** — after relations are drawn as arrows, and turn red when a task that has not started begins before the task it waits on
- **The timeline follows the tasks file** — changes to a checkbox, the start time or planned dates in `Tasks.md` show without `lantern report`. Actual dates, titles and added or removed tasks show when `lantern report` runs again

### Changed
- **Timeline title** — the report's `📅 Timeline (WBS)` is now `📅 Timeline`

### Fixed
- **Document links in the timeline** — `[[…]]` links on a task line are left out of its name, and works are in number order
- **Metadata Menu's notice** — the notice asking for DataviewJS, which LanternSpec doesn't need, no longer appears every time Obsidian opens. DataviewJS stays off

## [0.2.8] - 2026-11-03

Upgrade: `uv tool upgrade lanternspec` → `lantern upgrade` in each project (refreshes the `/l-ref`, `/l-domain`, `/l-idea` and `/l-plan` skills and the Idea and Competency Card templates, adds the "Blocked" idea status to `enums.yaml`, and regenerates the CI workflow in projects that use it)

### Added
- **Converting originals with `lantern ref convert`** — PDF · DOCX · PPTX · HWP · HWPX files in the domain-knowledge folder get a Markdown copy cut into sections, and XLSX · CSV files get a card with sheets, columns, row counts and first rows, next to the original. By default it only lists them; `--apply` writes. It marks the quality (good · check it · no text), converts identical files once, converts again when an original changes but never overwrites a copy edited by hand, and carries on when one file fails. PDF needs `pdftotext` (poppler)
- **Section preview with `lantern ref preview`** — shows a document as each section's address, line count and first lines. `/l-ref domain` proposes descriptions from it instead of the whole text, which saves tokens
- **Blocked ideas** — what is wanted but not possible now, because of a technical limit, skill or experience, stays as the idea status 🚧 Blocked. `lantern idea status IDEA-014 Blocked --reason "…" --revisit "…"` records why and what would reopen it, and the Docs MOC gathers blocked ideas in their own list. When skill is what blocks it, `lantern debt promote IDEA-014` makes a competency card, linked both ways
- **Lint errors in CI with `build.ci_lint`** — `warn` shows the errors and lets CI pass; `block` fails it. When unset, existing projects are `warn` and new ones `block`. Failing tests fail CI either way. Existing projects whose CI used to fail on lint errors now pass, so set `build.ci_lint: block` to keep failing

### Changed
- **Colored status marks** — on a terminal, ✔ in `lantern doctor`, `lantern check` and other commands is green and ℹ cyan, while ⚠ warnings and ✖ problems color the whole line yellow and red. Output sent to a file or pipe, or with `NO_COLOR` set, stays plain as before. The summary at the bottom of `lantern doctor` is in words too, such as "0 problems · 3 warnings"
- **Checks per part** — `lantern lint` and `lantern scan --tests` run each part's (`code.parts`) commands in its folder. A part's command takes over from `build.*`, so everyday `lantern lint` checks every part too. Leave a heavy part out of CI with `ci: false` on that part

### Fixed
- **CI failing in monorepos** — when the package file lives in a subfolder such as `backend/pyproject.toml`, CI ran `uv sync` at the root and failed. Each part (`code.parts`) now prepares its tools in its own folder, with the runner found from that folder's lock file, and the setup command is skipped while the package file is missing
- **"No frontmatter" warning on domain knowledge** — `lantern check` no longer treats domain-knowledge documents, which have no template, as templated documents
- **Unconverted originals went unnoticed** — `lantern doctor` and `lantern ref domain` now say how many originals wait to be converted

## [0.2.7] - 2026-11-02

Upgrade: `uv tool upgrade lanternspec` → `lantern upgrade` in each project (refreshes the default templates, the `/l-template` skill and the Obsidian CSS snippet)

### Changed
- **Clearer template version notice** — `lantern check`'s "template changed" notice now says it is the template's own version, not LanternSpec's ("changed since this document was made … template version 1.0.0 → 1.1.0, not the LanternSpec version"), and shows the command that brings the document along (`lantern template migrate`)
- **Easier-to-read template guides** — the guide boxes of all 22 default templates were reworded. Long guides keep the key sentence on the first line and list the rest; symbols such as ✕ ○ ✚ and setting keys or internal names are said in words; the unexplained "🟦 Source section" mark is gone (only ⚙️ for sections lantern fills and 🔗 for link-only sections remain). The "At a glance" blanks of Plan · Design · Tasks · Log now say what to write. Templates whose wording alone changed get a patch bump, so `lantern check` doesn't flag existing documents
- **Collaboration Rules' "Work units" section is now "Work division"** — matching the `Work Division Rules` document (template 1.1.0)
- **Multi-line guides in sections lantern reads** — in sections lantern reads and writes, such as "Now" and "Domain Knowledge Used", the `>` lines continuing a `> [!guide]` are treated as the guide, not as content

### Fixed
- **The domain-knowledge folder gets a color too** — in Obsidian's file list, `📚 Domain Knowledge` was the only folder without a colored box. With eight folders the colors shift by one in list order: red · orange · yellow · green · teal · blue · violet · pink (`📒 Debt` stays red, `5. Legacy Docs` becomes pink)

## [0.2.6] - 2026-11-01

Upgrade: `uv tool upgrade lanternspec` → `lantern upgrade` in each project (installs the new `/l-ref` and `/l-domain` skills, plan template 1.1.0, and refreshes AGENTS.md rules) → `lantern scaffold init` if you want the glossary and the domain-knowledge folder

### Added
- **Bringing in references (`/l-ref` · `lantern ref`)** — company rules, glossaries and domain knowledge stay where they are, inside the project (relative path) or outside it (`~/…` or an absolute path), and are indexed section by section. `lantern ref index <rules|terms|domain> <path>` shows the new, changed and removed sections, and `lantern ref read "<document>#<section>"` reads just that section (a long one lists the parts to read instead). `lantern ref check` points out structure that is hard to read in parts, such as no headings or skipped heading levels. For outside material, paths, titles and the index all stay in `.lantern/` and never reach git
- **Company rules into AGENTS.md (`lantern ref tag` · `rules` · `exclude`)** — once each section's scope (all · a part folder · a language) and strength (must · should) are approved, inside rules go word for word into the matching root or part `AGENTS.md` (over the length budget, "should" rules keep only their title and the command that reads them). Outside rules leave one content-free line in `AGENTS.md` and are shown by `lantern ref rules <part>`, and the hooks hand the "must" rules over again at the start of a conversation and right after compaction. Sections that don't fit this project are left out with `lantern ref exclude`
- **Glossary and words to avoid (`lantern ref terms` · `glossary` · `term`)** — the project glossary (`3. Current State/Glossary.md`) and the approved company terms show as one table; when a term is in both, the company's wins. Give a term "words to avoid" and `lantern check` finds them in the documents, e.g. "'posting' — write 'job listing'". When a conversation asks what a term means, the hook hands over the glossary's meaning
- **Collecting term candidates (`references.terms_detect`)** — questions about what a word used in the documents means are collected as candidates, and the skill wrap-up (`lantern close`) and `lantern ref terms` ask whether to add them to the glossary (`lantern ref candidate` adds one, `--drop` removes it). The default is `auto`; `ask` and `manual` are also available
- **Domain knowledge (`📚 Domain Knowledge/` · `lantern ref domain` · `describe`)** — laws, policies and business-rule documents put in this folder are indexed without registering them. Note for each section what it covers, when to read it, its key terms and whether its exact words must be followed, and `lantern ref domain` shows the index the AI picks from while `Domain Knowledge MOC.md` shows the same index in Obsidian. Verbatim sections are marked 📌 when read, and right after compaction the hook lists the domain knowledge read today
- **Connecting domain knowledge to a work (`lantern ref attach`)** — `/l-plan` picks the sections a work needs and links them in the plan's new "Domain Knowledge Used" section, `/l-task` assigns each section to the tasks that use it, and `/l-design` reads only the attached sections and asks once whether anything is missing. `/l-build` reads only the sections attached to a task when it starts that task (`lantern ref domain --work W-012 --task T03`). Outside material is never written into the plan, only into `.lantern/`
- **`/l-domain` skill** — when a question or design choice outside the work track depends on domain rules, the AI finds the matching section in the index on its own and reads just that section word for word

### Changed
- **Plan template 1.1.0** — adds the "Domain Knowledge Used" section. Plans made from an older template are not asked about it by `lantern check`, and get the section at the end on their first attach
- **A CLAUDE.md that only imports AGENTS.md is deleted** — `lantern install` and `lantern upgrade` delete a `CLAUDE.md` or `.claude/CLAUDE.md` holding nothing but `@AGENTS.md`, since while one exists Claude Code doesn't read the part `AGENTS.md` files. One with your own text, or any when a `CLAUDE.local.md` exists, is kept

## [0.2.5] - 2026-10-31

### Fixed
- **Folders inside a part are no longer asked about** — when a folder that groups several apps (e.g. `frontend` with `pnpm-workspace.yaml`) is made a part, the app inside it (`frontend/apps/web`) is no longer asked about as an undecided candidate; `lantern parts` shows it as "inside part frontend", and the part's evidence is its own `package.json` instead of "no package file found any more"
- **Deleted folder `AGENTS.md` files are no longer warned about** — a folder `AGENTS.md` deleted but not yet committed kept showing in `lantern doctor` and `lantern upgrade`, both in the "not handed to" warning and in the length budget check

## [0.2.4] - 2026-10-30

Upgrade: `uv tool upgrade lanternspec` → `lantern upgrade` in each project (refreshes the wording of the `/l-init` skill)

### Changed
- **`lantern parts` explained in plain words** — a part is now described as "a sub-project inside the repository (a folder with its own language and check commands)", and running the command first says what a part is and what deciding one does. "Own toolchain" and "manifest" become "package file (pyproject.toml · package.json …)", and with no candidates it says there is no need to split — the root AGENTS.md covers the whole project (`--help`, `lantern doctor`, the `lantern.yaml` comment and `/l-init` use the same words)

## [0.2.3] - 2026-10-30

Upgrade: `uv tool upgrade lanternspec`, then `lantern upgrade` in each project (refreshes skills, agent hooks and AGENTS.md rules)

### Added
- **Rules per folder (`lantern parts`)** — finds folders below the root that have their own manifest (such as `backend` or `frontend/apps/web`) as candidates, and lets you decide with `lantern parts add <folder>` and `lantern parts ignore <folder>` (`/l-init` asks when there are two or more candidates, and `lantern doctor` reminds about undecided ones). With two or more parts, each folder gets an `AGENTS.md` block with its language conventions and check commands, and the root `AGENTS.md` keeps a map of the parts instead of the conventions (with one or none, nothing changes)
- **Handing part rules to tools that don't read folder `AGENTS.md` files** — Claude Code reads folder `AGENTS.md` files itself; for Codex (a `PreToolUse` hook right before the first edit in that part) and Antigravity (the next call after the first edit, plus a short where-we-are reminder on every call since it has no compaction hook), the hooks hand over that part's `AGENTS.md` once per conversation. When there are other folder `AGENTS.md` files not right in a part's folder, `lantern doctor` and `lantern upgrade` name the tools that won't receive them
- **`AGENTS.md` length budget check** — compares the root and every folder's `AGENTS.md` against a budget with margin under what the installed AI tools read in full (Claude Code's 200-line guideline · Codex's 32 KiB · Antigravity's 24,000 bytes per file, and raises the context a Codex hook may add to 8,000 tokens); `lantern doctor` shows each file against the budget and, when over, how much is LanternSpec's block and how much is your own text (`lantern upgrade` warns the same way without stopping)

## [0.2.2] - 2026-10-30

Upgrade: `uv tool upgrade lanternspec`, then `lantern upgrade` in each project (installs the new `/l-resume` skill and adds the conversation records folder to `.lantern/.gitignore`)

### Added
- **Carry on an earlier conversation (`/l-resume` · `lantern resume`)** — whichever tool it was in (Claude Code · Codex · Antigravity), whether it was cut off or finished, shows where it stopped (the last requests · the AI's last words or what it was doing · changed files · uncommitted changes · work in progress) and continues from there. The hooks note each conversation's transcript, so nobody has to find it. Cut-off conversations are marked "⚠ cut off"; only the tail is shown by default, and `--more` reads further back. Conversations are recorded from the moment you upgrade to this version

### Fixed
- `.lantern/.gitignore` was written only when first created, so a personal records folder added by a newer version could show up in git — missing entries are now added

## [0.2.1] - 2026-10-30

### Changed
- **After documents move** — when the rest of the upgrade refreshes documents (templates · MOC · settings) after `lantern upgrade --apply` commits the move, it says how many and asks to review and commit them
- **Small template changes** — `lantern check` and `lantern template outdated` no longer claim new sections; they point to the template's "Changelog" section for what changed
- **Antigravity 1.4.10** — its hook format is unchanged, so `lantern doctor` treats 1.4.10 as a checked version

## [0.2.0] - 2026-10-30

**How to move:** the current-state folders changed (`Rules and Decisions/` → `Rules/` · `Decisions/`, `Deployment` · `Server Operations` → `Deployment and Operations/`, `Work Unit Log` → `Work Division Rules`). After `uv tool upgrade lanternspec`, run `lantern upgrade` in each project to see what would move, then `lantern upgrade --apply`. Commit any uncommitted changes in the documents first (in local mode, if the documents were never committed, commit inside `docs/` first).

Upgrade: `uv tool upgrade lanternspec`, then `lantern upgrade` in each project (refreshes skills, rules, templates and the Obsidian snippet)

### Added
- **Moving documents to the current layout** — `lantern upgrade` finds documents by their frontmatter id and, when some are not where the current layout puts them, lists the moves and stops. `lantern upgrade --apply` moves them with git (history continues), fixes links that would break and old template names, and makes one commit. It works from any older layout
- **AI tool check** — `lantern doctor` shows, for each installed AI tool, its version (below or above the checked versions), whether its hooks actually run, and hook calls that came without expected fields
- **Obsidian folder and file icons** — with the CSS snippet alone (no plugin), sub-folders and files get icons, and each stage box wraps the whole folder

### Changed
- **Current state folders** — split into `Rules/` (collaboration rules · development principles · work division rules), `Decisions/` (ADRs) and `Deployment and Operations/` (deployment · server operations)
- **Work Unit Log → Work Division Rules** — renamed and moved to `Rules/`
- **Work unit choices** — `/l-plan` recommends new work, add to an existing work, or divide and place, judged by one rule: one work = one purpose. Divide and place shows where each piece goes and why. The 10-task limit is gone, from `/l-task` and the Tasks template too
- **No CLAUDE.md is created** — Claude Code 2.1.277+ reads AGENTS.md itself. An existing CLAUDE.md is kept and only gets `@AGENTS.md` (`@../AGENTS.md` inside `.claude/CLAUDE.md`). `lantern doctor` tells when a CLAUDE.md hides nested AGENTS.md files or a `CLAUDE.local.md` exists
- **Report summary heading** — "3-line summary for the lead" → "3-line summary"

### Fixed
- Documents moved with `lantern legacy adopt` in local mode lost their git history

## [0.1.2] - 2026-10-29

Upgrade: `uv tool upgrade lanternspec`, then `lantern upgrade` in each project (refreshes skills, rules and the AGENTS.md block)

### Added
- **English support** — with `lantern install --language en`, skills, templates, rules, choice names, folder names, command output and generated documents (MOC, reports, debt status, principles …) are all in English. The language is chosen at the first install and stays fixed once it is in `lantern.yaml`
- **Code comment language** — `project.comment_language` (ko | en) in `lantern.yaml` sets the language of code comments apart from the documents; empty follows the document language. `/l-init` asks for it, and the AGENTS.md principles and the principles document follow it
- **Protected sections** — renaming or deleting a section lantern reads or writes (such as "Now" in a log) no longer makes lantern put it back. The feature is skipped and `lantern check` asks whether it was on purpose. Record the answer with the new `lantern sections list|rename|off|on`; the list is in `0. Templates/_meta/Protected Sections.md`

### Changed
- **Install hint** — when the lantern command is missing, `/l-init` and `lantern doctor` suggest `uv tool install lanternspec`, as in the README
- **Keeping documents off the remote** — before running `lantern docs-mode local`, `/l-init` first says in one line that it will commit three settings files to main
- **Output wording** — planning-document IDs left in command output, skills and rules are gone; each place says what it does
- **Noticing questions and ideas** — tech questions and ideas in conversation are also recognized in English ("what is X", "how does X work", "I'd like to" …)

### Fixed
- The Rust and Swift package notes were cut at a comma

## [0.1.1] - 2026-10-28

Upgrade: `uv tool upgrade lanternspec`, then `lantern upgrade` in each project (refreshes skills, AGENTS.md rules and Obsidian settings)

### Added
- **Obsidian vault settings** — opening `docs/` in Obsidian gives a menu that offers only each document type's status, kind and topic choices (Metadata Menu, generated from `enums.yaml`), folder colors per document stage, and callout and quote styles. Existing `.obsidian` settings are kept
- **`lantern obsidian plugins`** — downloads the latest official releases of the recommended plugins (Dataview · Metadata Menu). `/l-init` asks whether to run it. Plugin code and the window layout stay out of git
- **Next steps after install** — `lantern install` tells you the command that opens each AI tool and how to call `/l-init`, and suggests `--tools` when other supported AI tools are on this computer but not set up

### Changed
- **`/l-init` questions** — one decision per question. The knowledge-base question asks only the kind first; path, write mode and topic folder follow separately. Paths and names are offered as found candidates
- **Backend question** — asks "do you write your own server code" instead of "do you need a server" (AWS, GCP or Vercel still count as your own; Supabase or Firebase count as an external service)
- **Project-definition interview** — users and goals are picked from AI-drafted candidates; goals can be left for later (kept as an open question)
- **How the AI talks** — two rules added to the AGENTS.md block: talk to the user in `project.language` (Korean), and never offer an empty "type your own" choice
- **Debt-card "영역" → "주제" (topic)** — only the displayed name changes; the stored key (`area`) and `--area` option stay
- **Names instead of spec IDs** — install output, git hook warnings, agent hook messages, `lantern.yaml` comments and skills no longer show internal IDs such as `H-4~H-10`; they name what is checked instead

### Fixed
- The `/l-init` wrap-up report could come out in English
- The existing-project icon (🏚) overlapped the following text in terminals — replaced with 🏠

## [0.1.0] - 2026-10-27

First release.

### Added
- **`lantern` CLI** — scripts own the format: creating documents (`scaffold`) · issuing IDs · frontmatter · format checks (`check`) · the MOC map (`map`) · reports (`report` · `status`) · checking that docs and code match (`scan` · `sync`) · install checks (`doctor`)
- **13 skills** — `/l-init` · `/l-idea` · `/l-plan` · `/l-design` · `/l-task` · `/l-build` · `/l-learn` · `/l-report` · `/l-template` · `/l-check` · `/l-sync` · `/l-map` · `/l-adr`. One set of skill sources is filled with `lantern.yaml` values and installed for each tool
- **3 AI tools** — installs skills, `AGENTS.md` rules, agent hooks and an MCP server for Claude Code · Codex · Antigravity CLI (`lantern install` · `lantern upgrade`; files you edited are never overwritten)
- **24 document templates** — which documents you get depends on the project (new or existing · team size · screens · server · knowledge base). Template versioning, refining and migration (`template`); status and kind names live in one place, `enums.yaml` (`enums rename`)
- **Work flow** — idea → plan → design (approval gate · DBML · screen mockups) → tasks (dependencies · parallel `[P]`) → build (work branches · worktrees · evidence log · merge into the current state)
- **Managing unfamiliar tech** — knowledge-base connectors (Obsidian · any Markdown folder), a debt ledger (understanding · competency · technical) and an MCP server (`lantern mcp`)
- **Keeping docs and code in line** — git hooks (task IDs · schema-change records · format · document storage mode), agent hooks (session-start summary · format check as soon as a document is written · run log · sync nudge · save progress before compaction · tech-question and idea detection) and GitHub Actions CI (`install --ci`, including per-language tool setup)
- **Document storage modes** — push documents with the code (`shared`) or keep them off the remote (`local`, `docs-mode`)
- **Design principles and code conventions** — design principles chosen from a table by project kind · external integrations · size, and code conventions by language (Python · TypeScript · Swift · Rust · Go) and size, written into `AGENTS.md` and `개발 원칙.md` (`principles`, `lint`)
- **Ways of working and evaluation** — harness · loop · graph recommendation (`harness suggest`); comparing skills · models · settings from the run log (`eval`)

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
