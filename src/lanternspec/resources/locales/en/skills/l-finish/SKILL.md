---
name: l-finish
description: Wrap up parallel works — merge the works finished in worktrees into the base branch one by one from the base folder (bring in the base branch → test → merge → clean up), then, once all pass, update the current state, archive and report in one go. Run it from the base folder in a single session. Use after parallel works finish in their worktrees.
invocation: manual
argument-hint: "[W-NNN …]"
---

# /l-finish — wrap up parallel works

**Purpose:** merge the works finished in worktrees into the base branch one by one, and once all pass, bring the current-state documents up to date in one go.
Only this skill changes the documents several works share (current state · archive · report), so run it **from the base folder, in a single session**.

Input: `$ARGUMENTS` — the works to merge (`W-001 W-002`). Without it, let the person choose.
Current settings: current-state update `<<build.merge_approval>>`<!-- lantern:if build.test --> · tests `<<build.test>>`<!-- lantern:endif -->

## 0. Before starting
- Before merging, read each work’s documents from its actual worktree. Report blocked merges only in the final conversation response, without writing to that work’s documents in the base folder. Make necessary changes in the owning worktree.
- Check that this runs in the base folder. Inside a worktree, stop and say to run it again from the base folder.
- If `git status` shows uncommitted changes, stop and say: "The base folder has uncommitted changes. Another wrap-up may be in progress."
- Show the works "waiting for /l-finish" from `lantern work list`, and let the person choose which to merge now and in what order (only those given as arguments, if any).

## 0¼. Before merging — waiting for a person
If a chosen work's `<<file.record>>` (the one in its worktree) still has "Waiting for a person" lines, gather them all with how to check and ask the person at once. If you can open the screen yourself, open it first and show the capture alongside.
- Once confirmed, point the work's worktree session to check off the acceptance criteria, or, if the person asks to do it here, check them off with `lantern task ac` in that work's worktree and commit.
- If something is off, leave that work unmerged, and add to the final report "In the W-00N session, fix <what>, then run `/l-finish` again."

## 0½. Before merging — was the same job done two ways?
git can't catch the same job built two ways when it merges without a conflict. Look for it before merging:
```bash
lantern work overlap W-001 W-002     # files really changed in common · dependencies added · decision records
```
Compare each work's `<<file.record>>` (decisions · failed attempts), `<<file.design>>` and the result above, looking for:
different sign-in methods · different libraries doing the same job · APIs of the same kind with different shapes · the same idea built as different tables.

If you find one, don't merge those works yet; show the person **what differs · which you recommend and why · the choices**:
- **Align on one:** once decided, record it with `/l-adr`. Leave the work that must change unmerged, and add to the final report "In the W-002 session, change it to follow ADR-NNN, then run `/l-finish` again." This skill doesn't change code.
- **Keep both:** record why with `/l-adr`, then merge.

If nothing overlaps, go straight to step 1.

<!-- lantern:if !git.pr=work -->
## 1. Merge one at a time (in the chosen order)
```bash
lantern work finish W-001     # bring in the base branch → test → merge → clean up the worktree
```
- On a conflict, follow **On a conflict** in `/l-build` inside that work's folder (the worktree it names), then run it again. Conflicts only in generated documents resolve themselves.
- If the tests fail, leave that work unmerged and ask the person whether to go on to the next work.
- If the session can't delete a worktree folder, don't delete it another way; put the terminal command it gives in the final report.
<!-- lantern:endif -->
<!-- lantern:if git.pr=work -->
## 1. Bring each up to date (in the chosen order)
A PR does the merging. For each work, bring in the base branch and test:
```bash
lantern work finish W-001     # bring in the base branch → test (no merge)
```
- On a conflict, follow **On a conflict** in `/l-build` inside that work's folder, then run it again.
- Do steps 2 · 3 below **for each work, in that work's folder**, commit them on its branch, then point the person to `/l-pr`.
<!-- lantern:endif -->

## 2. Update the current state (every merged work)
- For each work, read `<<file.design>>` and `<<file.record>>`, and show a one-page summary following **When everything is done — apply to the current state** in `/l-build`.
- When several works change the same document (e.g. `<<file.features>>`), show it on one page. Don't delete lines another work wrote.
- The approval rules are the same as `/l-build`. **Always ask about data structure · API changes, whatever the setting.**

## 3. Archive · report
If `lantern work list` shows a branch of these works as "merged", delete it with `git branch -d <branch>` (a branch stays behind when cleaning up the worktree stops halfway). If it can't be deleted, put the command in the final report.
```bash
lantern work archive W-001    # for each merged work, and each work list shows as "done"
lantern scan
lantern report
lantern close l-finish --work W-001 --commit   # for each archived work — commits that work's documents (last)
```
- `archive` postpones a work that a still-running work links to (`⏸`). It gets archived with the `/l-finish` of that work, so just give the reason in the final report.
- If `archive` says it made a 🧠 understanding-debt card (the work was built by an automatic loop without being understood), gather this batch's cards before the final report, show them and **let the person pick which to pay back.** For a picked card, walk the person through that work's `<<file.design>>` and `<<file.record>>`, and once they say they follow it, mark it resolved with `lantern debt resolve D-007`; the rest stay in the ledger. This never stops the wrap-up.
- If a postponed work must be cleaned up first (the running work takes long), ask the person and archive it with `--now`. Tell them it can conflict on merge if the running work edits the same paragraph.

`close --commit` commits the documents work by work (`docs: W-001 Archive [W-001]`). If the documents' `git status` (in their own folder when they live on a separate branch) still shows changes after that, say what they are in the final report.

## 4. Final report
Works merged · works left and why · what was updated · drift found by `scan` · any `⚠` from `finish` · worktrees a person must delete in a terminal.
