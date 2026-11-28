"""Saisie des menus et démarrage dans l’environnement Python du projet."""

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def use_project_python(script):
    project_python = ROOT / ".venv" / "bin" / "python"
    if sys.prefix == sys.base_prefix and project_python.is_file():
        os.execv(project_python, [str(project_python), script, *sys.argv[1:]])


def choose(prompt, size):
    while True:
        answer = input(prompt).strip()
        if answer.isdecimal() and len(answer) <= len(str(size)):
            number = int(answer)
            if 0 <= number <= size:
                return number
        print(f"Choisis un numéro entre 0 et {size}.")
