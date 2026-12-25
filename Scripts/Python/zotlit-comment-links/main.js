/* ZotLit Comment Links: [[ autocomplete for the annotation comments of ZotLit.
 * Works in the comment popup of the PDF viewer and in the annotation sidebar.
 * It only reads your notes, and nothing leaves this computer. */
"use strict";

const { Plugin, PluginSettingTab, Setting, Scope, parseFrontMatterAliases } = require("obsidian");
const { EditorView } = require("@codemirror/view");

/* ZotLit labels every comment box with an ID that starts like this */
const EDITOR = '.cm-content[aria-labelledby^="zt-field-editor-label-"]';
const MAX_ROWS = 8;
const DEFAULTS = { exclude: "5. Calendar, templates, Private" };

function fold(text) {
	return text.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase()
		.replaceAll("ø", "o").replaceAll("æ", "ae");
}

class CommentLinks extends Plugin {
	async onload() {
		this.settings = Object.assign({}, DEFAULTS, await this.loadData());
		this.popup = null; // { view, box, query, rows, elements, active, scope }
		this.entries = null;
		this.addSettingTab(new CommentLinksSettings(this.app, this));

		// Build the list again after a note is added, renamed, removed or changed
		const forget = () => { this.entries = null; };
		this.registerEvent(this.app.vault.on("create", forget));
		this.registerEvent(this.app.vault.on("rename", forget));
		this.registerEvent(this.app.vault.on("delete", forget));
		this.registerEvent(this.app.metadataCache.on("changed", forget));

		this.app.workspace.onLayoutReady(() => {
			this.watch(window);
			this.app.workspace.iterateAllLeaves((leaf) => this.watch(leaf.view.containerEl.win));
		});
		this.registerEvent(this.app.workspace.on("window-open", (_leaf, win) => this.watch(win)));
	}

	onunload() {
		this.close();
	}

	watch(win) {
		this.watched ??= new WeakSet();
		if (!win || this.watched.has(win)) return;
		this.watched.add(win);
		const later = (event) => {
			const content = event.target?.closest?.(EDITOR);
			// After the comment box has taken in the change
			if (content) win.setTimeout(() => this.update(content), 0);
		};
		this.registerDomEvent(win, "input", later, true);
		this.registerDomEvent(win, "keyup", (event) => { if (this.popup) later(event); }, true);
		this.registerDomEvent(win, "focusout", (event) => {
			if (this.popup?.view.dom.contains(event.target)) this.close();
		}, true);
		this.registerDomEvent(win, "resize", () => this.close());
		this.registerDomEvent(win, "scroll", (event) => {
			const { view, box } = this.popup ?? {};
			if (view && !view.dom.contains(event.target) && !box.contains(event.target)) this.close();
		}, true);
		for (const type of ["pointerdown", "pointerup", "mousedown", "mouseup", "click"]) {
			this.registerDomEvent(win, type, (event) => this.press(event), true);
		}
	}

	/* A press on the list must not reach ZotLit, or it closes the comment */
	press(event) {
		if (!this.popup) return;
		const { box, elements, rows, view } = this.popup;
		if (box.contains(event.target)) {
			event.preventDefault();
			event.stopImmediatePropagation();
			if (event.type === "click") {
				const i = elements.findIndex((element) => element.contains(event.target));
				if (i >= 0) this.insert(rows[i]);
			}
		}
		else if (event.type === "pointerdown" && !view.dom.contains(event.target)) {
			this.close();
		}
	}

	/* ---------- Notes ---------- */

	buildEntries() {
		const { vault, metadataCache } = this.app;
		const excluded = this.settings.exclude.split(",")
			.map((name) => name.trim().replace(/^\/+|\/+$/g, "").toLowerCase()).filter(Boolean);
		const entries = [];
		for (const file of vault.getMarkdownFiles()) {
			const path = file.path.toLowerCase();
			if (excluded.some((folder) => path.startsWith(folder + "/"))) continue;
			// Obsidian's own shortest link: with the folder only when two notes share a name
			const target = metadataCache.fileToLinktext(file, "", true);
			const name = file.basename;
			const folder = file.parent && !file.parent.isRoot() ? file.parent.path : "";
			entries.push({
				label: name, detail: folder, key: fold(name),
				text: target === name ? name : `${target}|${name}`,
			});
			const frontmatter = metadataCache.getFileCache(file)?.frontmatter;
			for (const alias of (frontmatter && parseFrontMatterAliases(frontmatter)) || []) {
				if (!alias || /[\[\]|]/.test(alias) || fold(alias) === fold(name)) continue;
				entries.push({ label: alias, detail: `→ ${name}`, key: fold(alias), text: `${target}|${alias}` });
			}
		}
		return entries;
	}

	search(query) {
		this.entries ??= this.buildEntries();
		const needle = fold(query.trim());
		const words = needle.split(/\s+/).filter(Boolean);
		const scored = [];
		for (const entry of this.entries) {
			const { key } = entry;
			let score;
			if (key === needle) score = 0;
			else if (key.startsWith(needle)) score = 1;
			else if (key.includes(" " + needle)) score = 2;
			else if (key.includes(needle)) score = 3;
			else if (words.every((word) => key.includes(word))) score = 4;
			else continue;
			scored.push({ entry, score });
		}
		scored.sort((a, b) => a.score - b.score
			|| a.entry.key.length - b.entry.key.length
			|| a.entry.key.localeCompare(b.entry.key));
		const rows = scored.slice(0, MAX_ROWS).map(({ entry }) => entry);
		if (needle && scored[0]?.score !== 0) {
			rows.push({ label: query.trim(), detail: "new note, not in the vault yet", text: query.trim() });
		}
		return rows;
	}

