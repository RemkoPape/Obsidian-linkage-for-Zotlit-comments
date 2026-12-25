# ZotLit Comment Links

Link to your notes from the comments you write on PDF annotations in
[ZotLit](https://github.com/aidenlx/zotlit). Type `[[` in a comment, pick a note,
and the link is inserted.

![Typing two square brackets in a ZotLit comment suggests a matching note, with its folder below the name](Figures/existing-note.png)

This is an add-on for ZotLit, the plugin by [AidenLx](https://github.com/aidenlx)
that brings your Zotero library, PDFs and annotations into Obsidian. It does nothing
without ZotLit. It is an independent project, not affiliated with ZotLit, Zotero or
Obsidian.

## Features

- Works in the comment popup of ZotLit's PDF reader and in its annotation sidebar.
- Finds notes by name or alias. Case and accents are ignored (`o` also finds `ø`),
  and words can be in any order.
- Adds the folder to the link when two notes share a name.
- Can link to a note that does not exist yet.
- Leaves out folders you choose.

## Requirements

- Obsidian 1.15.1 or newer, on desktop.
- ZotLit 2, installed and connected to Zotero. See
  [Install ZotLit](https://zotlit.com/docs/install-zotlit).
- Zotero 10 or newer, which ZotLit needs to save comments to Zotero.

## Installation

**From Obsidian**, once the plugin is listed in the community directory: go to
**Settings → Community plugins → Browse**, search for "ZotLit Comment Links", then
install and enable it.

**Manually:**

1. Download `main.js` and `manifest.json` from the
   [latest release](https://github.com/RemkoPape/Obsidian-linkage-for-Zotlit-comments/releases/latest).
2. Put both files in `<your vault>/.obsidian/plugins/zotlit-comment-links/`.
3. Restart Obsidian and enable **ZotLit Comment Links** under
   **Settings → Community plugins**.

## Usage

Type `[[` in a ZotLit comment, followed by part of a note's name or alias. The list
shows the 8 best matches.

If no note matches exactly, the last row lets you link to a note that does not exist
yet:

![The list offers a new note that is not in the vault yet](Figures/new-note.png)

| Key | Action |
|---|---|
| `↑` / `↓` | Move through the list |
| `Enter` / `Tab` / click | Insert the link |
| `Esc` | Close the list for this link |

| You pick | Inserted link |
|---|---|
| A note | `[[note]]` |
| An alias | `[[note\|alias]]` |
| A note that shares its name with another | `[[folder/note\|note]]` |
| The "new note" row, shown when nothing matches exactly | `[[what you typed]]` (the note itself is not created) |

The list closes after `|` or `#`, so type display text and headings by hand.

## Settings

**Folders to leave out**: notes in these folders and their subfolders are not
suggested. Give paths from the top of the vault, separated by commas. The default is
`5. Calendar, templates, Private`; change it to fit your vault.

## Privacy

The plugin makes no network requests, collects no data and does not access files
outside your vault. It reads note names and aliases, and inserts the link you pick
into the open comment. ZotLit then saves the comment to Zotero as usual.

## Troubleshooting

**The list does not appear.** Check that ZotLit is enabled and that you are typing in
an annotation comment. If it stopped after a ZotLit update, ZotLit may have changed
its comment box, which this plugin finds by an internal label. Please
[open an issue](https://github.com/RemkoPape/Obsidian-linkage-for-Zotlit-comments/issues)
with your ZotLit version.

For problems with ZotLit itself, see the [ZotLit documentation](https://zotlit.com/docs)
or [forum](https://forum.zotlit.com/).

## Development

There is no build step: the source is
[main.js](Scripts/Python/zotlit-comment-links/main.js), in plain JavaScript.

## Credits

Thanks to AidenLx for [ZotLit](https://zotlit.com), which this plugin builds on. No
ZotLit code is included here.
