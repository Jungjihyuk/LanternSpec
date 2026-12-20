---
name: l-build
description: Build the tasks and report with evidence — build a work's tasks (all of W-NNN or one W-NNN-T03) in order — build → test → commit per task ([W-NNN-T03]) → check off, leaving evidence in <<file.record>> (files changed · test results · acceptance criteria · captures · schema changes); when done, show a summary of what goes into the current state and merge it after approval. Use to implement a planned work.
invocation: model
argument-hint: "W-NNN | W-NNN-T03 [--report-cycle work|criterion|task]"
---

# /l-build — build it and report with evidence

**Purpose:** build the tasks and report **with evidence, not "it's done"**.

Input: `$ARGUMENTS` — `W-012` (all) or `W-012-T03` (one). The report cycle can be changed for this work only, like `--report-cycle task`.
Current settings: report cycle `<<build.report_cycle>>` · applying to the current state `<<build.merge_approval>>`<!-- lantern:if build.test --> · tests `<<build.test>>`<!-- lantern:endif -->

## 0. Prepare
1. If `<<file.tasks>>` doesn't exist, stop and suggest running `/l-task` first. If the design approval (`approved` in `<<file.design>>`) is empty<!-- lantern:if design.approval=off -->, the gate is off, so go ahead.<!-- lantern:endif --><!-- lantern:if !design.approval=off -->, stop and go through the `/l-design` gate first.<!-- lantern:endif -->
2. One work = one branch: `lantern work branch W-012` (inside a worktree for parallel work you are already on that branch — skip it). A new branch starts from the base branch `<<git.base>>`. If it stops because you are on another branch, ask the person: move to the base branch, or build on that branch (`--from <branch>` — that branch's code gets merged along with this work). If it stops because the naming rule (`<<git.branch>>`) has blanks to fill, settle a name with the person and add `--name <name>`. If `⚠ origin/…` shows up, ask whether to pull the base branch first.
   **An exception for this work only (only when the person says so; never add these yourself):** to merge somewhere else, `--into <branch>` (starts from that branch and merges into it); to commit straight to the current branch with no work branch, `--here`. If the command prints `⚠`, show it to the person as is.
3. Make the work pack and read **only that** (a one-off summary of the work folder plus only the related parts of the current state):
   ```bash
   lantern pack W-012     # → .lantern/pack/W-012.md
   ```
4. If `<<file.record>>` doesn't exist, `lantern scaffold doc W-012 "<<doc.record>>"`
5. Read and follow the decision records listed under `adr` in the design. For a choice other works share (authentication · shared tables · API format and so on) that neither the design nor a decision record settles, don't decide it yourself: stop and ask. Once decided, record it with `/l-adr`, and add to the report "Please tell the other parallel sessions to read ADR-NNN too."
<!-- lantern:if build.loop=on -->
6. **Start the loop:** before the first task, run `lantern loop start W-012`. The facts of the loop (start · tries · results) are measured by these commands and written to the run log. **You never say it passed — the command's output is the verdict.**
   - On `✔`, build in the loop of step 3½. Don't change the test files linked to the acceptance criteria (`[<<attr.test>>:: …]`) or the settings files listed in `build.test_config` — changing them voids the pass. Writing new tests in new files is fine (adding to a linked file voids the pass). Running `lantern loop start W-012 --again` for a work whose loop already started is done **only when the person says so** — a restart forgets the earlier failures and limits, and shows as a ⚠ at archive.
   - On `ℹ … goes on with a check after each task`, don't loop; the try command (`attempt`) is refused for this work. Show the person the reasons it gives (an AC without a <<attr.test>> field · a test that isn't committed …) and ask whether to write the tests first, commit them, add `[<<attr.test>>:: tests/test_login.py::test_wrong_password]` to the AC lines and start again. If not, go on task by task with a check after each (steps 1–2).
<!-- lantern:endif -->