	/* ---------- List ---------- */

	update(content) {
		const view = EditorView.findFromDOM(content);
		const { main } = view?.state.selection ?? {};
		if (!view || !content.isConnected || view.state.readOnly || !main.empty) {
			this.close();
			return;
		}
		const line = view.state.doc.lineAt(main.head);
		const before = line.text.slice(0, main.head - line.from);
		// After | or # the rest is typed by hand
		const query = /\[\[([^\[\]|#]*)$/.exec(before)?.[1];
		if (query === undefined) {
			this.close();
			this.dismissed = null;
		}
		else if (this.popup?.view !== view || this.popup.query !== query) {
			this.show(view, query);
		}
	}

	show(view, query) {
		// Esc keeps the list closed until the [[ is gone or finished
		if (this.dismissed?.view === view && this.dismissed.from === view.state.selection.main.head - query.length) return;
		this.close();
		const rows = this.search(query);
		if (!rows.length) return;

		const doc = view.dom.ownerDocument;
		const box = doc.body.createDiv({ cls: "suggestion-container zotlit-comment-links", attr: { role: "listbox" } });
		box.setCssStyles({ position: "fixed", width: "300px", zIndex: "var(--layer-tooltip)" });
		const list = box.createDiv({ cls: "suggestion" });
		const elements = rows.map((row) => {
			const element = list.createDiv({ cls: "suggestion-item mod-complex", attr: { role: "option" } });
			const content = element.createDiv({ cls: "suggestion-content" });
			content.createDiv({ cls: "suggestion-title", text: row.label });
			if (row.detail) content.createDiv({ cls: "suggestion-note", text: row.detail });
			element.addEventListener("mousemove", () => this.highlight(elements.indexOf(element)));
			return element;
		});

		const scope = new Scope(this.app.scope);
		const step = (by) => () => {
			this.highlight((this.popup.active + by + rows.length) % rows.length);
			return false;
		};
		const choose = (event) => {
			if (event.isComposing) return true;
			this.insert(rows[this.popup.active]);
			return false;
		};
		scope.register([], "ArrowDown", step(1));
		scope.register([], "ArrowUp", step(-1));
		scope.register([], "Enter", choose);
		scope.register([], "Tab", choose);
		scope.register([], "Escape", () => {
			this.dismissed = { view, from: view.state.selection.main.head - this.popup.query.length };
			this.close();
			return false;
		});
		this.app.keymap.pushScope(scope);

		// Obsidian's own sign for "a menu is open here", which keeps the comment popup open
		const holder = view.dom.closest(".hover-popover");
		const held = !!holder && !holder.hasClass("has-active-menu");
		if (held) holder.addClass("has-active-menu");

		this.popup = { view, box, query, rows, elements, active: 0, scope, holder: held ? holder : null };
		this.highlight(0);

		const caret = view.coordsAtPos(view.state.selection.main.head) ?? view.dom.getBoundingClientRect();
		const { width, height } = box.getBoundingClientRect();
		const { innerWidth, innerHeight } = doc.defaultView;
		const below = caret.bottom + 4;
		const top = below + height <= innerHeight ? below : Math.max(4, caret.top - height - 4);
		box.setCssStyles({ top: `${top}px`, left: `${Math.max(8, Math.min(caret.left, innerWidth - width - 8))}px` });
	}

	highlight(active) {
		this.popup.active = active;
		this.popup.elements.forEach((element, i) => {
			element.toggleClass("is-selected", i === active);
			element.setAttribute("aria-selected", String(i === active));
		});
		this.popup.elements[active].scrollIntoView({ block: "nearest" });
	}

	close() {
		if (!this.popup) return;
		const { box, scope, holder } = this.popup;
		this.popup = null;
		this.app.keymap.popScope(scope);
		holder?.removeClass("has-active-menu");
		box.remove();
	}

	insert(row) {
		const { view, query } = this.popup;
		this.close();
		const { head } = view.state.selection.main;
		const from = head - query.length;
		const closed = view.state.sliceDoc(head, head + 2) === "]]";
		const insert = `${row.text}]]`;
		// Counts as typing, so ZotLit saves the comment to Zotero as usual
		view.dispatch({
			changes: { from, to: closed ? head + 2 : head, insert },
			selection: { anchor: from + insert.length },
			userEvent: "input.complete",
		});
		view.focus();
	}
}

class CommentLinksSettings extends PluginSettingTab {
	constructor(app, plugin) {
		super(app, plugin);
		this.plugin = plugin;
	}

	display() {
		this.containerEl.empty();
		new Setting(this.containerEl)
			.setName("Folders to leave out")
			.setDesc("Notes in these folders do not show in the list. Separate the folders with commas.")
			.addText((text) => text.setValue(this.plugin.settings.exclude).onChange(async (value) => {
				this.plugin.settings.exclude = value;
				this.plugin.entries = null;
				await this.plugin.saveData(this.plugin.settings);
			}));
	}
}

module.exports = CommentLinks;
