"""Daten der Anwesenheitsliste: laden, speichern, auswerten."""
from __future__ import annotations

import csv
import datetime as dt
import json
import os
from dataclasses import asdict, dataclass, field
from pathlib import Path

ANZAHL_ANMELDUNGEN = 39
EINTRITT_CHF = 10


def daten_ordner() -> Path:
    """Die Teilnehmerdaten liegen bewusst NICHT im (öffentlichen) Repo, sondern in %APPDATA%."""
    basis = os.environ.get("APPDATA") or str(Path.home())
    return Path(basis) / "Alumni-Anwesenheit"


DATEI = daten_ordner() / "anwesenheit.json"


IMPORT_DATEI = Path(__file__).resolve().parent.parent / "teilnehmer.txt"


def namensliste_importieren(event: "Event", pfad: Path = IMPORT_DATEI) -> bool:
    """Liegt teilnehmer.txt (ein Name pro Zeile) neben der App, wird sie einmal übernommen und umbenannt.

    Die Datei ist per .gitignore vom öffentlichen Repo ausgeschlossen."""
    if not pfad.exists():
        return False
    namen = [z.strip() for z in pfad.read_text(encoding="utf-8-sig").splitlines() if z.strip()]
    if not namen:
        return False
    event.namen_uebernehmen(namen)
    event.speichern()
    pfad.replace(pfad.with_name("teilnehmer.importiert.txt"))
    return True


def jetzt() -> str:
    return dt.datetime.now().strftime("%H:%M")


@dataclass
class Person:
    name: str
    bezahlt: bool = False
    da: bool = False
    bezahlt_um: str = ""
    da_um: str = ""
    notiz: str = ""
    spontan: bool = False  # nicht angemeldet, vor Ort dazugekommen


@dataclass
class Event:
    titel: str = "Alumni Event"
    eintritt: int = EINTRITT_CHF
    personen: list[Person] = field(default_factory=list)

    # ------------------------------------------------------------ Auswertung
    @property
    def angemeldet(self) -> int:
        return len(self.personen)

    @property
    def spontane(self) -> int:
        return sum(p.spontan for p in self.personen)

    def spontan_hinzufuegen(self, name: str, da: bool = True) -> Person:
        p = Person(name, spontan=True)
        if da:
            self.setze_da(p, True)
        self.personen.append(p)
        return p

    @property
    def anwesend(self) -> int:
        return sum(p.da for p in self.personen)

    @property
    def bezahlt(self) -> int:
        return sum(p.bezahlt for p in self.personen)

    @property
    def kasse(self) -> int:
        return self.bezahlt * self.eintritt

    @property
    def da_ohne_zahlung(self) -> int:
        return sum(p.da and not p.bezahlt for p in self.personen)

    # ------------------------------------------------------------ Änderungen
    def setze_bezahlt(self, p: Person, wert: bool):
        p.bezahlt = wert
        p.bezahlt_um = jetzt() if wert else ""

    def setze_da(self, p: Person, wert: bool):
        p.da = wert
        p.da_um = jetzt() if wert else ""

    def namen_uebernehmen(self, namen: list[str]):
        """Neue Namensliste übernehmen; Status bleibt bei gleichem Namen (bzw. gleicher Position) erhalten."""
        alt_nach_name = {p.name.strip().lower(): p for p in self.personen}
        neu = []
        for i, name in enumerate(namen):
            p = alt_nach_name.pop(name.strip().lower(), None)
            if p is None and i < len(self.personen) and self.personen[i].name.startswith("Person "):
                # Platzhalter an gleicher Stelle umbenennen, Häkchen behalten
                p = self.personen[i]
                alt_nach_name.pop(p.name.strip().lower(), None)
            if p is None:
                p = Person(name)
            p.name = name
            neu.append(p)
        self.personen = neu

    def zuruecksetzen(self):
        for p in self.personen:
            p.bezahlt = p.da = False
            p.bezahlt_um = p.da_um = ""

    # ------------------------------------------------------------ Dateien
    def speichern(self, pfad: Path = DATEI):
        pfad.parent.mkdir(parents=True, exist_ok=True)
        tmp = pfad.with_suffix(".tmp")
        tmp.write_text(json.dumps(asdict(self), ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.replace(pfad)

    @classmethod
    def laden(cls, pfad: Path = DATEI) -> "Event":
        if pfad.exists():
            d = json.loads(pfad.read_text(encoding="utf-8"))
            return cls(titel=d.get("titel", "Alumni Event"), eintritt=d.get("eintritt", EINTRITT_CHF),
                       personen=[Person(**p) for p in d.get("personen", [])])
        return cls(personen=[Person(f"Person {i}") for i in range(1, ANZAHL_ANMELDUNGEN + 1)])

    def export_csv(self, pfad: Path):
        with open(pfad, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f, delimiter=";")
            w.writerow(["Nr", "Name", "Bezahlt", "Bezahlt um", "Anwesend", "Anwesend um", "Betrag CHF", "Notiz"])
            for i, p in enumerate(self.personen, 1):
                w.writerow([i, p.name + (" (spontan)" if p.spontan else ""), "ja" if p.bezahlt else "nein", p.bezahlt_um, "ja" if p.da else "nein",
                            p.da_um, self.eintritt if p.bezahlt else 0, p.notiz])
            w.writerow([])
            w.writerow(["", "Total", self.bezahlt, "", self.anwesend, "", self.kasse, ""])