## 1. One task at a time (the small loop)
```bash
lantern task next W-012          # the next task that can start, in order (blocked ones are skipped, with the reason)
lantern task next W-012 --all    # every task that can start now — [P] marks tasks that can run at the same time
lantern task start W-012-T03 --by "<your exact model name>"   # stamps [<<attr.start>>:: time] exactly and leaves your model name in [<<attr.worked_by>>:: …] (the kanban shows who is on it now)
```
**Task delegation:** if `--all` shows two or more `[P]` tasks and this tool supports subagents, you may hand the `[P]` tasks **one each** to subagents. Make each follow the same rules (start · evidence · one task = one commit), and never hand out tasks that change the same files together. Without subagent support, do them in turn.

**Domain knowledge:** when some is tied to the task, read **only those sections, right as it starts** — run the `lantern ref read …` lines that `lantern ref domain --work W-012 --task T03` shows.
Read a 📌 verbatim section again right before turning its rule into code. Knowledge that becomes necessary mid-build: find and read it with `/l-domain`, then tie it with `lantern ref attach`.

**Spike tasks** (`<<marker.spike>>` before the title): what they produce is a conclusion, not code. The rules are under "Spike tasks" in `docs/<<folder.rules>>/<<file.task_rules>>`.
- The size is a time limit. If there is no conclusion within it, stop and ask a person.
- If it settles what to choose, record it with `/l-adr` with the evidence checked (call results · where the trial code is). If it only establishes a fact, write it in `<<file.record>>`.
- Don't commit the trial code. If it's needed, rebuild it properly in the building task after. If the conclusion differs from the design, stop and ask before moving to the next task.

1. Build it. When something not in the design comes up, sort it with "Things outside the plan" below before changing anything.
2. Test it<!-- lantern:if build.lint -->, and run lint and type check too (`lantern lint`)<!-- lantern:endif -->. On failure, fix and retry — **at most 3 times**. If the third try fails, stop and report.
3. Leave evidence in `<<file.record>>`:
   - One line in the `## Evidence` table: task · commit (filled after committing) · files changed · test results (command and pass count) · acceptance criteria
   - For screens, save a capture to `<<folder.screens>>/build/` and write its path
   - If the schema changed, one line in `## <<section.schema>>` (date · change · why/ADR · migration file) — **if a migration has to run against a real database, stop and ask**
   - Overwrite `## <<section.now>>` (progress · next · blocked, 3–5 lines)
4. Check it off and commit:
   ```bash
   lantern task done W-012-T03 --by "<your exact model name>"   # [<<attr.finish>>:: time] · [<<attr.worked_by>>:: …] + acceptance checkpoint notice
   ```
   For `--by`, write **your exact model name** (e.g. `claude-opus-5-5`, `gpt-5.1-codex`, `gemini-3-pro`). The same name as at the start is written once. If a person worked on this task too, add their name: `--by "<model>, <name>"`. A task a person did alone gets only their name.
   Commit message format (if the user has commit rules, follow them, with the ID at the end):
