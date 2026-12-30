========================
Ditto Hunt Release Notes
========================

Version 1.3     30 December 2026
----------------------------
- Require Python 3.8 or later.
- Make PyQt5 an optional dependency; install it with pip install 'dittohunt[qt]'.
- Fix the packaged entry point (the dittohunt command is now a gui script).
- Results tree columns fill the available width by default.
- Debian package: add missing runtime dependency on python3-humanize.
- Generate the Qt resource module on demand during source builds.

Version 1.2     28 December 2026
----------------------------
- Python 3 only: dropped Python 2 support.
- Use SHA-1 instead of MD5 for duplicate detection.
- Skip zero-length files; follow symlinked directories.
- Add file Size and Modified columns to the results tree.
- Sort parent and child results independently.
- Save and restore window geometry and options between runs.
- Handle per-file read errors without aborting the search.
- Add man page, desktop integration, and Debian packaging.

Version 1.1     16 July 2017
----------------------------
- Fix README install instructions.
- Show number of files in confirmation dialogs
- Rework options for searching
- Add refresh button
- Add menu option to copy path to clipboard
- Add handling of FindThread errors
- Fix PyQt5 issue where progress dialog sometimes ghosts
- Fix bug where status is not updated
- Add expand/collapse actions
- Add move button
- Handle and show errors from FindThread
- Show open menu for all tree items
- Show PREVIEW in preview label when no image
- Add tooltips for GUI widgets
- Make statusbar message permanent

Version 1.0     15 July 2017
----------------------------
- Initial alpha release.
