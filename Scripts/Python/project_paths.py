"""Shared paths for scripts in this project, plus a VS Code workspace launcher.

This file lives in <project root>\\Scripts\\Python and works out everything
from there, so it can be copied into any project made from the folder template.

Use it in scripts:
    from project_paths import DATA_RAW_DIR, FIGURES_DIR, OUTPUTS_DIR

Run it directly (or double-click "Open workspace.bat") to create/update
"<project name>.code-workspace" next to this file and open it in VS Code.
The workspace also shows the project root (for README.md); a starter
README.md is created there if the project has none yet.
    python project_paths.py               # write workspace + open VS Code
    python project_paths.py --no-open     # only write/update the workspace file
    python project_paths.py --list        # print all project paths
    python project_paths.py --sync-readme # only sync the README mirror (see below)

README mirror for GitHub: the project overview README.md lives in the project
root, but the git repository usually starts lower (e.g. Scripts\\Python), so
GitHub would never see it. A copy is therefore kept at the top of the
repository and synced both ways: an edit in the root README goes to the copy,
an edit that arrives in the copy (e.g. a `git pull` of a change made on
GitHub) goes back to the root. When both changed, the root wins. Git hooks
(pre-commit, post-merge) do this automatically, so every commit carries the
current README; existing hooks you wrote yourself are never replaced.
"""

import argparse
import hashlib
import json
import os
import shutil
import subprocess
from datetime import date
from pathlib import Path


# --------------------------------------------------------------------------- #
# Project root and name
# --------------------------------------------------------------------------- #
SCRIPTS_PYTHON_DIR = Path(__file__).resolve().parent
SCRIPTS_DIR = SCRIPTS_PYTHON_DIR.parent
PROJECT_ROOT = SCRIPTS_DIR.parent
PROJECT_NAME = PROJECT_ROOT.name


def _project_folder(name: str) -> Path:
    """Return a top-level project folder, allowing '<project name> <name>'.

    E.g. 'Outputs' may also be called 'Master thesis Outputs'.
    """
    candidates = (
        PROJECT_ROOT / name,
        PROJECT_ROOT / f"{PROJECT_NAME} {name}",
    )
    return next((path for path in candidates if path.is_dir()), candidates[0])


# --------------------------------------------------------------------------- #
# Top-level folders
# --------------------------------------------------------------------------- #
DATA_DIR = _project_folder("Data")
FIGURES_DIR = _project_folder("Figures")
GIS_DIR = _project_folder("GIS")
OUTPUTS_DIR = _project_folder("Outputs")
WRITING_DIR = _project_folder("Writing")

# --------------------------------------------------------------------------- #
# Subfolders (from the folder template)
# --------------------------------------------------------------------------- #
DATA_RAW_DIR = DATA_DIR / "Raw"
DATA_RAW_DOCUMENTS_DIR = DATA_RAW_DIR / "Documents"
DATA_RAW_SPATIAL_DIR = DATA_RAW_DIR / "spatial"
DATA_RAW_TABULAR_DIR = DATA_RAW_DIR / "tabular"
DATA_RAW_TIME_SERIES_DIR = DATA_RAW_DIR / "time_series"

DATA_PROCESSED_DIR = DATA_DIR / "Processed"
DATA_PROCESSED_SPATIAL_DIR = DATA_PROCESSED_DIR / "spatial"
DATA_PROCESSED_TABULAR_DIR = DATA_PROCESSED_DIR / "tabular"
DATA_PROCESSED_TIME_SERIES_DIR = DATA_PROCESSED_DIR / "time_series"

GIS_ARCGIS_DIR = GIS_DIR / "ArcGIS"
GIS_QGIS_DIR = GIS_DIR / "QGis"

SCRIPTS_GIS_DIR = SCRIPTS_DIR / "GIS"
SCRIPTS_MATLAB_DIR = SCRIPTS_DIR / "Matlab"
SCRIPTS_R_DIR = SCRIPTS_DIR / "R"

