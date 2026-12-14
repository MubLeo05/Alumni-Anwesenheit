# Alumni Anwesenheit

Kleine Desktop-App (Python/Tkinter, keine Zusatzpakete) für den Eingang am Alumni-Event:
39 Anmeldungen, CHF 10 Eintritt. Pro Person wird festgehalten, **wer bezahlt hat** und **wer gekommen ist**.

## Funktionen

- Übersicht: Anwesend x/39, Bezahlt x/39, Kasse in CHF, „da, aber nicht bezahlt“
- Pro Person zwei Knöpfe: *CHF 10 bezahlt* und *Da* (mit Uhrzeit), nochmals klicken = rückgängig
- Suche (Ctrl+F); Enter markiert den einzigen Treffer als „da“
- Filter: Alle / Noch nicht da / Nicht bezahlt / Anwesend
- „Namen bearbeiten“: Anmeldeliste aus Excel/WhatsApp/Mail einfügen (ein Name pro Zeile)
- Export als CSV (öffnet sich in Excel)
- Eventname und Eintritt anpassbar (Menü ⋯)

## Start

```
pythonw Alumni-Anwesenheit.pyw
```

Die Teilnehmerdaten werden automatisch in `%APPDATA%\Alumni-Anwesenheit\anwesenheit.json` gespeichert
und landen bewusst **nicht** in diesem öffentlichen Repo.

Icon neu erzeugen: `python tools/make_icon.py`
