# Draft: Python Git Automation Tool

## Requirements (Confirmed)
- **Language**: Python
- **Library**: `GitPython` (requires `pip install gitpython`)
- **Interface**: Interactive Console Menu (Text-based UI)
- **Features**:
  - **Upload**: `git add .` -> Prompt for commit message -> `git commit` -> `git push`
  - **Download**: `git pull`
  - **Restore**: `git fetch` -> `git reset --hard origin/<current_branch>`
- **Target**: Current working directory.
- **Branch**: Auto-detect current active branch.

## Technical Decisions
- **Dependency Check**: Script should try to import `git`. If fails, print "Please run: pip install gitpython" and exit.
- **Repo Check**: Initialize `git.Repo('.')`. If InvalidGitRepositoryError, print error and exit.
- **Loop**: `while True` loop for the menu until user selects Exit.

## Verification Strategy
- **Automated Tests**: None (User requested).
- **Agent Verification**: 
  1. Create a temporary directory `temp_git_test`.
  2. Initialize a git repo there.
  3. Run the script from that directory using `interactive_bash` or `subprocess`.
  4. Verify the git state changes (e.g., file committed, reset performed).