WRITING_SOLO_DIR = WRITING_DIR / "Solo"
WRITING_COLLABORATION_DIR = WRITING_DIR / "Collaboration"


# Every *_DIR constant above, by name (handy for printing / looping).
PATHS: dict[str, Path] = {
    name: value
    for name, value in globals().items()
    if name.endswith("_DIR") and isinstance(value, Path)
}

# Folders shown in the VS Code workspace. The first one (Scripts\Python) is
# the main folder, where the .venv and .vscode settings live.
WORKSPACE_FOLDERS: list[Path] = [
    SCRIPTS_PYTHON_DIR,
    DATA_DIR,
    FIGURES_DIR,
    GIS_DIR,
    OUTPUTS_DIR,
    WRITING_DIR,
]

WORKSPACE_FILE = SCRIPTS_PYTHON_DIR / f"{PROJECT_NAME}.code-workspace"

# The project root is added to the workspace too, so README.md (and Scripts\R,
# Scripts\Matlab, Scripts\GIS) can be reached from VS Code. Top-level folders
# that already have their own entry above are hidden inside it.
README_FILE = PROJECT_ROOT / "README.md"
ROOT_FOLDER_NAME = f"{PROJECT_NAME} (project root)"

README_TEMPLATE = """\
# {name}

> One or two sentences on what this project is and what it should produce.

## Quick start

Double-click `Scripts\\Python\\Open workspace.bat` to open the project in VS Code.
Run `python project_paths.py --list` in `Scripts\\Python` to see all project paths.

This README lives in the project root. A copy is kept at the top of the git
repository so GitHub shows it too; the two are synced automatically on every
commit and pull (or run `python project_paths.py --sync-readme`).

## Folder structure

- `Data\\Raw`: original data, never edited
- `Data\\Processed`: data made from Raw
- `Figures`: plots and maps for reports
- `GIS`: ArcGIS / QGIS projects
- `Outputs`: final products
- `Scripts`: Python, R, MATLAB and GIS scripts
- `Writing`: reports, presentations, admin

## Changelog

| Date | Change |
|---|---|
| {today} | Project created. |
"""


# --------------------------------------------------------------------------- #
# VS Code workspace
# --------------------------------------------------------------------------- #
def _relative_posix(path: Path, start: Path) -> str:
    """Path relative to `start`, with forward slashes as VS Code writes them."""
    return Path(os.path.relpath(path, start)).as_posix()


def ensure_readme(readme_file: Path = README_FILE) -> Path:
    """Create a starter README.md in the project root if there is none."""
    if not readme_file.exists():
        readme_file.write_text(
            README_TEMPLATE.format(name=PROJECT_NAME, today=date.today().isoformat()),
            encoding="utf-8",
        )
        print(f"Created starter README: {readme_file}")
    return readme_file


# --------------------------------------------------------------------------- #
# README mirror inside the git repository (so GitHub shows the overview)
# --------------------------------------------------------------------------- #
README_STATE_FILE_NAME = "readme-mirror-state"  # inside .git, never committed
HOOK_MARKER = "# project_paths.py README mirror hook"
HOOK_NAMES = ("pre-commit", "post-merge")


def _git(*args: str) -> str | None:
    """Run git in this folder; its output, or None if git/the repo is missing."""
    try:
        result = subprocess.run(
            ["git", "-C", str(SCRIPTS_PYTHON_DIR), *args],
            capture_output=True, text=True, check=True,
        )
    except (OSError, subprocess.CalledProcessError):
        return None
    return result.stdout.strip()


def git_repo() -> tuple[Path, Path] | None:
    """(top folder, .git folder) of the repository this file is in, or None."""
    top = _git("rev-parse", "--show-toplevel")
    git_dir = _git("rev-parse", "--absolute-git-dir")
    if not top or not git_dir:
        return None
    return Path(top).resolve(), Path(git_dir).resolve()


