---
name: git-commit
description: Inspect staged git changes, draft a compliant commit message for user review, and commit only after explicit approval. Use when the user wants to commit staged changes or generate a git commit message.
---

# Git Commit (Staged Only, Review Before Commit)

Create an accurate, spec-compliant commit from the current Git staging area, with mandatory user review before committing.

## Workflow

### 1. Inspect the Staging Area & Context
Run:
- `git diff --cached --stat`
- `git diff --cached`
- `git log -n 10 --oneline` (to detect existing repo commit conventions)
- `git branch --show-current` (to check for Issue/PR numbers in the branch name)

**Completion criterion:**
- If the staging area is empty, stop immediately and inform the user that nothing is staged.
- Only analyze staged changes; leave unstaged and untracked files untouched.

### 2. Draft the Commit Message
Base the message strictly on the staged diff.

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

**Mixed-intent check:**
- If the staged diff mixes two or more unrelated changes (e.g. a new feature plus an unrelated bug fix), note this to the user and suggest splitting into atomic commits, while still providing a combined draft so the user can choose.

### 3. Present for User Review (Required Gate)
Display the drafted commit message in a fenced code block (along with any split-commit suggestion if applicable) and ask the user to confirm or request edits.

**Completion criterion:**
- Wait for explicit user approval before executing `git commit`.
- If the user requests changes, revise the message and present it again.

### 4. Execute Commit
After the user approves:
- Run `git commit` with the exact approved message (preserving multi-line formatting when a body or footer is present).
- Verify and report the created commit using `git log -1 --oneline`.