```
<<commit.template>>
```
<!-- lantern:if docs.remote=shared -->
   Code + `<<file.tasks>>` + `<<file.record>>` **in one commit**: `git add … && git commit -m "feat: <what> [W-012-T03]"` (follow the user's commit rules, with the ID at the end). After committing, fill the commit column of the evidence table and include it in the next commit.
<!-- lantern:endif -->
<!-- lantern:if docs.remote=local -->
   Code commit `git commit -m "feat: <what> [W-012-T03]"` → then a docs commit pointing to it: `git -C docs add -- "<<folder.works>>/W-012 …" && git -C docs commit -m "docs: W-012-T03 log (code $(git rev-parse --short HEAD))" -- "<<folder.works>>/W-012 …"` (this work's folder only, so documents of other works running in parallel stay out). Never put `docs/` in a code commit.
<!-- lantern:endif -->
   Don't mix several tasks in one commit. A big task may have several commits with the same ID. Don't put any mark that AI did the work (`Co-Authored-By` · `Generated with …` and so on) in the commit message.
5. **Acceptance-criterion checkpoint:** when `task done` announces a checkpoint for `AC-1`, check that AC on its own (related tests · trying the behavior). If it passes, `lantern task ac W-012 AC-1`.<!-- lantern:if build.loop=on --> In a loop, first run that AC's test with `lantern loop attempt W-012 AC-1`.<!-- lantern:endif -->

6. **Screen check:** when a `[<<attr.screen>>:: …]` task is done, run it and check the screen (`verify.browser` in `lantern.yaml`: `<<verify.browser>>`).
<!-- lantern:if verify.browser=auto -->
   - If this AI tool can control a browser (e.g. a browser extension · computer use · the tool's built-in browser · a Playwright MCP), open the screen with it and capture it.
<!-- lantern:endif -->
<!-- lantern:if !verify.browser=auto,none -->
   - Control the browser only with `<<verify.browser>>`. Don't use other skills · MCPs that do something similar.
<!-- lantern:endif -->
<!-- lantern:if !verify.browser=none -->
   - Save the capture in `<<folder.screens>>/build/<screen>.png`. For **functional checks** — does it show, wrap, scroll, respond when pressed — judge from the capture, check off the acceptance criterion (`lantern task ac W-012 AC-n`), and keep the capture as evidence.
<!-- lantern:endif -->
   - **If you can't check it yourself** (<!-- lantern:if verify.browser=none -->this project chose to have a person check<!-- lantern:endif --><!-- lantern:if !verify.browser=none -->no browser control, or it failed to run<!-- lantern:endif -->), leave the task done but don't check off the acceptance criterion. Add one line to `<<file.record>>` and carry on without stopping:
     `- <<marker.person_check>>: <screen> — run <command>, open <address>, look at <what> (AC-n)`
<!-- lantern:if plan.ui_reference=required -->
   - **Whether it matches the mockup** is for a person to decide. If the mockup is a PNG too, point out the differences first with the automatic comparison: `lantern screen compare "<<folder.screens>>/build/login.png" "<<folder.screens>>/login.png"` (a hint only). Then **show the capture and the mockup side by side and ask the user**: "Does it match the mockup?" → if it does, check off the AC; if not, for each difference `lantern task add W-012 "<match the difference>" --size <<size.s>> --ac AC-n --screen "<screen>"`. If there's no capture, leave this question as "Waiting for a person" too.
<!-- lantern:endif -->

## 1½. Things outside the plan
**Is it inside this work's purpose?** Inside if the purpose in the work's name explains it, otherwise outside. Something that looks like a fit for another open work is still outside — don't move it there.

| Situation | What to do |
|---|---|
| Inside, a **big change** not in the design | Stop and report (→ `/l-design`) |
| Inside, a **small difference** from the design | Go on. Bring `<<file.design>>` in line with reality, or note the difference in `<<file.record>>` |
| Outside, and **this task's acceptance criteria can be met without fixing it** | Don't fix it: leave a card and go on, even if it's a one-line fix |
| Outside, and **the acceptance criteria can't be met without fixing it** | Stop and go to "Something must come first" |

**Leaving a card:** don't do it yourself: **hand it to one subagent** and keep working (even if it looks simple). Only if this tool has no subagents, do it on the spot. A subagent doesn't know this conversation, so pass what was found, its `file:line` and the work ID in full, along with these steps:
```bash
lantern idea find "<two or three key words>"     # if the same card exists, add to its ## <<section.raw>> with the date and stop
lantern scaffold idea "<short title>" --kind <kind> --raw "Found while building W-012 (<file:line>): <what>" --auto
```
Fill in the one-line summary and why it's good in the new file; write `<<marker.unknown>>` for what you don't know, and remove optional sections with nothing to say. Keep the card out of the task's commit: commit it separately as `docs: record IDEA-NNN` (the subagent doesn't commit), and include the IDEA ID in the final report.

**Something must come first:**
1. Write why it stopped in `## <<section.now>>` and commit the changes so far to the work branch (don't check the task off).
2. Ask the person where to start. Recommend moving to the base branch `<<git.base>>`; unfinished code doesn't get merged into it. For an outage of a running service, also offer starting from the deploy branch (<!-- lantern:if git.pr=deploy -->`<<git.deploy>>`<!-- lantern:endif --><!-- lantern:if !git.pr=deploy -->`<<git.base>>`<!-- lantern:endif -->); if that differs from the base branch, put the fix in both afterwards.
3. On that branch, make the card yourself (the commands above, no subagent), tell them to go on from `/l-plan IDEA-NNN`, and **stop here.**
4. Once that is done and merged, `git checkout <this work's branch>` · `git merge <the merged branch>`, then pick up from `## <<section.now>>`.

**When a person changes the order:** if they say so, or `lantern task next` warns `⚠ … task order differs from the last commit`, don't start the next task.
1. Ask why. If it runs into what must finish first, say what the risk is, but the person decides.
2. Once agreed, fix the line order and `[<<attr.after>>:: …]` in `<<file.tasks>>`, note the reason in `<<file.record>>` in one line, run `lantern check` · `lantern report` and commit the documents. Then suggest the next task with `lantern task next`.
3. If not agreed, check with the person and put only the order back.

`[<<attr.after>>:: …]` only takes tasks of this work. Waiting on another work is "Something must come first".

## 2. When to report
- `work`: when the whole work is done · `criterion`: each time an acceptance criterion is complete · `task`: after each task
- **Report and stop right away, whatever the setting:** tests still fail after 3 fixes · you hit a `<<marker.unknown>>` · checking a screen against its mockup · running a migration against a real database · a big change not in the design · something that must come first · an order a person changed
- A report is 3 lines: **what was done · why it stopped · what needs choosing**

## 2½. What you got stuck on goes to the AI retro
When **you** got stuck while building and had to retry or change the approach (how a tool or library behaves, a type error, the environment), write one line once it is solved, even when the loop (`build.loop`) is off. Leave out what worked at once and typos.
```bash
lantern retro note W-012-T03 --stuck "what it got stuck on" --solved "how it was solved" --weakness <<retro_weakness.environment>> --remedy <<retro_remedy.tool_link>> --hypothesis "why, one line"
```
- The weakness and the remedy accept only the values of their lists. If you are not sure, leave out `--weakness` · `--remedy` · `--hypothesis` and write only what it got stuck on. A person confirms. Commit the changed retro file with that task's documents.
<!-- lantern:if integrations -->
- When an outside system (<<integrations>>) made you stuck or take a detour (a command didn't reflect your record · another agent used the same resource · waiting …), add `--integration <name>`. The facts of using it (calls · failures · time waited) are written to the retro by `lantern close l-build --work W-012` once every task is done.
<!-- lantern:endif -->
- **Don't make it a debt card.** Debt (`lantern debt`) is only what **a person** asked or chose to keep. When no person is there, make no debt cards; collect candidates as below.

<!-- lantern:if knowledge -->
## 3. New technologies · libraries → /l-learn candidates
When a new technology comes in while building, collect it as a candidate (leave out ones with notes and known tech, at most <<learn.max_candidates>>). **Don't stop the work**; show them in the final report. Small library choices get one line in the decisions section of `<<file.record>>`; hard-to-reverse choices go to `/l-adr`.
<!-- lantern:endif -->

<!-- lantern:if build.loop=on -->
## 3½. The big loop (build.loop: on · at most <<build.loop_limit>> times)
Only a work for which `lantern loop start W-012` printed `✔` loops (step 6 of 0). Every verdict is a command's output, and the limits (the same AC failing <<build.same_ac_limit>> times in a row · <<build.loop_limit>> big rounds) are counted by the commands too. Once a limit is hit or `⛔` shows, every try and round command for the work is refused.<!-- lantern:if !build.test_one --> `build.test_one` is empty, so nothing is judged per criterion: `attempt` runs the whole suite and only records the try (failures aren't counted), and `finish` judges pass or fail by the whole suite.<!-- lantern:endif -->
1. After each acceptance criterion is built, run its test with `lantern loop attempt W-012 AC-1`. On `✖`, fix it and run the same command again. On `⛔` (one AC failing again and again), stop and report to the person.
2. When every task is done, run `lantern loop finish W-012`. It prints `✔` only when the latest try of every AC passed, the whole suite (<!-- lantern:if build.test -->`<<build.test>>`<!-- lantern:endif -->) passed, the linked tests and settings files are unchanged and no fewer tests ran than before.
   - `✔` → step 4.
   - `✖` → add a task to fix each AC that did not pass (`lantern task add W-012 "<make AC-n pass>" --size <<size.s>> --ac AC-n`), go back to building, and run this section again. Write in `<<file.record>>`: "big loop round n: failing ACs · the cause in one line", and end the line with `[<<retro.run>>:: run ID]` (`lantern loop start W-012` prints the run ID).
   - On `⛔` (invalid) or "the round limit", **finish the retro in step 3 first**, then stop and report (what was done · remaining failures · what needs choosing). Invalid means a test changed or fewer tests ran: say what was printed, as it was.
3. **Retro:** when the loop ends (`✔` · `⛔` · the limit), run `lantern retro add W-012`. For each acceptance criterion (or check) that did not pass on the first try, lantern has already written the retro entry — don't edit the header line (time · work · tries · result · run) or its `<<retro.detail>>` sub-bullet. When the command shows rows to judge, fill the judgment fields row by row with `lantern retro judge <run ID> <AC-n or check> --weakness <<retro_weakness.spec>> --remedy <<retro_remedy.lanternspec>> --hypothesis "one line"`.
   - Pick the weakness and the remedy only from the lists the command shows (a value outside them is refused). Write the hypothesis in one line from **facts you checked**, and say so when it is a guess. Don't invent versions or causes. The suggestion (`--suggestion`) is optional.
   - Confirmation (`[<<retro.confirmed>>:: ✅]`) is a person's, once a week with `lantern retro review`. You don't confirm.
<!-- lantern:endif -->

<!-- lantern:if build.review=on -->
## 3¾. Review after the build (build.review: on · after the first review, at most <<build.review_limit>> rounds of fixing and reviewing again)
When the acceptance-criteria tests all pass (for the automatic loop, when the loop ends), get a review **before applying to the current state**. The reviewer does not see the conversation that built this; it sees only the pack (plan · design · development principles · file rules · the changes since the work started · the test result). The verdict is read by code from the reviewer's own lines and written to the run log — **you don't retell or change the verdict.** The rounds left are counted by the command too.
1. Make the pack.
<!-- lantern:if review_subagent -->
   `lantern review pack W-012 --tool claude` — call the `lantern-reviewer` sub-agent as the output says ("Review W-012, the pack is <path>"). **Don't add the build conversation or your own explanation.** When the sub-agent finishes, a hook writes its answer as the verdict.
<!-- lantern:endif -->
<!-- lantern:if !review_subagent -->
<!-- lantern:if tool=claude -->
   `lantern review pack W-012 --tool claude` — run the printed command to start the reviewer in a fresh context. When the file with its answer exists, record it with the `lantern review record W-012 --file <answer file>` command the output tells you. If the command cannot run (sandbox block · not installed · not signed in), don't review it yourself: hand the printed command to the person as it is.
<!-- lantern:endif -->
<!-- lantern:if tool=codex -->
   `lantern review pack W-012 --tool codex` — run the printed command to start the reviewer in a fresh context. When the file with its answer exists, record it with the `lantern review record W-012 --file <answer file>` command the output tells you. If the command cannot run (sandbox block · not installed · not signed in), don't review it yourself: hand the printed command to the person as it is.
<!-- lantern:endif -->
<!-- lantern:if tool=antigravity -->
   `lantern review pack W-012 --tool antigravity` — run the printed command to start the reviewer in a fresh context. When the file with its answer exists, record it with the `lantern review record W-012 --file <answer file>` command the output tells you. If the command cannot run (sandbox block · not installed · not signed in), don't review it yourself: hand the printed command to the person as it is.
<!-- lantern:endif -->
<!-- lantern:endif -->
   If the command refuses (the review is off · no change · already done · no round left), pass its words to the person as they are. If this tool can't start a fresh context, don't review it yourself: hand it to the person.
2. Check the verdict with `lantern review status W-012` (a fact the command read).
   - Nothing left → step 4.
   - If it says the pack was made and it is waiting for the answer, the reviewer's answer did not fit the form or could not be recorded. Call the reviewer **once more** with the same pack and have it answer every item in the form. If it still isn't recorded, stop and hand it to the person. **You don't record the verdict yourself (`lantern review record W-012 --file <answer file>` is only for cases that hand you the reviewer's answer in a file)**<!-- lantern:if review_subagent --> (in Claude Code a hook records it; a round recorded by hand shows as a ⚠ at archive)<!-- lantern:endif -->.
   - Issues left → fix each (following its ground `file:line`). Don't weaken a test. After fixing, run the tests again (for the automatic loop, `lantern loop finish W-012`) and go back to 1 for another review.
   - If it says no round is left, **finish the retro judgment in step 3 first**, then stop and report the remaining issues to the person as they are (what was done · the issues left · what needs choosing).
3. When there were issues (whether it ended clean or stopped at the limit), a `[<<retro.check>>:: <<retro_check.review>>]` entry is added to the AI retro by itself. Run `lantern retro add W-012` to see the run ID and allowed lists, then fill its judgment with `lantern retro judge <run ID> review --weakness <<retro_weakness.verification>> --remedy <<retro_remedy.harness_config>> --hypothesis "one line"` (when the review itself was wrong, record the weakness `<<retro_weakness.verification>>`; a person confirms it).
<!-- lantern:endif -->

## 4. When everything is done — apply to the current state
If `lantern task next W-012` says **"This folder is a worktree for parallel work"**, stop here. `/l-finish` brings the documents several works share up to date from the base folder in one go:
- Commit all of this work's documents: `<<file.tasks>>`, `<<file.record>>`, and `<<folder.sessions>>/<date>-W-012.md` saved automatically when the conversation was compacted. Don't touch the current-state documents, the archive or the report.
- Check that `git status` shows nothing left. If files are left, `/l-finish` can't remove this worktree even after merging it.
- Final report: the evidence summary (tasks · commits · tests · acceptance criteria) · any "Waiting for a person" left, and "Please run `/l-finish W-012` in the base folder."

Otherwise, when it says every task is done:
0. If `<<file.record>>` still has "Waiting for a person" lines, gather them with how to check and ask the person. Once confirmed, check off those acceptance criteria (`lantern task ac`) and change the line to "Checked by a person: matches (date)". If something is off, add a task to fix it (`lantern task add`) and go back to step 1.
1. Show **one summary** of the design changes to merge into the current state:
   ```
   📘 Feature List  ✚ Sign in with Google (W-012)
   🏗 Architecture  ✎ add Google OAuth to the sign-in flow
   🗄 Data          ✚ users.google_id   (⚠ data structure change)
   🔌 API           —
   🔀 Diagrams      ✎ Refund decision (7 days → 14 days)
   → [Apply all] / [Pick what to apply] / [Change something]
   ```
   - `required`: always ask. `auto`: apply first, then report the summary (undo with git if wrong).
   - **Data structure and API changes are always asked about, whatever the setting.**
2. Apply it: each fact in one place — link the work it came from.
   - Data: merge the design's DBML changes into `<<folder.current>>/<<folder.data>>/schema.dbml` → `lantern check-dbml` → `lantern dbml render`
   - Diagrams: for each drawing in the design ask "does the code still work this way after this work?" Yes → `lantern diagram keep "<name>" --work W-012` puts it in `<<folder.current>>/<<folder.diagrams>>/`; bring that document's table and examples in line with the design and add one line to its history. No → leave it to be archived with the design. A document of logic this work retired is not deleted: `lantern meta set "<document>" status="<<current_status.inactive>>"`.
   - If the idea card this work came from (linked in `<<file.plan>>`) has a table filled in afterwards, fill it — Feature `Result` · Improvement `Improvement result` · Bug `Cause and fix` · Experiment `Result` · Tech Review `Conclusion`. Write only what `<<file.record>>` and the commits confirm, a line or two per cell, and only link the work documents. Skip it when there is no card or no such table.
   - When each applied document was checked: `lantern meta set "<document>" checked_commit=$(git rev-parse --short HEAD)` (and `code` if more code paths are involved)
<!-- lantern:if !git.pr=work -->
3. Merge the work branch into the base branch and clean up (bring in the base branch → test → merge → clean up). On a conflict, follow **On a conflict** below:
   ```bash
   lantern work finish W-012
   lantern work archive W-012      # work folder → <<folder.archive>>/ (links are fixed too)
   ```
   If `finish` says **the folder stays**, it ran inside a worktree: from `archive` on, through step 4 below and committing the documents, move to the folder it names, and finally run the clean-up command it gives. If that says the session can't delete the folder, don't remove it another way (`git worktree remove` stops halfway and breaks it): show the person the command to run in a terminal.
<!-- lantern:endif -->
<!-- lantern:if git.pr=work -->
3. Bring the base branch into the work branch and test; merging is left to the PR. On a conflict, follow **On a conflict** below:
   ```bash
   lantern work finish W-012       # bring in the base branch → test (no merge)
   lantern work archive W-012      # work folder → <<folder.archive>>/ (links are fixed too)
   ```
   After committing the documents, tell the person to run `/l-pr`.
<!-- lantern:endif -->
   If `archive` says it made a 🧠 understanding-debt card, mention it in one line in the final report (the work was built by an automatic loop without being understood). If it says an idea became <<idea_status.done.label>>, mention that in one line too.
   **On a conflict:** when only generated documents conflict, `finish` handles it. When it stops because other files conflict too, run `git merge <base branch>` on the work branch as it says, and handle each file:
   - **Generated documents** (`<<file.moc>>` · `<<file.report>>` · `<<folder.past_reports>>` · `<<file.debt_status>>`): take the base branch's side with `git checkout --theirs -- <file>`. Step 4 below rebuilds them.
   - **Written documents in `<<folder.current>>`:** keep the facts from **both** sides. Don't delete a line another work wrote or take one side's whole file. In the frontmatter, make `updated` the later date and `code` the combined list, and set `checked_commit` again after the merge commit. If the same fact differs between sides, check which is right in the merged code; if the code can't tell, `git merge --abort` and ask the person.
   - **Data · API documents:** show the person the combined result and ask (even under `auto`). Once approved, check it with `lantern check-dbml`.
   - **Code and anything else:** don't resolve it yourself. `git merge --abort` and tell the person which files conflicted.

   When all are handled: `lantern check` → `git add <files>` → `git commit --no-edit` → run `lantern work finish W-012` again.
4. Drift check + refresh the report + common wrap-up (the documents commit comes last — documents changed after it stay uncommitted):
   ```bash
   lantern scan
   lantern report
   lantern close l-build --work W-012 --commit   # commits this work's documents, archive folder · idea cards · current-state updates included
   ```
5. Final report: evidence summary (tasks · commits · tests · ACs) · what was applied · drift found by `scan` · debt candidates · idea cards left while building · any `⚠` from `finish` (a notice to merge into another branch too is the person's call; don't merge on your own) · the next task.