def _fingerprint(path: Path) -> str | None:
    """Hash of a file's text with line endings normalised (git may turn LF
    into CRLF on checkout), or None if the file doesn't exist."""
    if not path.is_file():
        return None
    text = path.read_bytes().replace(b"\r\n", b"\n")
    return hashlib.sha256(text).hexdigest()


def sync_readme(git_add: bool = False) -> Path | None:
    """Keep the README copy at the top of the git repository in step with the
    project-root README.md. Returns the copy's path, or None when there is
    no repository or the repository already starts at the project root.

    Which side changed is decided against the fingerprint of the last synced
    version (kept in .git), never by file dates: git checkouts touch dates.
      root changed, copy not  -> root copied to the repository
      copy changed, root not  -> copy copied to the root (e.g. after a pull)
      both changed            -> the root wins (the old copy is still in git)
    With git_add, the copy is staged (used by the pre-commit hook).
    """
    repo = git_repo()
    if repo is None:
        return None
    top, git_dir = repo
    mirror = top / "README.md"
    if mirror.resolve() == README_FILE.resolve():
        return None

    state_file = git_dir / README_STATE_FILE_NAME
    last = state_file.read_text(encoding="utf-8").strip() if state_file.is_file() else None
    root_hash, mirror_hash = _fingerprint(README_FILE), _fingerprint(mirror)

    if root_hash is None and mirror_hash is None:
        return None
    if root_hash != mirror_hash:
        if root_hash is None or (mirror_hash is not None and root_hash == last):
            shutil.copyfile(mirror, README_FILE)
            print(f"README: copied the repository version to the project root ({README_FILE}).")
        else:
            if mirror_hash not in (None, last):
                print("README: changed in both places -- kept the project-root version "
                      "(the previous repository version is still in git history).")
            shutil.copyfile(README_FILE, mirror)
            print(f"README: copied the project-root version into the repository ({mirror}).")
    state_file.write_text(_fingerprint(README_FILE) + "\n", encoding="utf-8")

    if git_add:
        _git("add", "--", str(mirror))
    return mirror


def _hook_script(hook: str, repo_top: Path) -> str:
    """A POSIX sh hook (git for Windows runs hooks with its bundled sh)."""
    script = Path(os.path.relpath(Path(__file__).resolve(), repo_top)).as_posix()
    venv = Path(os.path.relpath(SCRIPTS_PYTHON_DIR / ".venv" / "Scripts" / "python.exe", repo_top)).as_posix()
    add = " --git-add" if hook == "pre-commit" else ""
    return f"""#!/bin/sh
{HOOK_MARKER} -- written by project_paths.py, safe to delete.
cd "$(git rev-parse --show-toplevel)" || exit 0
if [ -x "{venv}" ]; then PY="{venv}"
elif command -v python >/dev/null 2>&1; then PY=python
elif command -v py >/dev/null 2>&1; then PY="py -3"
else echo "README mirror: no Python found, skipped."; exit 0
fi
$PY "{script}" --sync-readme{add} || echo "README mirror: sync failed, see above."
exit 0
"""


def install_git_hooks() -> list[Path]:
    """Install the pre-commit / post-merge hooks that sync the README mirror.
    A hook file that wasn't written by this script is left alone."""
    repo = git_repo()
    if repo is None:
        return []
    top, git_dir = repo
    if (top / "README.md").resolve() == README_FILE.resolve():
        return []
    hooks_dir = git_dir / "hooks"
    hooks_dir.mkdir(exist_ok=True)
    installed = []
    for hook in HOOK_NAMES:
        path = hooks_dir / hook
        if path.exists() and HOOK_MARKER not in path.read_text(encoding="utf-8", errors="replace"):
            print(f"Git hook {path} already exists (not ours) -- left alone. "
                  f"Add `python project_paths.py --sync-readme` to it yourself if you want the mirror.")
            continue
        path.write_text(_hook_script(hook, top), encoding="utf-8", newline="\n")
        path.chmod(0o755)
        installed.append(path)
    return installed


