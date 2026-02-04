# Plan: Python Git Manager Script

## TL;DR
> **Quick Summary**: A standalone Python script (`git_manager.py`) to automate Git Upload (Add/Commit/Push), Download (Pull), and Restore (Hard Reset) operations using `GitPython`.
> 
> **Deliverables**:
> - `git_manager.py` (Main script)
> 
> **Estimated Effort**: Small
> **Parallel Execution**: NO - sequential
> **Critical Path**: Import Check -> Repo Init -> Menu -> Operations

---

## Context

### Original Request
Create a Python file for git upload, download, and restore functions.

### Interview Summary
**Key Discussions**:
- **Features**: Upload (Full Sync), Download (Pull), Restore (Hard Reset).
- **Library**: `GitPython` preferred over `subprocess`.
- **Interface**: Interactive text menu in terminal.
- **Context**: Operations run in current directory.
- **Testing**: Manual verification by agent (no unit tests).

### Metis/Self Review
**Identified Gaps (Addressed)**:
- **Dependency**: Script must prompt user to install `gitpython` if missing.
- **Safety**: "Restore" must have a confirmation prompt.
- **Error Handling**: Catch `git.exc.GitCommandError` and `InvalidGitRepositoryError`.
- **Usability**: Feedback during network operations.

---

## Work Objectives

### Core Objective
Provide a simple, interactive CLI tool to manage common git workflows for the current directory.

### Concrete Deliverables
- `git_manager.py`

### Definition of Done
- [x] Script runs without crashing.
- [x] Upload: commits and pushes changes.
- [x] Download: pulls changes.
- [x] Restore: resets local state to remote.
- [x] Handles missing `gitpython` gracefully.

### Must Have
- Interactive Menu (1. Upload, 2. Download, 3. Restore, 4. Exit).
- Confirmation before Hard Reset.
- Auto-detection of current branch.

### Must NOT Have
- Hardcoded branch names (must use `active_branch`).
- Silent failures (must print errors).

---

## Verification Strategy

> **UNIVERSAL RULE: ZERO HUMAN INTERVENTION**
> ALL tasks in this plan MUST be verifiable WITHOUT any human action.

### Test Decision
- **Infrastructure exists**: NO
- **Automated tests**: None (Script only)
- **Agent-Executed QA**: YES (Mandatory)

### Agent-Executed QA Scenarios (MANDATORY)

Since the environment is NOT a git repo, the agent must set up a temporary test environment.

```
Scenario: Verify Upload Flow
  Tool: Bash
  Preconditions: git_manager.py exists.
  Steps:
    1. mkdir temp_test_upload && cd temp_test_upload
    2. git init
    3. git config user.email "you@example.com" && git config user.name "Your Name"
    4. # Mock a remote by creating a bare repo sibling
    5. cd .. && mkdir remote_repo.git && cd remote_repo.git && git init --bare
    6. cd ../temp_test_upload && git remote add origin ../remote_repo.git
    7. touch test.txt && echo "v1" > test.txt
    8. # Run script via subprocess/interactive_bash to simulate user input "1" (Upload)
    9. # (Agent will need to automate the input "1", "commit msg", "4" using printf or expect)
    10. python3 ../git_manager.py < input_upload.txt
    11. cd ../remote_repo.git && git log --oneline
  Expected Result: Remote repo shows the new commit.
  Evidence: Git log output.

Scenario: Verify Restore Flow
  Tool: Bash
  Preconditions: Repo set up with a commit.
  Steps:
    1. # Create local changes
    2. echo "bad change" > test.txt
    3. # Run script selection "3" (Restore)
    4. python3 ../git_manager.py < input_restore.txt
    5. cat test.txt
  Expected Result: test.txt content reverted to "v1".
  Evidence: File content output.
```
*(Note: Realistically, the executor might just run the functions directly or use `subprocess` in a python wrapper to drive the inputs if interactive bash is tricky. The key is proving the git commands fired.)*

