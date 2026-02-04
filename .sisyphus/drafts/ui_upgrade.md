# Draft: Git Manager UI Upgrade (ttkbootstrap)

## Requirements (Confirmed)
- **Library**: `ttkbootstrap` (Modern Tkinter wrapper)
- **Goal**: Replace CLI menu with Desktop GUI.

## UI Design
- **Theme**: `superhero` (Dark, coding-friendly) or user choice.
- **Layout**:
  - **Header**: Repo Path & Current Branch (Auto-refresh).
  - **Action Area**: 3 Main Buttons (Upload, Download, Restore).
  - **Output Area**: ScrolledText widget to display logs (replacing console prints).
  - **Status Bar**: Ready/Busy indicator.

## Technical Details
- **Threading**: Git operations (Push/Pull) must run in separate threads to avoid freezing the UI.
- **Inputs**:
  - Commit Message: `Querybox.get_string`
  - Confirmation: `Messagebox.show_question`
- **Console Redirection**: Redirect `stdout` to the GUI text widget so existing print statements work.

## Open Questions
1. **Theme Preference**: Dark or Light?
