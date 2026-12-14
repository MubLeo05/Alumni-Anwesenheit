"""Tkinter-Oberfläche der Alumni-Anwesenheitsliste."""
from __future__ import annotations

import datetime as dt
import tkinter as tk
import tkinter.font as tkfont
from pathlib import Path
from tkinter import filedialog, messagebox, simpledialog

from . import model

APP_NAME = "Alumni Anwesenheit"
APP_ID = "Alumni.Anwesenheit.Desktop"
ASSETS = Path(__file__).resolve().parent.parent / "assets"

S = 1.0


def px(n: float) -> int:
    return int(round(n * S))


C = {
    "bg": "#F3F5F8", "card": "#FFFFFF", "border": "#E1E5EB", "text": "#1A2433", "muted": "#6F6F6F",
    "faint": "#A2A7AE", "row_alt": "#F9FAFC", "head": "#102C57", "head_text": "#E7EEF8", "head_muted": "#93A7C6",
    "accent": "#215CAF", "accent_dark": "#184885", "accent_bg": "#E6EEF8",
    "ok": "#1E8E5A", "ok_bg": "#E3F4EA", "warn": "#D9730D", "warn_bg": "#FFF1E0",
    "off": "#8A9099", "off_bg": "#F0F2F5",
}
F = FS = "Segoe UI"


def init_fonts():
    global F, FS
    fams = set(tkfont.families())
    F = "Segoe UI" if "Segoe UI" in fams else "TkDefaultFont"
    FS = "Segoe UI Semibold" if "Segoe UI Semibold" in fams else F


class Pill(tk.Label):
    """Klickbarer Status-Knopf (an/aus)."""

    def __init__(self, master, on_click, **kw):
        super().__init__(master, cursor="hand2", font=(FS, 10), padx=px(12), pady=px(5), width=13, **kw)
        self.bind("<Button-1>", lambda e: on_click())

    def zeige(self, text, fg, bg):
        self.configure(text=text, fg=fg, bg=bg)


class Zeile:
    def __init__(self, app: "App", person: model.Person):
        self.app, self.p = app, person
        self.frame = tk.Frame(app.liste, bg=C["card"])
        self.nr = tk.Label(self.frame, font=(F, 10), fg=C["faint"], bg=C["card"], width=4, anchor="e")
        self.nr.pack(side="left", padx=(px(8), px(10)), pady=px(5))
        self.name = tk.Label(self.frame, font=(F, 11), fg=C["text"], bg=C["card"], anchor="w")
        self.name.pack(side="left", fill="x", expand=True)
        self.da = Pill(self.frame, self.toggle_da)
        self.da.pack(side="right", padx=(px(6), px(12)))
        self.bez = Pill(self.frame, self.toggle_bezahlt)
        self.bez.pack(side="right")
        for w in (self.frame, self.nr, self.name):
            w.bind("<Double-Button-1>", lambda e: self.umbenennen())
            w.bind("<Button-3>", self.menu)
        self.update()

    def toggle_bezahlt(self):
        self.app.event.setze_bezahlt(self.p, not self.p.bezahlt)
        self.app.geaendert()

    def toggle_da(self):
        self.app.event.setze_da(self.p, not self.p.da)
        self.app.geaendert()

    def umbenennen(self):
        neu = simpledialog.askstring("Name ändern", "Name:", initialvalue=self.p.name, parent=self.app.root)
        if neu and neu.strip():
            self.p.name = neu.strip()
            self.app.geaendert()

    def notiz(self):
        neu = simpledialog.askstring("Notiz", f"Notiz zu {self.p.name}:", initialvalue=self.p.notiz,
                                     parent=self.app.root)
        if neu is not None:
            self.p.notiz = neu.strip()
            self.app.geaendert()

    def entfernen(self):
        if messagebox.askyesno("Entfernen", f"{self.p.name} von der Liste entfernen?", parent=self.app.root):
            self.app.event.personen.remove(self.p)
            self.app.neu_aufbauen()

    def menu(self, e):
        m = tk.Menu(self.app.root, tearoff=0)
        m.add_command(label="Name ändern …", command=self.umbenennen)
        m.add_command(label="Notiz …", command=self.notiz)
        m.add_separator()
        m.add_command(label="Von der Liste entfernen", command=self.entfernen)
        m.tk_popup(e.x_root, e.y_root)

    def update(self, nr: int = 0, alt: bool = False):
        bg = C["row_alt"] if alt else C["card"]
        for w in (self.frame, self.nr, self.name):
            w.configure(bg=bg)
        if nr:
            self.nr.configure(text=f"{nr}")
        txt = self.p.name + ("   · spontan" if self.p.spontan else "") + (f"   · {self.p.notiz}" if self.p.notiz else "")
        self.name.configure(text=txt)
        e = self.app.event.eintritt
        if self.p.bezahlt:
            self.bez.zeige(f"✓  CHF {e} bezahlt", C["ok"], C["ok_bg"])
        elif self.p.da:
            self.bez.zeige(f"CHF {e} offen!", C["warn"], C["warn_bg"])
        else:
            self.bez.zeige(f"CHF {e} offen", C["off"], C["off_bg"])
        if self.p.da:
            self.da.zeige(f"✓  Da  {self.p.da_um}", "#FFFFFF", C["accent"])
        else:
            self.da.zeige("Nicht da", C["off"], C["off_bg"])


