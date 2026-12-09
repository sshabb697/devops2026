"""Regenerate every course diagram.

    python images/tools/build_diagrams.py

Writes SVG files into images/<module>/ . Edit the d0x_*.py files to change a diagram.
"""
import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = os.path.dirname(HERE)

MODULES = ["d01_intro_fundamentals", "d02_identity", "d03_storage", "d04_compute",
           "d05_networking", "d06_monitor_playbook"]


def main():
    count = 0
    for m in MODULES:
        try:
            mod = importlib.import_module(m)
        except ModuleNotFoundError:
            continue
        for d in mod.build():
            print("wrote", os.path.relpath(d.save(OUT), OUT))
            count += 1
    print(count, "diagrams")


if __name__ == "__main__":
    main()