def write_workspace_file(workspace_file: Path = WORKSPACE_FILE) -> Path:
    """Create or update '<project name>.code-workspace'.

    Rewritten: the "folders" list, and the entries in settings["files.exclude"]
    that hide the separately listed folders inside the project-root entry.
    Any other settings, extensions or tasks you added are kept. If the
    existing file can't be parsed (e.g. it contains comments), it is left
    untouched.
    """
    shown = [folder for folder in dict.fromkeys(WORKSPACE_FOLDERS) if folder.is_dir()]
    folders = [{"path": _relative_posix(folder, workspace_file.parent)} for folder in shown]
    # Project root goes second, right after the main (Scripts\Python) folder.
    folders.insert(1, {
        "path": _relative_posix(PROJECT_ROOT, workspace_file.parent),
        "name": ROOT_FOLDER_NAME,
    })

    # Hide, inside the root entry, the top-level folders that have their own
    # entry. A pattern without "**/" only matches at the top of a workspace
    # folder, so these don't hide anything deeper down.
    hidden = {
        folder.name: True for folder in shown if folder.parent == PROJECT_ROOT
    }

    workspace: dict = {"folders": folders, "settings": {}}
    if workspace_file.exists():
        try:
            existing = json.loads(workspace_file.read_text(encoding="utf-8-sig"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            print(f"Kept existing workspace file as is (could not parse): {workspace_file}")
            return workspace_file
        existing["folders"] = folders
        workspace = existing

    settings = workspace.setdefault("settings", {})
    settings["files.exclude"] = {**settings.get("files.exclude", {}), **hidden}

    workspace_file.write_text(json.dumps(workspace, indent="\t") + "\n", encoding="utf-8")
    return workspace_file


def open_workspace(workspace_file: Path = WORKSPACE_FILE) -> None:
    """Open the workspace file in VS Code (uses the `code` command)."""
    if os.name == "nt":
        # `code` is code.cmd on Windows, so it has to go through cmd.exe.
        subprocess.run(["cmd.exe", "/d", "/c", "code", str(workspace_file)], check=True)
    else:
        subprocess.run(["code", str(workspace_file)], check=True)


def open_in_explorer(folder: Path = PROJECT_ROOT) -> None:
    """Open a project folder in Windows File Explorer."""
    if not folder.is_dir():
        raise NotADirectoryError(folder)
    if os.name != "nt":
        raise OSError("File Explorer can only be opened on Windows.")

    os.startfile(str(folder))


def print_paths() -> None:
    """Print every project path and whether it exists."""
    print(f"PROJECT_NAME = {PROJECT_NAME}")
    print(f"PROJECT_ROOT = {PROJECT_ROOT}")
    width = max(len(name) for name in PATHS)
    for name, path in PATHS.items():
        marker = " " if path.is_dir() else "!"  # ! = folder does not exist
        print(f"{marker} {name:<{width}} = {path}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--no-open", action="store_true", help="only write the workspace file")
    parser.add_argument("--list", action="store_true", help="print all project paths and exit")
    parser.add_argument("--sync-readme", action="store_true",
                        help="only sync the project-root README.md with its copy in the git repository")
    parser.add_argument("--git-add", action="store_true", help="with --sync-readme: also stage the copy")
    args = parser.parse_args()

    if args.list:
        print_paths()
        return
    if args.sync_readme:
        sync_readme(git_add=args.git_add)
        return

    sync_readme()  # first, so a README that only exists in the repository is restored to the root
    ensure_readme()
    sync_readme()
    for hook in install_git_hooks():
        print(f"Git hook: {hook}")
    workspace_file = write_workspace_file()
    print(f"Workspace: {workspace_file}")
    if not args.no_open:
        open_workspace(workspace_file)


if __name__ == "__main__":
    main()
