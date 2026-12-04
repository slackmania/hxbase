"""HxBase IDE: teljes erteku szerkeszto + F1 sugo + Ctrl+Space kiegeszites + kodkonyvtar.

Nincs OOP-sallang a nyelvben, az IDE viszont rendes GUI:
  szerkesztes (visszavonas, kereses/csere, ugras), F1 tartalomfuggo sugo,
  Lazarus-szeru parancskiegeszites, mentheto rutinok/kodreszletek/library,
  Futtatas (F9) es exe-build a szerkesztobol.
"""

import json
import os
import queue as _queue
import subprocess
import sys
import threading

from . import help_hu

LIB_NAME = "hxbase_library.json"


def library_path():
    p = os.path.join(os.getcwd(), LIB_NAME)
    try:
        if os.path.exists(p) or os.access(os.getcwd(), os.W_OK):
            return p
    except Exception:
        pass
    return os.path.join(os.path.expanduser("~"), LIB_NAME)


DEFAULT_SNIPPETS = [
    ("FOR ciklus",
     "FOR m_i = 1 TO 10\n  ? STR(m_i)\nNEXT"),
    ("IF-ELSE",
     "IF feltetel\n  ? \"igen\"\nELSE\n  ? \"nem\"\nENDIF"),
    ("DO WHILE tabla",
     "GO TOP\nDO WHILE .NOT. EOF()\n  ? NEV\n  SKIP\nENDDO"),
    ("DO CASE",
     "DO CASE\nCASE m_m = 1\n  DO uj()\nOTHERWISE\n  ? \"?\"\nENDCASE"),
    ("TRY-CATCH",
     "TRY\n  USE adat\nCATCH\n  ? ERROR\nENDTRY"),
    ("FUNCTION sablon",
     "FUNCTION uj(m_a)\n  m_b = m_a * 2\nRETURN m_b"),
    ("MENU sablon",
     'MENU "Uj,Lista,Vege" TO m_m TITLE "Fomenu"\nDO CASE\nCASE m_m = 1\n  DO uj()\nOTHERWISE\n  EXIT\nENDCASE'),
    ("Tabla megnyitas minta",
     "CLOSE ALL\nUSE vevo\nGO TOP\nDO WHILE .NOT. EOF()\n  ? KOD + \" \" + NEV\n  SKIP\nENDDO"),
    ("SUM minta",
     "SELECT tetel\nSUM netto TO m_n FOR szam = m_szam\n? HFMT(m_n)"),
    ("PDF blokk",
     'PDFSTART("ki.pdf")\nPDFCIM("SZAMLA")\nPDFFEJL("Tetelek:")\nPDFSOR("sor1")\nPDFVONAL()\nPDFMENT()'),
    ("CHECKBOX-RADIO-BUTTON",
     '@ 6,10 CHECKBOX m_hir PROMPT "Hirlevel"\n@ 7,10 RADIO m_fiz OPTIONS "KP,Bankkartya" TITLE "Fizetes"\n@ 8,10 BUTTON "Rendben" ACTION kesz()\nREAD'),
    ("Sorszam generalas",
     'm_szam = ujszam("S")'),
]


def load_library(path=None):
    """Kodkonyvtar beolvasasa: {nev: kod}. Hiany eseten alapertelmezett."""
    path = path or library_path()
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict):
            return {str(k): str(v) for k, v in data.items()}
    except Exception:
        pass
    return {n: c for n, c in DEFAULT_SNIPPETS}


def save_library(snippets, path=None):
    path = path or library_path()
    with open(path, "w", encoding="utf-8") as f:
        json.dump(snippets, f, ensure_ascii=False, indent=1)
    return path


def complete_at(text, index="insert"):
    """Prefix a kurzor elott + javaslatok. (Ctrl+Space motorja.)"""
    try:
        line_start = text.index("%s linestart" % index)
        before = text.get(line_start, index)
    except Exception:
        before = ""
    import re as _re
    m = _re.search(r"[A-Za-z_][A-Za-z0-9_]*$", before)
    prefix = m.group(0) if m else ""
    return prefix, help_hu.complete_prefix(prefix)


