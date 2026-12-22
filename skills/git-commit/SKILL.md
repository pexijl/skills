---
name: git-commit
description: Inspect working-tree git changes, exclude sensitive and junk untracked files, split unrelated changes into atomic commits at file level when needed, draft compliant commit messages, and commit directly without asking for review. Use when the user wants to commit changes.
---

# Git Commit (All Changes, Atomic Split, Direct Commit)

Create accurate, spec-compliant commits directly from all current Git working-tree changes (`staged`, `unstaged`, and `untracked`) without pausing for review.

## Workflow

### 1. Inspect Changes & Context
Start with a global overview:
- `git status --short`
- `git diff --stat` and `git diff --cached --stat`
- `git diff --name-status` and `git diff --cached --name-status`
- `git log -n 10 --oneline` (to detect existing repo commit conventions)
- `git branch --show-current` (to check for Issue/PR numbers in the branch name)

Read diffs proportionally to change size:
- **Small diffs**: read full `git diff` and `git diff --cached`.
- **Large diffs (many files or large output)**: skip full diffs of lockfiles, generated files, and pure formatting bulk diffs; read representative files or inspect remaining files in batches by directory.
- **Untracked files**: inspect names, sizes, and contents as needed to judge what they contain.

**Completion criterion:**
- If there are no changes in the working tree or staging area, stop immediately and inform the user that nothing has changed.

### 2. Filter & Plan Commit Groups
Before staging, exclude:
- **Suspected secrets / sensitive files**: e.g. `.env`, private keys, API keys, tokens, credentials.
- **Obvious temporary / build / log / oversized untracked files**: e.g. `*.log`, cache/temp files, build artifacts, large binaries.

Record every skipped file and the reason. If any excluded file was already staged, unstage it (`git reset HEAD -- <path>`). If nothing remains after exclusions, stop and report the skipped files without committing.

**Group eligible changes at file level:**
- If all eligible changes belong to one logical concern (including cohesive bulk changes like a rename or refactor), plan **one commit**.
- If eligible changes span multiple unrelated logical topics, plan **multiple atomic commits grouped by file**. If a single file touches multiple topics, assign it to the commit matching its primary concern (do not attempt hunk-level patching).

### 3. Draft & Execute Each Commit Directly
For each planned group in order:
1. Ensure only that group's files are staged (if splitting multiple groups, unstage other groups first with `git reset` or `git reset HEAD -- <path>`, then `git add` the group's files).
2. Draft the commit message strictly from that group's staged diff.
3. Run `git commit` directly (preserving multi-line formatting when a body or footer is present). Do not ask for review or confirmation first.

**Convention priority:**
1. **Repository convention first**: If `git log` (or repo commit config) shows a clear, consistent format and language, follow it.
2. **Default spec (fallback when no clear repo convention exists)**: Conventional Commits with **Chinese-first** wording:
   - **Format**: `<type>(<scope>): <subject>`
   - **Type**: Standard English type — `feat`, `fix`, `refactor`, `docs`, `test`, `chore`, `style`, `perf`, `build`, `ci`.
   - **Scope**: Optional; include only when changes focus on a single module/directory, using the English module or directory name (e.g. `feat(auth): 支持令牌自动续期`).
   - **Subject**: Concise Chinese summary of the core change, with no trailing period.
   - **Body**: Keep single-line for simple changes. Add a blank line and brief Chinese bullet points only when the change spans multiple logical parts or has non-obvious motivation (explain *why* and the *key changes*).
   - **Footer**:
     - Include `BREAKING CHANGE: <中文说明>` whenever a breaking change is introduced.
     - If the branch name or user context mentions an Issue/PR number, append a reference (e.g. `Refs #123`).
   - **Plain text**: Output clean text without emoji or AI attribution/co-author trailers (such as `Co-authored-by`).

**If `git commit` fails:**
- **Format / lint hook errors**: Automatically fix the format/lint issues on the staged files only, re-stage them, and retry `git commit`.
- **`commitlint` or other non-format/lint errors** (or if auto-fix fails): Stop immediately and report the error output (along with any commits already completed).
- Never pass `--no-verify` to bypass hooks.

### 4. Report Result
Verify the created commit(s) with `git log -n <count> --oneline` and report:
- Each commit's `--oneline` summary and full commit message in a fenced code block.
- Brief notes below (only when applicable):
  - Any skipped files (suspected secrets/sensitive files or temporary/build/oversized untracked files) and why they were excluded.
  - Any file that touched multiple topics and was grouped with its primary concern.
  - Any `BREAKING CHANGE` included.
  - Any format/lint issues that were auto-fixed and re-staged before committing.
