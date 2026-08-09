#!/bin/zsh
# Install the Finder Folder Sizes Automator Quick Action for the current user.

set -eu

repo_dir="$(cd "$(dirname "$0")" && pwd)"
source_workflow="$repo_dir/automator/Finder Folder Sizes.workflow"
destination_workflow="$HOME/Library/Services/Finder Folder Sizes.workflow"

if [ ! -d "$source_workflow" ]; then
  print -u2 "Missing workflow: $source_workflow"
  exit 1
fi

if ! command -v finder-sizes >/dev/null 2>&1; then
  print -u2 "finder-sizes was not found in PATH. Install the command first."
  exit 1
fi

python_bin=""
for candidate in "$(command -v python3 2>/dev/null || true)" "$(command -v python3.13 2>/dev/null || true)" "$(command -v python3.12 2>/dev/null || true)" /opt/anaconda3/bin/python3.12 /opt/homebrew/bin/python3.12 /usr/local/bin/python3.12; do
  if [ -n "$candidate" ] && [ -x "$candidate" ] && "$candidate" -c 'import ds_store' >/dev/null 2>&1; then
    python_bin="$candidate"
    break
  fi
done

if [ -z "$python_bin" ]; then
  print -u2 "ds-store was not found in a supported Python interpreter."
  print -u2 "Install it with the same Python you use for finder-sizes:"
  print -u2 "  python3 -m pip install --user --break-system-packages -r requirements.txt"
  exit 1
fi

mkdir -p "$HOME/Library/Services"
ditto "$source_workflow" "$destination_workflow"
/System/Library/CoreServices/pbs -flush || true

print "Installed Finder Folder Sizes Quick Action."
print "Python: $python_bin"
print "In Finder, select a file or folder, then choose Quick Actions or Services > Finder Folder Sizes."
