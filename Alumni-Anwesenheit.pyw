"""Startet die Alumni-Anwesenheitsliste ohne Konsolenfenster (mit pythonw.exe)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from alumni_app.ui import main  # noqa: E402

if __name__ == "__main__":
    main()
