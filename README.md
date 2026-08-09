# Finder Folder Sizes

[中文说明](README.zh-CN.md)

Finder Folder Sizes provides the `finder-sizes` macOS command, which enables Finder's **Calculate all sizes** option for the current folder and existing list-view settings below it.

It is designed for users who want folder sizes in Finder's Size column without manually opening View Options for every folder.

## Features

- Handles the current folder's record stored in its parent `.DS_Store`.
- Recursively scans existing `.DS_Store` files below the current directory.
- Supports the `lsvp`, `lsvP`, and macOS 26 `lsvC` list-view records.
- Enables only `calculateAllSizes`; sorting, grouping, columns, icon size, text size, and other Finder settings are preserved.
- Never creates a `.DS_Store` or a new list-view record.
- Changes only the existing binary-plist object reference for the target Boolean value.
- Closes affected Finder windows before writing so cached settings are flushed.
- Restarts Finder only when records were changed, then verifies that the settings persisted.
- Shows an interactive warning, activity spinner, and final report.
- Skips symbolic-link traversal.
- Includes an optional Automator Quick Action for Finder’s contextual menu.

## Requirements

- macOS with Finder
- Python 3.10 or later
- [`ds-store`](https://pypi.org/project/ds-store/) 1.3.3
- Built-in macOS commands: `osascript` and `killall`

The current implementation was verified on macOS 26.5.2.

## Installation

Clone the repository:

```bash
git clone https://github.com/Jingyuan-Zheng/finder-folder-sizes.git
cd finder-folder-sizes
```

Install the Python dependency:

```bash
python3 -m pip install --user --break-system-packages -r requirements.txt
```

Install the command in your user-local binary directory:

```bash
mkdir -p ~/.local/bin
install -m 755 finder-sizes ~/.local/bin/finder-sizes
```

If `~/.local/bin` is not already in your `PATH`, add this line to `~/.zshrc`:

```bash
export PATH="$HOME/.local/bin:$PATH"
```

Open a new terminal or reload the shell configuration:

```bash
source ~/.zshrc
```

## Usage

Change to the directory you want to process, then run the command:

```bash
cd '/Volumes/Backup Apple/Archive'
finder-sizes
```

Before doing anything, the command displays a safety warning:

```text
WARNING
Target: /Volumes/Backup Apple/Archive
- Open Finder windows at or below the target will be closed.
- If changes are made, Finder will be force-restarted, closing all Finder windows.
- Do not continue while Finder is copying or moving files.
Continue? [y/N]:
```

Enter `y` or `yes` to continue. Press Enter or enter anything else to cancel without changing files.

Example result:

```text
Root: /Volumes/Backup Apple/Archive
Finder windows closed: 1
Finder restarted: yes
Directories scanned: 10
Existing .DS_Store scanned: 10
Current-folder parent records found: 2
Existing list-view settings found: 1
Relevant records found: 2
Already enabled records: 0
Records updated: 2
.DS_Store files changed: 1
Errors: 0
```

## Finder Quick Action (Automator)

The repository includes an optional **Finder Folder Sizes** Quick Action. It is useful when you prefer Finder’s contextual menu to the terminal.

After installing `finder-sizes` and its Python dependency above, run this from the repository root:

```bash
chmod +x install-quick-action.sh
./install-quick-action.sh
```

In Finder, select one or more items, then choose **Quick Actions** or **Services** → **Finder Folder Sizes**.

- A selected folder is processed as the target folder.
- A selected file is processed through its parent folder.
- Multiple selections are deduplicated by target folder.
- The Quick Action presents a Continue/Cancel confirmation, then displays the same report as the command starting at `Root:`. The command’s internal warning text is hidden because the Quick Action already asks for confirmation.
- At run time, it locates `finder-sizes` from your `PATH` and finds a Python interpreter that can import `ds_store`; it does not rely on the maintainer’s local Python path.

If the menu item does not appear immediately, quit and reopen Finder once. To remove only the Quick Action:

```bash
rm -rf "$HOME/Library/Services/Finder Folder Sizes.workflow"
/System/Library/CoreServices/pbs -flush
```

## How it works

Finder commonly stores a folder's own view settings in its parent's `.DS_Store`, under an entry named after the folder. View settings for descendants are found in existing `.DS_Store` files inside the selected tree.

For each existing `lsvp`, `lsvP`, or `lsvC` binary-plist record, `finder-sizes` locates `calculateAllSizes`. When it is false, the tool changes only that value's object reference to an existing true object of the same size. The file length and every unrelated logical setting remain unchanged.

Finder also caches view settings in memory. The tool therefore closes Finder windows within the target scope before scanning. If it changes any records, it force-restarts Finder and re-reads the affected records to confirm that the values survived the restart.

## Safety notes

- Do not run the command while Finder is copying or moving files. A successful update force-restarts Finder.
- The tool modifies Finder metadata, not the files and folders displayed by Finder.
- Only existing relevant records are changed. Folders without saved list-view settings are skipped.
- Folder-size calculation can take time for large directories or external drives. Finder may temporarily display `--` while calculating.
- Keep normal backups of important volumes even though the tool validates every planned byte change.

## Uninstall

Remove the command:

```bash
rm ~/.local/bin/finder-sizes
```

Optionally remove the Python dependency:

```bash
python3 -m pip uninstall ds-store
```

## Development and tests

Run the unit tests:

```bash
python3 -m unittest discover -s tests -v
```

Check syntax:

```bash
python3 -m py_compile finder-sizes
```

The tests cover the binary-plist reference update, including shared Boolean objects, already-enabled records, and missing fields.

## License

[MIT](LICENSE) © 2026 Jingyuan Zheng
