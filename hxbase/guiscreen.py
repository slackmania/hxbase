"""HxBase standard GUI futtato: ugyanaz a nyelv, rendes natív widgetek.

@ sor,oszlop koordinatak maradvanytalanul ervenyesek: SAY = felirat,
GET = beviteli mezo, CHECKBOX = jelolodoboz, RADIO = lenyilo lista,
BUTTON = gomb. A TAB sorrend a letrehozasi sorrend. Nincs konzolracs.
MENU = bal oldali lista, BROWSE = tablazat [+] reszletezovel.

Racsmeretek: 80x25 (eredeti), 130x32 (kiterjesztett), 155x48 (extrem).
"""

from .screen import HeadlessScreen

MODES = {
    "80x25": (80, 25),
    "130x32": (130, 32),
    "155x48": (155, 48),
}


def parse_grid(spec):
    """'130x32' -> (cols, rows). Ismeretlenre 80x25."""
    import re as _re
    m = _re.match(r"^\s*(\d{2,3})\s*[xX]\s*(\d{2,3})\s*$", str(spec or ""))
    if m:
        c = max(40, min(int(m.group(1)), 200))
        r = max(10, min(int(m.group(2)), 60))
        return c, r
    key = str(spec or "").strip()
    return MODES.get(key, MODES["80x25"])


_TK_COLORS = {
    "white": "white", "black": "black", "red": "red",
    "green": "green", "blue": "blue", "yellow": "yellow",
    "gray": "gray", "grey": "gray",
}


def _tkc(name, default):
    return _TK_COLORS.get(str(name or "").lower(), default)


def _walk(w):
    yield w
    for c in w.winfo_children():
        yield from _walk(c)