def help_at(text, index="insert"):
    """Szo a kurzor alatt + sugo."""
    try:
        word = text.get("%s wordstart" % index, "%s wordend" % index)
    except Exception:
        word = ""
    return word.strip(), help_hu.get_help(word)


class HxIDE:
    def __init__(self, path=None):
        import tkinter as tk
        from tkinter import filedialog as _fd
        from tkinter import messagebox as _mb
        from tkinter import simpledialog as _sd
        self._tk = tk
        self._fd, self._mb, self._sd = _fd, _mb, _sd
        self.root = tk.Tk()
        self.root.title("HxBase IDE")
        self.root.geometry("1000x700")
        self.path = path
        self.dirty = False
        self._build_proc = None
        self._log_queue = _queue.Queue()
        self._complete_win = None

        # --- menu ---
        menubar = tk.Menu(self.root)
        self.root.configure(menu=menubar)
        m_f = tk.Menu(menubar, tearoff=False)
        for label, cmd in [("Uj", self.act_new), ("Megnyitas...", self.act_open),
                           ("Mentes", self.act_save), ("Mentes maskent...", self.act_save_as),
                           (None, None), ("Kilepes", self.root.destroy)]:
            if label is None:
                m_f.add_separator()
            else:
                m_f.add_command(label=label, command=cmd)
        menubar.add_cascade(label="Fajl", menu=m_f)
        m_e = tk.Menu(menubar, tearoff=False)
        m_e.add_command(label="Visszavonas", command=self.act_undo)
        m_e.add_command(label="Kivagas", command=lambda: self.editor.event_generate("<<Cut>>"))
        m_e.add_command(label="Masolas", command=lambda: self.editor.event_generate("<<Copy>>"))
        m_e.add_command(label="Beillesztes", command=lambda: self.editor.event_generate("<<Paste>>"))
        m_e.add_separator()
        m_e.add_command(label="Kereses...", command=self.dlg_find)
        m_e.add_command(label="Csere...", command=self.dlg_replace)
        m_e.add_separator()
        m_e.add_command(label="Ugras a szoveg elejere", command=lambda: self.editor.see("1.0") or self.editor.mark_set("insert", "1.0"))
        m_e.add_command(label="Ugras a szoveg vegere", command=lambda: self.editor.see("end") or self.editor.mark_set("insert", "end-1c"))
        menubar.add_cascade(label="Szerkesztes", menu=m_e)
        m_c = tk.Menu(menubar, tearoff=False)
        m_c.add_command(label="Futtatas (F9)", command=self.act_run)
        m_c.add_command(label="Build exe (konzolos)", command=lambda: self.act_build(False))
        m_c.add_command(label="Build exe (ablak nelkuli)", command=lambda: self.act_build(True))
        m_c.add_separator()
        m_c.add_command(label="Parancskiegeszites (Ctrl+Space)", command=self.do_complete)
        m_c.add_command(label="Sugo a kurzornal (F1)", command=self.do_help)
        m_c.add_separator()
        m_c.add_command(label="Kodreszlet beszurasa...", command=self.dlg_snippet_insert)
        m_c.add_command(label="Kijeloles mentese kodreszletkent...", command=self.act_snippet_save)
        menubar.add_cascade(label="Kod", menu=m_c)
        m_h = tk.Menu(menubar, tearoff=False)
        m_h.add_command(label="Parancslista...", command=self.dlg_help_index)
        m_h.add_command(label="Nevjegy", command=lambda: self._mb.showinfo(
            "HxBase IDE", "HxBase IDE - xBase szerkeszto\nF1: sugo, Ctrl+Space: kiegeszites, F9: futtatas"))
        menubar.add_cascade(label="Sugo", menu=m_h)

        # --- eszkosztar ---
        bar = tk.Frame(self.root, bd=1, relief="raised")
        bar.pack(side="top", fill="x")
        for label, cmd in [("Uj", self.act_new), ("Megnyit", self.act_open),
                           ("Ment", self.act_save), ("Futtat (F9)", self.act_run),
                           ("Keres", self.dlg_find), ("Sugo (F1)", self.do_help)]:
            tk.Button(bar, text=label, command=cmd, relief="flat").pack(side="left", padx=2, pady=2)

        # --- szerkeszto + sorszamok ---
        mid = tk.Frame(self.root)
        mid.pack(side="top", fill="both", expand=True)
        self.gutter = tk.Text(mid, width=5, padx=4, takefocus=False, borderwidth=0,
                              background="#f0f0f0", foreground="#666666",
                              state="disabled", wrap="none")
        self.gutter.pack(side="left", fill="y")
        self.editor = tk.Text(mid, undo=True, wrap="none", font=("Consolas", 11),
                              tabs=("2c",), insertbackground="black")
        try:
            self.editor.configure(font=("Courier New", 11))
        except Exception:
            pass
        self.editor.pack(side="left", fill="both", expand=True)
        sy = tk.Scrollbar(mid, orient="vertical",
                          command=lambda *a: (self.editor.yview(*a), self._sync_gutter()))
        sy.pack(side="left", fill="y")
        self.editor.configure(yscrollcommand=lambda f, l: (sy.set(f, l), self._sync_gutter()))
        sx = tk.Scrollbar(self.root, orient="horizontal", command=self.editor.xview)
        sx.pack(side="top", fill="x")
        self.editor.configure(xscrollcommand=sx.set)

        # --- log + statusz ---
        self.log = tk.Text(self.root, height=6, bg="#111111", fg="#d0d0d0",
                           state="disabled", font=("Consolas", 9))
        self.log.pack(side="top", fill="x")
        self.status = tk.Label(self.root, text="", bd=1, relief="sunken", anchor="w")
        self.status.pack(side="bottom", fill="x")

        # --- esemenyek ---
        self.editor.bind("<KeyRelease>", self._on_edit)
        self.editor.bind("<ButtonRelease-1>", self._on_edit)
        self.editor.bind("<Tab>", self._on_tab)
        self.editor.bind("<Shift-Tab>", self._on_shift_tab)
        self.editor.bind("<F1>", lambda e: (self.do_help(), "break")[1])
        self.editor.bind("<F9>", lambda e: (self.act_run(), "break")[1])
        self.editor.bind("<Control-space>", lambda e: (self.do_complete(), "break")[1])
        self.editor.bind("<<Modified>>", self._on_modified)
        self._complete_win = None
        self._complete_open = False

        if path and os.path.exists(path):
            self.load_file(path)
        self._refresh_title()
        self._update_status()
        self._sync_gutter()
        self._log("HxBase IDE kesz. F1: sugo, Ctrl+Space: kiegeszites, F9: futtatas.\n")

    # ---------- fajl ----------
    def _refresh_title(self):
        name = os.path.basename(self.path) if self.path else "nevtelen.prg"
        self.root.title(("HxBase IDE - *%s" % name) if self.dirty else ("HxBase IDE - %s" % name))

    def _on_modified(self, _ev=None):
        try:
            if self.editor.edit_modified():
                self.dirty = True
                self.editor.edit_modified(False)
                self._refresh_title()
        except Exception:
            pass

    def _sync_gutter(self, *_a):
        try:
            n = int(self.editor.index("end-1c").split(".")[0])
            self.gutter.configure(state="normal")
            self.gutter.delete("1.0", "end")
            self.gutter.insert("end", "\n".join(str(i) for i in range(1, n + 1)))
            self.gutter.configure(state="disabled")
            self.gutter.yview_moveto(self.editor.yview()[0])
        except Exception:
            pass

    def _on_edit(self, _ev=None):
        self._update_status()
        self._sync_gutter()

    def _update_status(self):
        try:
            ln, col = self.editor.index("insert").split(".")
            name = os.path.basename(self.path) if self.path else "nevtelen.prg"
            self.status.configure(text="%s  |  Sor: %s  Oszlop: %s" % (name, ln, int(col) + 1))
        except Exception:
            pass

    def _on_tab(self, _ev):
        try:
            self.editor.insert("insert", "  ")
        except Exception:
            pass
        return "break"

    def _on_shift_tab(self, _ev):
        # kijelolt sorok behuzasanak csokkentese
        try:
            if not self.editor.tag_ranges("sel"):
                return "break"
            start = int(self.editor.index("sel.first linestart").split(".")[0])
            end = int(self.editor.index("sel.last lineend").split(".")[0])
            for ln in range(start, end + 1):
                txt = self.editor.get("%d.0" % ln, "%d.2" % ln)
                cut = 2 if txt.startswith("  ") else (1 if txt.startswith((" ", "\t")) else 0)
                if cut:
                    self.editor.delete("%d.0" % ln, "%d.%d" % (ln, cut))
        except Exception:
            pass
        return "break"

    def act_new(self):
        if not self._check_dirty():
            return
        self.editor.delete("1.0", "end")
        self.path = None
        self.dirty = False
        self._refresh_title()
        self._update_status()
        self._sync_gutter()

    def act_open(self, path=None):
        if not self._check_dirty():
            return
        if path is None:
            path = self._fd.askopenfilename(filetypes=[("HxBase program", "*.prg"), ("Minden fajl", "*.*")])
        if path:
            self.load_file(path)

    def load_file(self, path):
        try:
            with open(path, encoding="utf-8") as f:
                self.editor.delete("1.0", "end")
                self.editor.insert("1.0", f.read())
            self.path = path
            self.dirty = False
            self.editor.edit_modified(False)
            self.editor.see("1.0")
            self._refresh_title()
            self._update_status()
            self._sync_gutter()
            self._log("Megnyitva: %s\n" % path)
        except Exception as e:
            self._mb.showerror("Hiba", "Nem nyithato meg:\n%s" % e)

    def act_save(self):
        if not self.path:
            return self.act_save_as()
        try:
            with open(self.path, "w", encoding="utf-8") as f:
                f.write(self.editor.get("1.0", "end-1c"))
            self.dirty = False
            self.editor.edit_modified(False)
            self._refresh_title()
            self._update_status()
            self._log("Mentve: %s\n" % self.path)
            return True
        except Exception as e:
            self._mb.showerror("Hiba", "Nem mentheto:\n%s" % e)
            return False

    def act_save_as(self):
        path = self._fd.asksaveasfilename(defaultextension=".prg",
                                          filetypes=[("HxBase program", "*.prg"), ("Minden fajl", "*.*")])
        if path:
            self.path = path
            return self.act_save()
        return False

    def _check_dirty(self):
        if not self.dirty:
            return True
        import tkinter.messagebox as _m
        r = _m.askyesnocancel("HxBase IDE", "Mentsem a valtozasokat?")
        if r is None:
            return False
        if r:
            return bool(self.act_save())
        return True

    def act_undo(self):
        try:
            self.editor.edit_undo()
        except Exception:
            pass

    # ---------- log ----------
    def _log(self, text):
        try:
            self.log.configure(state="normal")
            self.log.insert("end", text)
            self.log.see("end")
            self.log.configure(state="disabled")
            self.root.update_idletasks()
        except Exception:
            pass

    # ---------- kereses / csere ----------
    def _find_win(self, replace=False):
        import tkinter as tk
        win = tk.Toplevel(self.root)
        win.title("Csere" if replace else "Kereses")
        win.transient(self.root)
        tk.Label(win, text="Keresett:").grid(row=0, column=0, sticky="w", padx=6, pady=4)
        e_find = tk.Entry(win, width=36)
        e_find.grid(row=0, column=1, padx=6, pady=4)
        e_find.focus_set()
        e_rep = None
        if replace:
            tk.Label(win, text="Csere erre:").grid(row=1, column=0, sticky="w", padx=6, pady=4)
            e_rep = tk.Entry(win, width=36)
            e_rep.grid(row=1, column=1, padx=6, pady=4)

        def _find(next_one=True, back=False):
            pat = e_find.get()
            if not pat:
                return
            try:
                start = self.editor.index("insert + 1c" if next_one else "insert")
                if back:
                    # visszafele: az elejetol keresunk az aktualis pozicioig
                    pos = self.editor.search(pat, "1.0", stopindex="insert", nocase=True, backwards=True)
                else:
                    pos = self.editor.search(pat, start, stopindex="end", nocase=True)
                if not pos and not back:
                    pos = self.editor.search(pat, "1.0", stopindex="end", nocase=True)
                if pos:
                    end = "%s+%dc" % (pos, len(pat))
                    self.editor.tag_remove("sel", "1.0", "end")
                    self.editor.tag_add("sel", pos, end)
                    self.editor.mark_set("insert", end if not back else pos)
                    self.editor.see(pos)
                else:
                    self._mb.showinfo("Kereses", "Nincs talalat.")
            except Exception as e:
                self._mb.showerror("Hiba", str(e))

        fr = tk.Frame(win)
        fr.grid(row=2 if replace else 1, column=0, columnspan=2, pady=6)
        tk.Button(fr, text="Kovetkezo", command=lambda: _find(True)).pack(side="left", padx=4)
        if replace:
            def _rep_one():
                try:
                    sel = self.editor.get("sel.first", "sel.last")
                except Exception:
                    sel = ""
                if sel == e_find.get() and sel:
                    self.editor.delete("sel.first", "sel.last")
                    self.editor.insert("insert", e_rep.get())
                _find(True)
            def _rep_all():
                pat, rep = e_find.get(), e_rep.get()
                if not pat:
                    return
                n = 0
                pos = self.editor.search(pat, "1.0", stopindex="end", nocase=True)
                while pos:
                    end = "%s+%dc" % (pos, len(pat))
                    self.editor.delete(pos, end)
                    self.editor.insert(pos, rep)
                    n += 1
                    pos = self.editor.search(pat, "%s+%dc" % (pos, len(rep)), stopindex="end", nocase=True)
                self._mb.showinfo("Csere", "%d csere kesz." % n)
            tk.Button(fr, text="Elozo", command=lambda: _find(False, back=True)).pack(side="left", padx=4)
            tk.Button(fr, text="Csere", command=_rep_one).pack(side="left", padx=4)
            tk.Button(fr, text="Osszes", command=_rep_all).pack(side="left", padx=4)
        else:
            tk.Button(fr, text="Elozo", command=lambda: _find(False, back=True)).pack(side="left", padx=4)
        tk.Button(fr, text="Bezar", command=win.destroy).pack(side="left", padx=4)
        win.bind("<Escape>", lambda e: win.destroy())

    def dlg_find(self):
        self._find_win(replace=False)

    def dlg_replace(self):
        self._find_win(replace=True)

    # ---------- F1 sugo ----------
    def do_help(self):
        word, entry = help_at(self.editor)
        if entry is None:
            self._mb.showinfo("Sugo", "Nincs sugo ehhez: %s" % (word or "?"))
            return
        self.show_help(word.upper(), entry)

    def show_help(self, title, entry):
        import tkinter as tk
        syntax, desc, ex = entry
        win = tk.Toplevel(self.root)
        win.title("Sugo: %s" % title)
        win.transient(self.root)
        txt = tk.Text(win, width=72, height=18, wrap="word", font=("Courier New", 10))
        txt.pack(fill="both", expand=True, padx=8, pady=8)
        txt.insert("end", "%s\n\n%s\n\nSzintaxis:\n  %s\n" % (title, desc, syntax))
        if ex:
            txt.insert("end", "\nPelda:\n  %s\n" % ex.replace("\n", "\n  "))
        txt.configure(state="disabled")
        tk.Button(win, text="Bezar", command=win.destroy).pack(pady=6)
        win.bind("<Escape>", lambda e: win.destroy())

    def dlg_help_index(self):
        import tkinter as tk
        win = tk.Toplevel(self.root)
        win.title("Parancslista")
        win.transient(self.root)
        lb = tk.Listbox(win, width=28, font=("Courier New", 10))
        lb.pack(side="left", fill="y", padx=8, pady=8)
        txt = tk.Text(win, width=52, height=20, wrap="word", font=("Courier New", 10))
        txt.pack(side="left", fill="both", expand=True, padx=8, pady=8)
        names = sorted(help_hu.COMMANDS.keys())

        def _show(_e=None):
            try:
                name = names[lb.curselection()[0]]
            except Exception:
                return
            syntax, desc, ex = help_hu.COMMANDS[name]
            txt.configure(state="normal")
            txt.delete("1.0", "end")
            txt.insert("end", "%s\n\n%s\n\nSzintaxis:\n  %s\n" % (name, desc, syntax))
            if ex:
                txt.insert("end", "\nPelda:\n  %s\n" % ex.replace("\n", "\n  "))
            txt.configure(state="disabled")

        for n in names:
            lb.insert("end", n)
        lb.bind("<<ListboxSelect>>", _show)
        lb.bind("<Double-Button-1>", lambda e: (self._insert_text(names[lb.curselection()[0]] + " "), win.destroy()))
        tk.Button(win, text="Bezar", command=win.destroy).pack(side="bottom", pady=6)
        win.bind("<Escape>", lambda e: win.destroy())

    def _insert_text(self, s):
        try:
            self.editor.insert("insert", s)
            self.editor.focus_set()
        except Exception:
            pass

    # ---------- Ctrl+Space kiegeszites ----------
    def do_complete(self):
        import tkinter as tk
        if self._complete_win is not None:
            try:
                self._complete_win.destroy()
            except Exception:
                pass
            self._complete_win = None
        prefix, words = complete_at(self.editor)
        if not words:
            words = help_hu.completion_words()
        win = tk.Toplevel(self.root)
        self._complete_win = win
        win.title("Kiegeszites")
        win.transient(self.root)
        lb = tk.Listbox(win, width=30, height=min(14, max(4, len(words))), font=("Courier New", 10))
        lb.pack(fill="both", expand=True, padx=6, pady=6)
        for w in words:
            lb.insert("end", w)
        lb.select_set(0)

        def _insert(_e=None):
            try:
                sel = lb.curselection()
                if not sel:
                    return
                word = lb.get(sel[0])
                start = self.editor.index("insert wordstart")
                try:
                    cur = self.editor.get(start, "insert")
                    import re as _re
                    if _re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", cur or ""):
                        self.editor.delete(start, "insert")
                except Exception:
                    pass
                self.editor.insert("insert", word)
            finally:
                self._close_complete()

        def _refilter(_e=None):
            _p, ws = complete_at(self.editor)
            lb.delete(0, "end")
            for w in (ws or help_hu.completion_words()):
                lb.insert("end", w)
            if ws:
                lb.select_set(0)

        lb.bind("<Double-Button-1>", _insert)
        lb.bind("<Return>", _insert)
        lb.bind("<Escape>", lambda e: self._close_complete())
        lb.bind("<Tab>", _insert)
        self.editor.bind_class("HxComplete", "<KeyRelease>",
                              lambda e: _refilter() if self._complete_open else None)
        tags = list(self.editor.bindtags())
        if "HxComplete" not in tags:
            idx = tags.index(str(self.editor)) + 1 if str(self.editor) in tags else 1
            tags.insert(idx, "HxComplete")
            self.editor.bindtags(tuple(tags))
        self._complete_open = True
        try:
            x = self.editor.winfo_rootx() + 40
            y = self.editor.winfo_rooty() + 60
            win.geometry("+%d+%d" % (x, y))
            lb.focus_set()
        except Exception:
            pass

    def _close_complete(self):
        try:
            if self._complete_win is not None:
                self._complete_win.destroy()
        except Exception:
            pass
        self._complete_win = None
        self._complete_open = False
        try:
            tags = list(self.editor.bindtags())
            if "HxComplete" in tags:
                tags.remove("HxComplete")
                self.editor.bindtags(tuple(tags))
        except Exception:
            pass

    # ---------- kodkonyvtar ----------
    def _snippets(self):
        return load_library()

    def dlg_snippet_insert(self):
        import tkinter as tk
        win = tk.Toplevel(self.root)
        win.title("Kodreszlet beszurasa")
        win.transient(self.root)
        snippets = load_library()
        names = sorted(snippets.keys())
        left = tk.Frame(win)
        left.pack(side="left", fill="y", padx=8, pady=8)
        lb = tk.Listbox(left, width=28, font=("Courier New", 10))
        lb.pack(fill="y", expand=True)
        for n in names:
            lb.insert("end", n)
        prev = tk.Text(win, width=56, height=16, wrap="none", font=("Courier New", 10))
        prev.pack(side="left", fill="both", expand=True, padx=8, pady=8)

        def _show(_e=None):
            try:
                name = names[lb.curselection()[0]]
            except Exception:
                return
            prev.configure(state="normal")
            prev.delete("1.0", "end")
            prev.insert("end", snippets[name])
            prev.configure(state="disabled")

        def _insert(_e=None):
            try:
                name = names[lb.curselection()[0]]
            except Exception:
                return
            self._insert_text(snippets[name])
            win.destroy()

        def _delete():
            try:
                name = names[lb.curselection()[0]]
            except Exception:
                return
            if self._mb.askyesno("Torles", "Toroljem: %s?" % name):
                del snippets[name]
                save_library(snippets)
                self._log("Kodreszlet torolve: %s\n" % name)
                win.destroy()
                self.dlg_snippet_insert()

        lb.bind("<<ListboxSelect>>", _show)
        lb.bind("<Double-Button-1>", _insert)
        fr = tk.Frame(win)
        fr.pack(side="bottom", pady=6)
        tk.Button(fr, text="Beszuras", command=_insert).pack(side="left", padx=4)
        tk.Button(fr, text="Torles", command=_delete).pack(side="left", padx=4)
        tk.Button(fr, text="Bezar", command=win.destroy).pack(side="left", padx=4)
        win.bind("<Escape>", lambda e: win.destroy())
        if names:
            lb.select_set(0)
            _show()

    def act_snippet_save(self):
        try:
            sel = self.editor.get("sel.first", "sel.last")
        except Exception:
            sel = ""
        if not sel.strip():
            self._mb.showinfo("Kodreszlet", "Jelolj ki egy reszt a szerkesztoben!")
            return
        name = self._sd.askstring("Kodreszlet mentese", "Reszlet neve:")
        if not name:
            return
        snippets = load_library()
        snippets[name.strip()] = sel
        path = save_library(snippets)
        self._log("Kodreszlet mentve: %s (%s)\n" % (name.strip(), path))

    # ---------- futtatas / build ----------
    def _need_file(self):
        if not self.path:
            if not self.act_save_as():
                return None
        elif self.dirty:
            if not self.act_save():
                return None
        return self.path

    def act_run(self):
        path = self._need_file()
        if not path:
            return
        try:
            proc = subprocess.Popen([sys.executable, "-m", "hxbase", "run", path, "--gui"],
                                    cwd=os.path.dirname(os.path.abspath(path)))
            self._log("Elinditva (PID %s): %s\n" % (proc.pid, path))
        except Exception as e:
            self._mb.showerror("Hiba", "Nem indithato:\n%s" % e)

    def act_build(self, windowed):
        path = self._need_file()
        if not path:
            return
        out = os.path.splitext(path)[0] + ".exe"
        cmd = [sys.executable, "-m", "hxbase", "build", path, "-o", out]
        if windowed:
            cmd.append("--windowed")
        self._log("Build indul: %s\n" % " ".join(cmd))
        th = threading.Thread(target=self._build_thread, args=(cmd,), daemon=True)
        th.start()

    def _build_thread(self, cmd):
        try:
            proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                    text=True, bufsize=1)
            for line in proc.stdout:
                self._log_queue.put(line)
            proc.wait()
            self._log_queue.put("\n[Build vege: %s]\n" % proc.returncode)
        except Exception as e:
            self._log_queue.put("\n[Build hiba: %s]\n" % e)

    def _poll_build(self):
        try:
            while True:
                try:
                    line = self._log_queue.get_nowait()
                except _queue.Empty:
                    break
                self._log(line)
        except Exception:
            pass
        try:
            self.root.after(200, self._poll_build)
        except Exception:
            pass

    def mainloop(self):
        self._poll_build()
        self.root.mainloop()


def main(path=None):
    ide = HxIDE(path)
    ide.mainloop()