---

## Execution Strategy

### Parallel Execution Waves
Single wave (Sequential).

---

## TODOs

- [x] 1. Create `git_manager.py` (Core Logic)

  **What to do**:
  - Implement `check_dependency()`: Try `import git`. If fail, print install command & exit.
  - Implement `get_repo()`: Return `git.Repo(os.getcwd())`. Catch invalid repo error.
  - Implement `upload(repo)`: 
    - `repo.git.add('.')`
    - `repo.index.commit(msg)`
    - `repo.remote().push()`
  - Implement `download(repo)`: `repo.remote().pull()`
  - Implement `restore(repo)`: 
    - `repo.remote().fetch()`
    - Ask confirmation.
    - `repo.git.reset('--hard', f'origin/{repo.active_branch.name}')`
  - Implement `main()`: Loop with menu.

  **Recommended Agent Profile**:
  - **Category**: `quick`
  - **Skills**: [`git-master`] (Expert knowledge of git internals for the python wrapper)

  **Parallelization**:
  - **Can Run In Parallel**: NO (Single file)
  
  **References**:
  - `gitpython` docs: `https://gitpython.readthedocs.io/en/stable/tutorial.html`

  **Acceptance Criteria**:
  - [x] Script handles `import git` ImportError.
  - [x] Script handles `git.exc.InvalidGitRepositoryError`.
  - [x] Upload/Download/Restore functions implemented.
  - [x] Restore asks for confirmation.
  
  **Agent-Executed QA Scenarios**:
  - **Scenario**: Verify Dependency Check
    - **Step**: Run script in env without gitpython (if possible, or simulate ImportError).
    - **Expected**: Prints friendly error.
  - **Scenario**: Verify Invalid Repo
    - **Step**: Run script in non-git folder.
    - **Expected**: Prints "Not a git repository".
  - **Scenario**: Verify Git Operations (Functional)
    - **Step**: Create temp repo (init, add remote), run script logic for Upload/Restore.
    - **Expected**: Git state updates correctly.

---

## Phase 2: GUI Upgrade (ttkbootstrap)

> **Goal**: Convert CLI tool to Modern Dark UI.
> **Status**: Planned

### Work Objectives (Phase 2)
- **Refactor**: Separate Git Logic from UI Logic (MVC-ish pattern).
- **GUI**: Build `GitManagerGUI` class with `ttkbootstrap`.
- **Concurrency**: Run git operations in threads to prevent freezing.
- **Logging**: Redirect output to a GUI text widget.

### Architecture Changes
1. **Core Logic**: Modify `upload`, `download`, `restore` to accept `log_callback` instead of `print`.
2. **Inputs**: Replace `input()` with `Querybox` and `Messagebox`.
3. **Window**:
   - `ttk.Window(themename="superhero")`
   - Frame 1: Status (Repository Path, Branch)
   - Frame 2: Buttons (Upload, Download, Restore) - Large, primary colors
   - Frame 3: Log Console (ScrolledText) - Read-only, auto-scroll

### TODOs (Phase 2)

- [x] 1. Install `ttkbootstrap`
  - Command: `pip install ttkbootstrap`

- [x] 2. Refactor `git_manager.py` to GUI
  - **Class**: `GitManagerGUI`
  - **Method**: `setup_ui()` - Layout widgets
  - **Method**: `run_async(target)` - Threading wrapper
  - **Method**: `log(msg, level)` - Update text widget (thread-safe via `after`)
  - **Logic**: Port `upload/download/restore` to use `self.log` and `Querybox`
  - **Main**: Launch GUI instead of CLI loop

  **Acceptance Criteria**:
  - [x] Application opens in Dark Mode (Superhero).
  - [x] Git operations run without freezing window.
  - [x] Logs appear in the text area.
  - [x] Inputs (Commit msg, Confirm) use Dialogs.