class GuiScreen(HeadlessScreen):
    """Standard GUI hej: fejlec + bal menu + jobb oldali form-keret."""

    def __init__(self, grid="80x25", title="HxBase GuiClipper"):
        cols, rows = parse_grid(grid)
        super().__init__(rows, cols)
        self.grid_spec = "%dx%d" % (cols, rows)
        import tkinter as tk
        from tkinter import font as tkfont
        self._tk = tk
        self.root = tk.Tk()  # kijelzo nelkul TclError -> hivo fallbackol
        self.root.title("GuiClipper")
        self.root.configure(bg="#d8d8d8")

        # ---- felso sav ----
        hdr = tk.Frame(self.root, bg="#e8e8e8")
        hdr.pack(side="top", fill="x")
        hdr.columnconfigure(0, weight=1)
        hdr.columnconfigure(1, weight=0)
        hdr.columnconfigure(2, weight=1)
        self.title_var = tk.StringVar(self.root, value=title)
        tk.Label(hdr, textvariable=self.title_var, font=("Arial", 12, "bold"),
                bg="#e8e8e8", fg="black").grid(row=0, column=1, pady=(4, 0))
        self.clock_var = tk.StringVar(self.root, value="--:--")
        tk.Label(hdr, textvariable=self.clock_var, font=("Arial", 10),
                bg="#e8e8e8", fg="black").grid(row=0, column=2, sticky="e", padx=10)
        tk.Frame(self.root, height=2, bg="gray").pack(side="top", fill="x")

        # ---- also resz ----
        body = tk.Frame(self.root, bg="#d8d8d8")
        body.pack(side="top", fill="both", expand=True)
        left = tk.Frame(body, bg="#d8d8d8")
        left.pack(side="left", fill="y", padx=(4, 2), pady=4)
        self.menu_title_var = tk.StringVar(self.root, value="Menu")
        tk.Label(left, textvariable=self.menu_title_var, font=("Arial", 9, "bold"),
                 bg="#d8d8d8", fg="black").pack()
        self.menubox = tk.Listbox(left, fg="black", selectbackground="blue",
                                  selectforeground="white", exportselection=False,
                                  font=("Courier New", 10), state="disabled")
        self.menubox.pack(fill="both", expand=True)
        self.content = tk.Frame(body, bg="#d8d8d8")
        self.content.pack(side="right", fill="both", expand=True, padx=(2, 4), pady=4)

        # betumeret a racshoz (standard GUI betutipus, koordinata-aranyos elhelyezes)
        size = 10
        self.font = tkfont.Font(family="Segoe UI", size=size)
        if "Segoe UI" not in self.font.actual("family"):
            self.font = tkfont.Font(family="Arial", size=size)
        while size > 7:
            wpx = self.font.measure("M") * cols + 40
            hpx = self.font.metrics("linespace") * rows + 40
            try:
                sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
            except Exception:
                break
            if wpx <= sw - 60 and hpx <= sh - 160:
                break
            size -= 1
            self.font.configure(size=size)
        self._fw = self.font.measure("M")
        self._fh = self.font.metrics("linespace")

        # ---- jobb oldali keretek ----
        # form: gorgetheto, folyo elrendezesu urlap (nincs abszolut pozicionalas)
        self.form_holder = tk.Frame(self.content, bg="#d8d8d8")
        self.form_holder.pack(side="top", fill="both", expand=True)
        self.form = tk.Canvas(self.form_holder, bg="white", highlightthickness=0)
        xsb = tk.Scrollbar(self.form_holder, orient="horizontal", command=self.form.xview)
        ysb = tk.Scrollbar(self.form_holder, orient="vertical", command=self.form.yview)
        self.form.configure(xscrollcommand=xsb.set, yscrollcommand=ysb.set)
        self.form_inner = tk.Frame(self.form, bg="white")
        self.form.create_window(0, 0, anchor="nw", window=self.form_inner)
        self.form.pack(side="top", fill="both", expand=True)
        xsb.pack(side="bottom", fill="x")
        ysb.pack(side="right", fill="y")
        # naplo-mező (? es LIST kimenetnek)
        self.memo_frame = tk.Frame(self.content, bg="#d8d8d8")
        tk.Label(self.memo_frame, text="Kimenet", font=("Arial", 8),
                 bg="#d8d8d8", fg="black", anchor="w").pack(side="top", fill="x")
        self.memo = tk.Text(self.memo_frame, height=7, wrap="none",
                            font=("Courier New", 9), bg="white", fg="black")
        msy = tk.Scrollbar(self.memo_frame, orient="vertical", command=self.memo.yview)
        self.memo.configure(yscrollcommand=msy.set, state="disabled")
        self.memo.pack(side="left", fill="both", expand=True)
        msy.pack(side="right", fill="y")
        self.memo_frame.pack(side="bottom", fill="x")
        self.readbar = tk.Frame(self.content, bg="#d8d8d8")
        tk.Button(self.readbar, text="OK (Enter)", command=self._read_ok,
                  font=self.font).pack(side="left", padx=6, pady=4)
        tk.Button(self.readbar, text="Megse (Esc)", command=self._read_cancel,
                  font=self.font).pack(side="left", padx=6, pady=4)
        self.msg_frame = tk.Frame(self.content, bg="#f0f0f0", borderwidth=2, relief="groove")
        self.list_frame = tk.Frame(self.content, bg="#f0f0f0", borderwidth=2, relief="groove")
        self.browse_frame = tk.Frame(self.content, bg="#f0f0f0", borderwidth=2, relief="groove")
        self._stack = []
        self._current = None
        self._closed = False
        self._form_widgets = []  # eldobhato widgetek CLEAR-nel
        self._form_entries = []  # GET/CHECKBOX/RADIO/BUTTON definiciok (rebuildhez)
        self._flow_labels = []  # rebuildnel torlendo cimkek
        self._read_state = None
        self._action_fn = None
        self._read_memvars = {}
        self._show("grid")
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        self._center()
        self._tick_clock()

    # ---------- hej-geometria ----------
    def _on_close(self):
        self._closed = True
        try:
            self.root.destroy()
        except Exception:
            pass

    def _center(self):
        try:
            self.root.update_idletasks()
            w, h = self.root.winfo_width(), self.root.winfo_height()
            sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
            self.root.geometry("+%d+%d" % (max(0, (sw - w) // 2), max(0, (sh - h) // 2)))
        except Exception:
            pass

    def _tick_clock(self):
        if self._closed:
            return
        try:
            import time as _t
            self.clock_var.set(_t.strftime("%H:%M"))
            self.root.after(1000, self._tick_clock)
        except Exception:
            pass

    def set_title(self, title):
        super().set_title(title)
        try:
            self.title_var.set(str(title))
        except Exception:
            pass

    def _frames(self):
        return {"grid": self.form_holder, "msg": self.msg_frame,
                "list": self.list_frame, "browse": self.browse_frame}

    def _show(self, name):
        frames = self._frames()
        if self._current is not None:
            try:
                frames[self._current].pack_forget()
            except Exception:
                pass
            self._stack.append(self._current)
        self._current = name
        try:
            frames[name].pack(side="top", fill="both", expand=True)
        except Exception:
            pass

    def _back(self):
        frames = self._frames()
        if self._current is not None:
            try:
                frames[self._current].pack_forget()
            except Exception:
                pass
        self._current = self._stack.pop() if self._stack else "grid"
        try:
            frames[self._current].pack(side="top", fill="both", expand=True)
        except Exception:
            pass

    def _to_grid(self):
        try:
            for f in self._frames().values():
                f.pack_forget()
        except Exception:
            pass
        self._stack = []
        self._current = "grid"
        try:
            self.form_holder.pack(side="top", fill="both", expand=True)
        except Exception:
            pass

    def _clear_frame(self, frame):
        for w in frame.winfo_children():
            try:
                w.destroy()
            except Exception:
                pass

    # ---------- SAY / GET -> folyo nativ form ----------
    def clear(self):
        super().clear()
        for w in self._form_widgets:
            try:
                w.destroy()
            except Exception:
                pass
        self._form_widgets = []
        self.pending_gets = []
        self._form_entries = []
        self._to_grid()
        self._rebuild_form()

    def say(self, row, col, text, color=None):
        super().say(row, col, text, color)
        if self._closed:
            return
        self._rebuild_form()

    def _rebuild_form(self):
        """Folyó form felépítése: SAY-sorok cimkekent, GET-sorok mezo+cimke."""
        if self._closed:
            return
        try:
            for w in self._flow_labels:
                try:
                    w.destroy()
                except Exception:
                    pass
        except Exception:
            pass
        self._flow_labels = []
        try:
            for w in list(self.form_inner.winfo_children()):
                try:
                    w.grid_forget()
                except Exception:
                    pass
            by_row = {}
            for g in self._form_entries:
                by_row.setdefault(int(g.get("row", 0)), []).append(g)
            vrow = 0
            for r in range(self.rows):
                line = "".join(self.buf[r]).rstrip()
                items = sorted(by_row.get(r, []), key=lambda g: int(g.get("col", 0)))
                if not line.strip() and not items:
                    continue
                c = 0
                pos = 0
                for g in items:
                    cc = int(g.get("col", 0))
                    lab = line[pos:cc].strip()
                    if lab:
                        w = self._tk.Label(self.form_inner, text=lab, font=self.font,
                                         bg="white", fg=self._labelfg(r, pos, cc), anchor="w")
                        w.grid(row=vrow, column=c, sticky="w", padx=(0 if c else 6, 4), pady=2)
                        self._flow_labels.append(w)
                        c += 1
                    wdt = g.get("w")
                    if wdt is not None:
                        try:
                            wdt.grid(row=vrow, column=c, sticky="w", padx=2, pady=2)
                        except Exception:
                            pass
                    c += 1
                    pos = cc + self._guess_width(g)
                tail = line[pos:].strip()
                if tail:
                    w = self._tk.Label(self.form_inner, text=tail, font=self.font,
                                       bg="white", fg=self._labelfg(r, pos, len(line)), anchor="w")
                    w.grid(row=vrow, column=c, sticky="w", padx=2, pady=2)
                    self._flow_labels.append(w)
                vrow += 1
            try:
                self.form_inner.update_idletasks()
                self.form.configure(scrollregion=self.form.bbox("all"))
            except Exception:
                pass
        except Exception:
            pass

    def _labelfg(self, r, a, b):
        try:
            row = self.colors[r]
            lo = max(0, a)
            hi = min(len(row), max(a + 1, b))
            for i in range(lo, hi):
                fg = row[i][0]
                if str(fg).lower() not in ("white", "", "nincs"):
                    return _tkc(fg, "black")
        except Exception:
            pass
        return "black"

    @staticmethod
    def _guess_width(g):
        kind = g.get("kind", "get")
        if kind == "get":
            return 20
        if kind == "checkbox":
            return max(6, len(str(g.get("prompt") or g.get("var") or "")))
        if kind == "radio":
            return 30
        return max(8, len(str(g.get("label") or "")) + 4)

    def get(self, row, col, varname, picture=None):
        super().get(row, col, varname, picture)
        if self._closed:
            return
        import tkinter as tk
        sv = tk.StringVar(self.root, value="")
        ent = tk.Entry(self.form_inner, textvariable=sv, font=self.font, width=20,
                       state="disabled", disabledbackground="#eeeeee", disabledforeground="black")
        self._form_widgets.append(ent)
        self._form_entries.append(self.pending_gets[-1])
        self.pending_gets[-1].update({"w": ent, "tkvar": sv})
        self._rebuild_form()

    def checkbox(self, row, col, varname, prompt=""):
        super().checkbox(row, col, varname, prompt)
        if self._closed:
            return
        import tkinter as tk
        bv = tk.BooleanVar(self.root, value=False)
        cb = tk.Checkbutton(self.form_inner, text=str(prompt or varname), variable=bv,
                            font=self.font, bg="white", selectcolor="white",
                            state="disabled")
        self._form_widgets.append(cb)
        self._form_entries.append(self.pending_gets[-1])
        self.pending_gets[-1].update({"w": cb, "tkvar": bv})
        self._rebuild_form()

    def radio(self, row, col, varname, options, title=""):
        # lenyilo lista (Combobox) az opciokkal
        super().radio(row, col, varname, options, title)
        if self._closed:
            return
        import tkinter as tk
        from tkinter import ttk as _ttk
        sv = tk.StringVar(self.root, value="")
        lab = "%s:" % (title or varname)
        f = tk.Frame(self.form_inner, bg="white")
        tk.Label(f, text=lab, font=self.font, bg="white").pack(side="left")
        cbx = _ttk.Combobox(f, textvariable=sv, font=self.font, width=18,
                            state="disabled", values=[str(o) for o in options or []])
        cbx.pack(side="left")
        self._form_widgets.append(f)
        self._form_entries.append(self.pending_gets[-1])
        self.pending_gets[-1].update({"w": f, "tkvar": sv, "box": cbx})
        self._rebuild_form()

    def button(self, row, col, label, action):
        super().button(row, col, label, action)
        if self._closed:
            return
        import tkinter as tk
        act = action

        def _fire(a=act):
            try:
                self._button_fire(a)
            except Exception:
                pass

        btn = tk.Button(self.form_inner, text=str(label), command=_fire, font=self.font,
                          state="disabled")
        self._form_widgets.append(btn)
        self._form_entries.append(self.pending_gets[-1])
        self.pending_gets[-1].update({"w": btn})
        self._rebuild_form()

    def _button_fire(self, action):
        if self._read_state is not None:
            self._flush_entries()
        try:
            if callable(self._action_fn):
                self._action_fn(action)
        except Exception as e:
            try:
                self._read_memvars["ERROR"] = str(e)
            except Exception:
                pass

    # ---------- READ: beviteli fazis ----------
    def read(self, memvars, action_fn=None):
        entries = self.pending_gets
        self.pending_gets = []
        if not entries:
            return
        if self._closed:
            return super().read(memvars, action_fn)
        import tkinter as tk
        focus = [g for g in entries if g.get("kind", "get") in ("get", "checkbox", "radio", "button")]
        snap = dict(memvars)
        self._read_memvars = memvars
        self._action_fn = action_fn
        self._read_state = {"focus": focus, "snap": snap, "done": False,
                            "sig": tk.BooleanVar(self.root, value=False)}
        for g in focus:
            w = g.get("w")
            if w is None:
                continue
            kind = g.get("kind", "get")
            var = g.get("var")
            try:
                if kind == "get":
                    g["tkvar"].set(str(memvars.get(var.upper(), "")))
                    w.configure(state="normal")
                elif kind == "checkbox":
                    g["tkvar"].set(bool(memvars.get(var.upper(), False)))
                    w.configure(state="normal")
                elif kind == "radio":
                    opts = g.get("options") or []
                    try:
                        ch = int(memvars.get(var.upper(), 1) or 1)
                    except Exception:
                        ch = 1
                    ch = max(1, min(ch, len(opts) or 1))
                    g["tkvar"].set(opts[ch - 1] if opts else "")
                    g.get("box").configure(state="readonly")
                elif kind == "button":
                    w.configure(state="normal")
            except Exception:
                pass
        self._to_grid()
        try:
            self.readbar.pack(side="bottom", fill="x")
        except Exception:
            pass
        binds = []
        for g in focus:
            w = g.get("w")
            if w is None:
                continue
            try:
                if g.get("kind") == "button":
                    continue
                b1 = w.bind("<Return>", lambda e: self._read_ok(), add="+")
                b2 = w.bind("<Escape>", lambda e: self._read_cancel(), add="+")
                binds.append((w, b1, b2))
                inner = g.get("box")
                if inner is not None:
                    c1 = inner.bind("<Return>", lambda e: self._read_ok(), add="+")
                    c2 = inner.bind("<Escape>", lambda e: self._read_cancel(), add="+")
                    binds.append((inner, c1, c2))
            except Exception:
                pass
        self._read_state["binds"] = binds
        try:
            first = next(g["w"] for g in focus if g.get("w") is not None)
            first.focus_set()
        except Exception:
            pass
        try:
            self.root.wait_variable(self._read_state["sig"])
        except Exception:
            pass

    def _read_unbind(self):
        st = self._read_state or {}
        for w, b1, b2 in st.get("binds", []):
            for tag, bid in (("<Return>", b1), ("<Escape>", b2)):
                try:
                    w.unbind(tag, bid)
                except Exception:
                    pass

    def _flush_entries(self):
        st = self._read_state
        if not st:
            return
        memvars = self._read_memvars
        for g in st["focus"]:
            var = g.get("var")
            kind = g.get("kind", "get")
            if var is None or "tkvar" not in g:
                continue
            try:
                if kind == "get":
                    val = g["tkvar"].get()
                    val = HeadlessScreen._apply_picture(val, g.get("picture"))
                    memvars[var.upper()] = val
                elif kind == "checkbox":
                    memvars[var.upper()] = bool(g["tkvar"].get())
                elif kind == "radio":
                    opts = g.get("options") or []
                    cur = g["tkvar"].get()
                    memvars[var.upper()] = opts.index(cur) + 1 if cur in opts else 1
            except Exception:
                pass

    def _read_ok(self):
        st = self._read_state
        if not st or st["done"]:
            return
        st["done"] = True
        self._flush_entries()
        self._read_close(save=True)

    def _read_cancel(self):
        st = self._read_state
        if not st or st["done"]:
            return
        st["done"] = True
        memvars = self._read_memvars
        snap = st["snap"]
        for k in [k for k in memvars.keys() if k not in snap]:
            del memvars[k]
        memvars.update(snap)
        self._read_close(save=False)

    def _read_close(self, save):
        st = self._read_state
        self._read_unbind()
        for g in (st or {}).get("focus", []):
            w = g.get("w")
            if w is None:
                continue
            try:
                kind = g.get("kind", "get")
                if kind == "radio" and g.get("box") is not None:
                    g["box"].configure(state="disabled")
                elif kind in ("get", "checkbox", "button"):
                    w.configure(state="disabled")
            except Exception:
                pass
        try:
            self.readbar.pack_forget()
        except Exception:
            pass
        self._read_state = None
        self._action_fn = None
        self._read_memvars = None
        try:
            st["sig"].set(True)
        except Exception:
            pass

    # ---------- MENU: bal oldali lista ----------
    def menu(self, title, options):
        self.menus.append((title, options))
        if self._closed or not options:
            return 1 if options else 0
        import tkinter as tk
        opts = [str(o) for o in options]
        self.menu_title_var.set(str(title or "Menu"))
        try:
            self.menubox.configure(state="normal")
            self.menubox.delete(0, "end")
            for o in opts:
                self.menubox.insert("end", o)
            self.menubox.select_clear(0, "end")
            self.menubox.select_set(0)
            self.menubox.focus_set()
        except Exception:
            pass
        sig = tk.BooleanVar(self.root, value=False)
        choice = {"v": 0}

        def _on_key(ev):
            ks = ev.keysym
            try:
                cur = self.menubox.curselection()
                idx = cur[0] if cur else 0
            except Exception:
                idx = 0
            if ks == "Up":
                idx = (idx - 1) % len(opts)
                self.menubox.select_clear(0, "end")
                self.menubox.select_set(idx)
                self.menubox.see(idx)
            elif ks == "Down":
                idx = (idx + 1) % len(opts)
                self.menubox.select_clear(0, "end")
                self.menubox.select_set(idx)
                self.menubox.see(idx)
            elif ks == "Return":
                choice["v"] = idx + 1
                try:
                    sig.set(True)
                except Exception:
                    pass
            elif ks == "Escape":
                choice["v"] = 0
                try:
                    sig.set(True)
                except Exception:
                    pass
            return "break"

        def _on_dbl(_=None):
            try:
                sel = self.menubox.curselection()
                choice["v"] = (sel[0] + 1) if sel else 0
            except Exception:
                choice["v"] = 0
            try:
                sig.set(True)
            except Exception:
                pass

        h1 = self.menubox.bind("<Key>", _on_key, add="+")
        h2 = self.menubox.bind("<Double-Button-1>", _on_dbl, add="+")
        try:
            self.root.wait_variable(sig)
        except Exception:
            pass
        try:
            self.menubox.unbind("<Key>", h1)
        except Exception:
            pass
        try:
            self.menubox.unbind("<Double-Button-1>", h2)
        except Exception:
            pass
        try:
            self.menubox.configure(state="disabled")
        except Exception:
            pass
        return choice["v"]

    # ---------- MSGBOX / WAIT ----------
    def _show_msg(self, text, title):
        import tkinter as tk
        fr = self.msg_frame
        self._clear_frame(fr)
        tk.Label(fr, text=str(title), font=("Arial", 10, "bold"),
                 bg="#f0f0f0", fg="black").pack(pady=(10, 2))
        body = tk.Label(fr, text="\n".join(str(text).splitlines() or [""]),
                       font=self.font, bg="#f0f0f0", fg="black", justify="left")
        body.pack(padx=16, pady=6)
        sig = tk.BooleanVar(self.root, value=False)

        def _ok(_=None):
            try:
                sig.set(True)
            except Exception:
                pass

        tk.Button(fr, text="OK (Enter)", command=_ok, font=self.font).pack(pady=8)
        self._show("msg")
        binds = []
        for w in (fr, body):
            try:
                binds.append((w, w.bind("<Return>", lambda e: _ok(), add="+"),
                              w.bind("<Escape>", lambda e: _ok(), add="+")))
            except Exception:
                pass
        try:
            body.focus_set()
        except Exception:
            pass
        try:
            self.root.wait_variable(sig)
        except Exception:
            pass
        for w, b1, b2 in binds:
            for tag, bid in (("<Return>", b1), ("<Escape>", b2)):
                try:
                    w.unbind(tag, bid)
                except Exception:
                    pass
        self._back()

    def message(self, text, title=""):
        super().message(text, title)
        if self._closed:
            return
        self._show_msg(text, title or "HxBase")

    def wait(self, msg=""):
        super().wait(msg)
        if self._closed:
            return
        self._show_msg(str(msg or "..."), "Varakozas")

    # ---------- LIST ----------
    def list_lines(self, lines):
        HeadlessScreen.list_lines(self, lines)
        if self._closed:
            return
        import tkinter as tk
        fr = self.list_frame
        self._clear_frame(fr)
        tk.Label(fr, text="Lista", font=("Arial", 10, "bold"),
                 bg="#f0f0f0", fg="black").pack(pady=(6, 2))
        txt = tk.Text(fr, font=self.font, bg="white", fg="black",
                      wrap="none", height=min(24, max(5, len(lines) + 1)))
        txt.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=6)
        sy = tk.Scrollbar(fr, orient="vertical", command=txt.yview)
        sy.pack(side="left", fill="y", pady=6)
        txt.configure(yscrollcommand=sy.set)
        for ln in lines[:2000]:
            txt.insert("end", ln + "\n")
        txt.configure(state="disabled")
        sig = tk.BooleanVar(self.root, value=False)

        def _ok(_=None):
            try:
                sig.set(True)
            except Exception:
                pass

        tk.Button(fr, text="OK", command=_ok, font=self.font).pack(side="left", padx=8)
        self._show("list")
        try:
            self.root.wait_variable(sig)
        except Exception:
            pass
        self._back()

    # ---------- BROWSE ----------
    def browse(self, alias, columns, rows, widths=None):
        super().browse(alias, columns, rows, widths)
        if self._closed:
            return
        import tkinter as tk
        from tkinter import ttk as _ttk
        fr = self.browse_frame
        self._clear_frame(fr)
        tk.Label(fr, text="BROWSE - %s" % alias, font=("Arial", 10, "bold"),
                 bg="#f0f0f0", fg="black").pack(pady=(6, 2))
        inner = tk.Frame(fr, bg="#f0f0f0")
        inner.pack(fill="both", expand=True, padx=10)
        cols = ["c%d" % i for i in range(len(columns))]
        need = sum(min((widths[i] if widths and i < len(widths) else 10), 40) * 8 + 16
                   for i in range(len(columns)))
        try:
            self.content.update_idletasks()
            visible = self.content.winfo_width() or 800
        except Exception:
            visible = 800
        wide = need > visible
        show = list(cols)
        if wide:
            show = show + ["mark"]
        tv = _ttk.Treeview(inner, columns=show, show="headings",
                           height=min(22, max(5, len(rows))))
        for i, c in enumerate(columns):
            wpx = min((widths[i] if widths and i < len(widths) else 10), 40) * 8 + 16
            tv.heading("c%d" % i, text=str(c))
            tv.column("c%d" % i, width=wpx, anchor="w", stretch=False)
        if wide:
            tv.heading("mark", text="")
            tv.column("mark", width=34, anchor="center", stretch=False)
        for r in rows[:2000]:
            vals = [("" if v is None else str(v)) for v in r]
            if wide:
                vals = vals + ["[+]"]
            tv.insert("", "end", values=vals)
        sy = tk.Scrollbar(inner, orient="vertical", command=tv.yview)
        sx = tk.Scrollbar(inner, orient="horizontal", command=tv.xview)
        tv.configure(yscrollcommand=sy.set, xscrollcommand=sx.set)
        tv.pack(side="top", fill="both", expand=True)
        sx.pack(side="bottom", fill="x")
        sy.pack(side="right", fill="y")

        def _click(ev):
            try:
                col = tv.identify_column(ev.x)
                rid = tv.identify_row(ev.y)
                if not rid or col != "#%d" % (len(show)):
                    return
                vals = tv.item(rid, "values")
                self.row_detail(alias, columns, vals[:len(columns)])
            except Exception:
                pass

        if wide:
            tv.bind("<ButtonRelease-1>", _click)
        sig = tk.BooleanVar(self.root, value=False)

        def _ok(_=None):
            try:
                sig.set(True)
            except Exception:
                pass

        tk.Button(fr, text="Bezar", command=_ok, font=self.font).pack(pady=6)
        self._show("browse")
        try:
            self.root.wait_variable(sig)
        except Exception:
            pass
        self._back()

    def row_detail(self, alias, columns, values):
        """Egy adatsor reszletezo ablaka (a [+] jel nyithatja)."""
        import tkinter as tk
        win = tk.Toplevel(self.root)
        win.title("%s - sor" % alias)
        try:
            win.transient(self.root)
        except Exception:
            pass
        txt = tk.Text(win, font=self.font, bg="white", fg="black",
                      width=60, height=min(20, len(columns) + 4), wrap="word")
        txt.pack(fill="both", expand=True, padx=8, pady=8)
        for c, v in zip(columns, values):
            txt.insert("end", "%s: %s\n" % (c, v))
        txt.configure(state="disabled")
        tk.Button(win, text="Bezar", command=win.destroy, font=self.font).pack(pady=6)
        try:
            self.root.update_idletasks()
            rw, rh = win.winfo_width(), win.winfo_height()
            rx = self.root.winfo_x() + max(0, (self.root.winfo_width() - rw) // 2)
            ry = self.root.winfo_y() + max(0, (self.root.winfo_height() - rh) // 2)
            win.geometry("+%d+%d" % (rx, ry))
        except Exception:
            pass

    # ---------- ACCEPT/INPUT: bekeres a keretben ----------
    def prompt_user(self, text):
        if self._closed:
            return ""
        import tkinter as tk
        mem = {"_V": ""}
        snap = dict(mem)
        fr = self.msg_frame
        self._clear_frame(fr)
        tk.Label(fr, text=str(text or "Add meg:"), font=("Arial", 10, "bold"),
                 bg="#f0f0f0", fg="black").pack(pady=(10, 4))
        sv = tk.StringVar(self.root, value="")
        ent = tk.Entry(fr, textvariable=sv, font=self.font, width=30)
        ent.pack(padx=16, pady=4, fill="x")
        try:
            ent.focus_set()
        except Exception:
            pass
        sig = tk.BooleanVar(self.root, value=False)
        res = {"ok": False}

        def _ok(_=None):
            try:
                mem["_V"] = sv.get()
            except Exception:
                pass
            res["ok"] = True
            try:
                sig.set(True)
            except Exception:
                pass

        def _cancel(_=None):
            try:
                sig.set(True)
            except Exception:
                pass

        btns = tk.Frame(fr, bg="#f0f0f0")
        btns.pack(pady=8)
        tk.Button(btns, text="OK (Enter)", command=_ok, font=self.font).pack(side="left", padx=6)
        tk.Button(btns, text="Megse (Esc)", command=_cancel, font=self.font).pack(side="left", padx=6)
        self._show("msg")
        binds = []
        for w in list(_walk(fr)):
            try:
                binds.append((w, w.bind("<Return>", lambda e: _ok(), add="+"),
                              w.bind("<Escape>", lambda e: _cancel(), add="+")))
            except Exception:
                pass
        try:
            self.root.wait_variable(sig)
        except Exception:
            pass
        for w, b1, b2 in binds:
            for tag, bid in (("<Return>", b1), ("<Escape>", b2)):
                try:
                    w.unbind(tag, bid)
                except Exception:
                    pass
        self._back()
        return mem.get("_V", "") if res["ok"] else ""

    def close(self):
        if self._closed:
            return
        try:
            self.root.mainloop()
        except Exception:
            pass