class Kachel(tk.Frame):
    def __init__(self, master, titel):
        super().__init__(master, bg=C["card"], highlightthickness=1, highlightbackground=C["border"])
        tk.Label(self, text=titel.upper(), font=(FS, 8), fg=C["muted"], bg=C["card"]).pack(
            anchor="w", padx=px(16), pady=(px(12), 0))
        self.wert = tk.Label(self, font=(FS, 22), fg=C["text"], bg=C["card"])
        self.wert.pack(anchor="w", padx=px(16))
        self.sub = tk.Label(self, font=(F, 9), fg=C["muted"], bg=C["card"])
        self.sub.pack(anchor="w", padx=px(16), pady=(0, px(4)))
        self.bar = tk.Canvas(self, height=px(6), bg=C["card"], highlightthickness=0)
        self.bar.pack(fill="x", padx=px(16), pady=(0, px(12)))

    def setze(self, wert, sub, anteil=None, farbe=None, wert_farbe=None):
        self.wert.configure(text=wert, fg=wert_farbe or C["text"])
        self.sub.configure(text=sub)
        self.bar.delete("all")
        if anteil is not None:
            self.bar.update_idletasks()
            w = max(self.bar.winfo_width(), 1)
            self.bar.create_rectangle(0, 0, w, px(6), fill=C["off_bg"], width=0)
            self.bar.create_rectangle(0, 0, w * anteil, px(6), fill=farbe or C["accent"], width=0)


