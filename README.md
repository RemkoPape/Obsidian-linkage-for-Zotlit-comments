# Obsidian linkage for Zotlit comments

> An Obsidian plugin, **ZotLit Comment Links**, that adds `[[` autocomplete to the
> annotation comments of ZotLit, so a comment on a PDF can link to your notes.

It works in the comment popup of the PDF viewer and in the annotation sidebar.
The plugin only reads your notes, and sends nothing off your computer. ZotLit
saves the finished comment to Zotero as usual.

## Install

Needs Obsidian 1.15.1 or newer on desktop, with ZotLit installed.

1. Copy the folder `Scripts\Python\zotlit-comment-links` (`main.js` and
   `manifest.json`) into `<your vault>\.obsidian\plugins\`.
2. Restart Obsidian, then turn on **ZotLit Comment Links** under
   Settings → Community plugins.

There is no build step: `main.js` is the source.

## Use

Type `[[` in a ZotLit comment, followed by part of a note's name or alias.

| Key | Action |
|---|---|
| `↑` / `↓` | Move through the list |
| `Enter` / `Tab` / click | Insert the link |
| `Esc` | Close the list, and keep it closed for this link |

- **Search** ignores case and accents (`o` also finds `ø`), and matches words in
  any order. The list shows the 8 best matches.
- **Aliases** are inserted as `[[note|alias]]`.
- **Notes that share a name** are inserted with their folder: `[[folder/note|note]]`.
- **New notes**: if no name or alias matches exactly, the last row links to a note
  that does not exist yet. The plugin does not create the note.
- **After `|` or `#`** the list closes, so type display text and headings by hand.

## Settings

**Folders to leave out**: notes in these folders, and their subfolders, do not show
in the list. Give paths from the top of the vault, separated by commas. The default is
`5. Calendar, templates, Private`; change it to fit your own vault.

## Limitation

The plugin finds comment boxes by an internal ZotLit label
(`zt-field-editor-label-`). If the list stops appearing after a ZotLit update,
check the `EDITOR` line at the top of `main.js` first.

## Project workspace

Double-click `Scripts\Python\Open workspace.bat` to open the project in VS Code.
Run `python project_paths.py --list` in `Scripts\Python` to see all project paths.

This README lives in the project root. A copy is kept at the top of the git
repository so GitHub shows it too; the two are synced automatically on every
commit and pull (or run `python project_paths.py --sync-readme`).

## Folder structure

- `Data\Raw`: original data, never edited
- `Data\Processed`: data made from Raw
- `Figures`: plots and maps for reports
- `GIS`: ArcGIS / QGIS projects
- `Outputs`: final products
- `Scripts`: Python, R, MATLAB and GIS scripts
- `Writing`: reports, presentations, admin

## Changelog

| Date | Change |
|---|---|
| 2026-12-25 | Project created. |
| 2026-12-25 | README describes the ZotLit Comment Links plugin (1.0.0). |