class App:
    FILTER = [("alle", "Alle"), ("fehlt", "Noch nicht da"), ("offen", "Nicht bezahlt"), ("da", "Anwesend")]

    def __init__(self, root: tk.Tk):
        self.root = root
        self.event = model.Event.laden()
        model.namensliste_importieren(self.event)
        self.filter = "alle"
        self.zeilen: list[Zeile] = []

        root.title(APP_NAME)
        root.configure(bg=C["bg"])
        root.geometry(f"{px(900)}x{px(820)}")
        root.minsize(px(720), px(520))

        self._kopf()
        self._kacheln()
        self._werkzeuge()
        self._liste()
        self.neu_aufbauen()
        root.protocol("WM_DELETE_WINDOW", self.beenden)
        root.bind("<Control-f>", lambda e: self.suche_feld.focus_set())
        root.bind("<Configure>", lambda e: self.root.after_idle(self.statistik) if e.widget is root else None)

    # ------------------------------------------------------------ Aufbau
    def _kopf(self):
        k = tk.Frame(self.root, bg=C["head"])
        k.pack(fill="x")
        links = tk.Frame(k, bg=C["head"])
        links.pack(side="left", padx=px(24), pady=px(16))
        self.titel = tk.Label(links, font=(FS, 20), fg="#FFFFFF", bg=C["head"], cursor="hand2")
        self.titel.pack(anchor="w")
        self.titel.bind("<Button-1>", lambda e: self.titel_aendern())
        self.untertitel = tk.Label(links, font=(F, 10), fg=C["head_muted"], bg=C["head"])
        self.untertitel.pack(anchor="w")
        rechts = tk.Frame(k, bg=C["head"])
        rechts.pack(side="right", padx=px(24))
        for text, cmd in [("+ Person", self.person_hinzufuegen), ("Namen bearbeiten", self.namen_bearbeiten), ("Export CSV", self.export),
                          ("⋯", self.mehr_menu)]:
            b = tk.Label(rechts, text=text, font=(FS, 10), fg=C["head_text"], bg="#1F4A88", padx=px(12),
                         pady=px(6), cursor="hand2")
            b.pack(side="left", padx=(px(6), 0))
            b.bind("<Button-1>", lambda e, c=cmd: c(e) if c == self.mehr_menu else c())
            b.bind("<Enter>", lambda e, b=b: b.configure(bg="#2A5A9E"))
            b.bind("<Leave>", lambda e, b=b: b.configure(bg="#1F4A88"))

    def _kacheln(self):
        f = tk.Frame(self.root, bg=C["bg"])
        f.pack(fill="x", padx=px(24), pady=(px(18), px(8)))
        self.k_da = Kachel(f, "Anwesend")
        self.k_bez = Kachel(f, "Bezahlt")
        self.k_kasse = Kachel(f, "Kasse")
        self.k_offen = Kachel(f, "Da, nicht bezahlt")
        for i, k in enumerate((self.k_da, self.k_bez, self.k_kasse, self.k_offen)):
            k.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else px(10), 0))
            f.columnconfigure(i, weight=1, uniform="k")

    def _werkzeuge(self):
        f = tk.Frame(self.root, bg=C["bg"])
        f.pack(fill="x", padx=px(24), pady=(px(8), px(8)))
        box = tk.Frame(f, bg=C["card"], highlightthickness=1, highlightbackground=C["border"],
                       highlightcolor=C["accent"])
        box.pack(side="left")
        tk.Label(box, text="🔍", font=(F, 10), bg=C["card"], fg=C["muted"]).pack(side="left", padx=(px(8), 0))
        self.suche = tk.StringVar()
        self.suche.trace_add("write", lambda *a: self.filtern())
        self.suche_feld = tk.Entry(box, textvariable=self.suche, font=(F, 11), relief="flat", width=26,
                                   bg=C["card"], fg=C["text"])
        self.suche_feld.pack(side="left", padx=px(6), pady=px(6))
        self.suche_feld.bind("<Escape>", lambda e: self.suche.set(""))
        self.suche_feld.bind("<Return>", self.suche_enter)

        self.filter_knoepfe = {}
        fr = tk.Frame(f, bg=C["bg"])
        fr.pack(side="right")
        for key, text in self.FILTER:
            b = tk.Label(fr, text=text, font=(FS, 10), padx=px(12), pady=px(6), cursor="hand2")
            b.pack(side="left", padx=(px(4), 0))
            b.bind("<Button-1>", lambda e, k=key: self.setze_filter(k))
            self.filter_knoepfe[key] = b
        self.setze_filter("alle")

    def _liste(self):
        rahmen = tk.Frame(self.root, bg=C["card"], highlightthickness=1, highlightbackground=C["border"])
        rahmen.pack(fill="both", expand=True, padx=px(24), pady=(0, px(10)))
        self.canvas = tk.Canvas(rahmen, bg=C["card"], highlightthickness=0)
        sb = tk.Scrollbar(rahmen, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.liste = tk.Frame(self.canvas, bg=C["card"])
        win = self.canvas.create_window(0, 0, window=self.liste, anchor="nw")
        self.liste.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfigure(win, width=e.width))
        self.root.bind_all("<MouseWheel>", lambda e: self.canvas.yview_scroll(int(-e.delta / 120), "units"))
        self.leer = tk.Label(self.liste, text="Keine Treffer", font=(F, 11), fg=C["faint"], bg=C["card"])

        fuss = tk.Frame(self.root, bg=C["bg"])
        fuss.pack(fill="x", padx=px(24), pady=(0, px(12)))
        self.fuss_text = tk.Label(fuss, font=(F, 9), fg=C["muted"], bg=C["bg"])
        self.fuss_text.pack(side="left")
        tk.Label(fuss, text="Enter in der Suche: Treffer als „da“ markieren, oder Unbekannte spontan hinzufügen · Doppelklick = Name ändern",
                 font=(F, 9), fg=C["faint"], bg=C["bg"]).pack(side="right")

    # ------------------------------------------------------------ Anzeige
    def neu_aufbauen(self):
        for z in self.zeilen:
            z.frame.destroy()
        self.zeilen = [Zeile(self, p) for p in self.event.personen]
        self.geaendert()

    def geaendert(self):
        self.event.speichern()
        self.filtern()
        self.statistik()

    def sichtbar(self, p: model.Person) -> bool:
        q = self.suche.get().strip().lower()
        if q and q not in p.name.lower() and q not in p.notiz.lower():
            return False
        return {"alle": True, "fehlt": not p.da, "offen": not p.bezahlt, "da": p.da}[self.filter]

    def filtern(self):
        n = 0
        for i, z in enumerate(self.zeilen, 1):
            z.frame.pack_forget()
        self.leer.pack_forget()
        for i, z in enumerate(self.zeilen, 1):
            if self.sichtbar(z.p):
                z.update(i, alt=n % 2 == 1)
                z.frame.pack(fill="x")
                n += 1
        if n == 0:
            self.leer.pack(pady=px(30))
        self.canvas.yview_moveto(0) if self.suche.get() else None
        self.sichtbar_anzahl = n

    def statistik(self):
        e = self.event
        n = max(e.angemeldet, 1)
        self.titel.configure(text=e.titel)
        spontan = f" + {e.spontane} spontan" if e.spontane else ""
        self.untertitel.configure(text=f"{e.angemeldet - e.spontane} Anmeldungen{spontan} · Eintritt CHF {e.eintritt} · "
                                       f"{dt.date.today().strftime('%d.%m.%Y')}")
        self.k_da.setze(f"{e.anwesend} / {e.angemeldet}", f"{e.angemeldet - e.anwesend} fehlen noch",
                        e.anwesend / n, C["accent"])
        self.k_bez.setze(f"{e.bezahlt} / {e.angemeldet}", f"{e.angemeldet - e.bezahlt} noch offen",
                         e.bezahlt / n, C["ok"])
        self.k_kasse.setze(f"CHF {e.kasse}", f"von CHF {e.angemeldet * e.eintritt} möglich",
                           e.kasse / max(e.angemeldet * e.eintritt, 1), C["ok"])
        self.k_offen.setze(str(e.da_ohne_zahlung), "Personen vor Ort ohne Zahlung" if e.da_ohne_zahlung
                           else "alles in Ordnung", None,
                           wert_farbe=C["warn"] if e.da_ohne_zahlung else C["ok"])
        self.fuss_text.configure(text=f"Automatisch gespeichert · {model.DATEI}")

    def setze_filter(self, key):
        self.filter = key
        for k, b in self.filter_knoepfe.items():
            if k == key:
                b.configure(bg=C["accent"], fg="#FFFFFF")
            else:
                b.configure(bg=C["card"], fg=C["text"])
        if self.zeilen:
            self.filtern()

    def suche_enter(self, _e):
        treffer = [z for z in self.zeilen if self.sichtbar(z.p)]
        exakt = [z for z in treffer if z.p.name.lower() == self.suche.get().strip().lower()]
        treffer = exakt if len(exakt) == 1 else treffer
        if not treffer and self.suche.get().strip():
            self.person_hinzufuegen(self.suche.get().strip())
            return
        if len(treffer) == 1 and not treffer[0].p.da:
            treffer[0].toggle_da()
            self.suche.set("")
        elif len(treffer) == 1:
            self.suche.set("")

    # ------------------------------------------------------------ Aktionen
    def titel_aendern(self):
        neu = simpledialog.askstring("Eventname", "Name des Events:", initialvalue=self.event.titel,
                                     parent=self.root)
        if neu and neu.strip():
            self.event.titel = neu.strip()
            self.geaendert()

    def eintritt_aendern(self):
        neu = simpledialog.askinteger("Eintritt", "Eintritt pro Person (CHF):", initialvalue=self.event.eintritt,
                                      minvalue=0, parent=self.root)
        if neu is not None:
            self.event.eintritt = neu
            self.geaendert()

    def person_hinzufuegen(self, name: str = ""):
        """Spontanen Gast (nicht angemeldet) hinzufügen; wird direkt als „da“ markiert."""
        name = simpledialog.askstring("Spontane Person hinzufügen",
                                      "Name der Person (wird direkt als „da“ markiert):",
                                      initialvalue=name, parent=self.root)
        if not name or not name.strip():
            return
        name = name.strip()
        if any(p.name.lower() == name.lower() for p in self.event.personen) and not messagebox.askyesno(
                "Schon auf der Liste", f"„{name}“ steht schon auf der Liste.\nTrotzdem nochmals hinzufügen?",
                parent=self.root):
            return
        self.event.spontan_hinzufuegen(name)
        self.suche.set("")
        self.setze_filter("alle")
        self.neu_aufbauen()
        self.root.after(50, lambda: self.canvas.yview_moveto(1.0))

    def namen_bearbeiten(self):
        d = tk.Toplevel(self.root)
        d.title("Namen bearbeiten")
        d.configure(bg=C["bg"])
        d.transient(self.root)
        d.grab_set()
        tk.Label(d, text="Ein Name pro Zeile. Du kannst eine Liste direkt aus Excel, WhatsApp oder einer Mail "
                         "einfügen.\nHäkchen (bezahlt/da) bleiben bei gleichen Namen erhalten.",
                 font=(F, 10), fg=C["muted"], bg=C["bg"], justify="left").pack(anchor="w", padx=px(16),
                                                                                  pady=(px(14), px(8)))
        t = tk.Text(d, font=(F, 11), width=48, height=24, relief="flat", highlightthickness=1,
                    highlightbackground=C["border"], undo=True)
        t.pack(fill="both", expand=True, padx=px(16))
        t.insert("1.0", "\n".join(p.name for p in self.event.personen))
        info = tk.Label(d, font=(F, 9), fg=C["muted"], bg=C["bg"])
        info.pack(anchor="w", padx=px(16), pady=px(4))

        def namen():
            return [z.strip().strip("\t;,") for z in t.get("1.0", "end").splitlines() if z.strip()]

        def zaehlen(_e=None):
            info.configure(text=f"{len(namen())} Namen")
        t.bind("<KeyRelease>", zaehlen)
        zaehlen()

        def ok():
            liste = namen()
            if not liste:
                return
            self.event.namen_uebernehmen(liste)
            d.destroy()
            self.neu_aufbauen()

        knoepfe = tk.Frame(d, bg=C["bg"])
        knoepfe.pack(fill="x", padx=px(16), pady=(0, px(14)))
        tk.Button(knoepfe, text="Übernehmen", command=ok, font=(FS, 10), bg=C["accent"], fg="#FFFFFF",
                  relief="flat", padx=px(14), pady=px(4), cursor="hand2").pack(side="right")
        tk.Button(knoepfe, text="Abbrechen", command=d.destroy, font=(F, 10), relief="flat", padx=px(14),
                  pady=px(4), cursor="hand2").pack(side="right", padx=px(8))
        t.focus_set()

    def export(self):
        name = f"Anwesenheit {self.event.titel} {dt.date.today():%Y-%m-%d}.csv"
        pfad = filedialog.asksaveasfilename(parent=self.root, defaultextension=".csv", initialfile=name,
                                            initialdir=str(Path.home() / "Desktop"),
                                            filetypes=[("CSV (Excel)", "*.csv")])
        if pfad:
            self.event.export_csv(Path(pfad))
            messagebox.showinfo("Export", f"Gespeichert:\n{pfad}", parent=self.root)

    def zuruecksetzen(self):
        if messagebox.askyesno("Zurücksetzen", "Alle Häkchen (bezahlt und da) entfernen?\nDie Namen bleiben.",
                               parent=self.root):
            self.event.zuruecksetzen()
            self.geaendert()

    def mehr_menu(self, e):
        m = tk.Menu(self.root, tearoff=0)
        m.add_command(label="Spontane Person hinzufügen …", command=self.person_hinzufuegen)
        m.add_command(label="Eventname ändern …", command=self.titel_aendern)
        m.add_command(label="Eintritt ändern …", command=self.eintritt_aendern)
        m.add_separator()
        m.add_command(label="Alle Häkchen zurücksetzen …", command=self.zuruecksetzen)
        m.tk_popup(e.x_root, e.y_root)

    def beenden(self):
        self.event.speichern()
        self.root.destroy()


def main():
    try:
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(APP_ID)
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass
    global S
    root = tk.Tk()
    S = root.winfo_fpixels("1i") / 96
    init_fonts()
    try:
        root.iconbitmap(default=str(ASSETS / "alumni.ico"))
    except Exception:
        pass
    App(root)
    root.mainloop()
