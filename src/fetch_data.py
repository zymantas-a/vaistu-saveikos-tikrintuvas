"""Atsisiunčia naujausius DDInter failus ir patikrina, ar jie pasikeitė.

Paleidimas:  python -m src.fetch_data           (tik patikrina, nieko nekeičia)
             python -m src.fetch_data --apply   (pasikeitusius failus įrašo į data/raw/ddinter)

Palygina kiekvieno failo SHA-256 sumą su data/sources.json. Rezultatą išspausdina ir, jei
veikia GitHub Actions, įrašo į GITHUB_OUTPUT (changed=true/false), kad kiti žingsniai
žinotų, ar reikia iš naujo mokyti modelį.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys
import tempfile
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(ROOT, "data", "raw", "ddinter")
SOURCES = os.path.join(ROOT, "data", "sources.json")
REPO = "amulyakh/drug-interactions-data"
TREE_URL = f"https://huggingface.co/api/datasets/{REPO}/tree/main/ddinter"
FILE_URL = f"https://huggingface.co/datasets/{REPO}/resolve/main/" + "{path}"
TIMEOUT = 120


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def remote_files() -> list[str]:
    with urllib.request.urlopen(TREE_URL, timeout=TIMEOUT) as r:
        items = json.load(r)
    return sorted(i["path"] for i in items
                  if i.get("type") == "file" and os.path.basename(i["path"]).startswith("ddinter_")
                  and i["path"].endswith(".csv"))


def known_hashes() -> dict[str, str]:
    if not os.path.exists(SOURCES):
        return {}
    with open(SOURCES, encoding="utf-8") as f:
        src = json.load(f)
    return {os.path.basename(x["file"]): x["sha256"] for x in src["ddinter"]["raw_files"]}


def set_output(key: str, value: str) -> None:
    out = os.environ.get("GITHUB_OUTPUT")
    if out:
        with open(out, "a", encoding="utf-8") as f:
            f.write(f"{key}={value}\n")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true", help="įrašyti pasikeitusius failus")
    args = ap.parse_args()

    known = known_hashes()
    try:
        files = remote_files()
    except Exception as e:  # tinklo klaida – nieko nekeičiame
        print(f"Nepavyko gauti failų sąrašo: {e}")
        set_output("changed", "false")
        return 1
    if not files:
        print("Šaltinyje nerasta DDInter failų – nieko nekeičiama.")
        set_output("changed", "false")
        return 1

    tmp = tempfile.mkdtemp(prefix="ddinter_")
    changes = []
    try:
        for path in files:
            name = os.path.basename(path)
            dest = os.path.join(tmp, name)
            with urllib.request.urlopen(FILE_URL.format(path=path), timeout=TIMEOUT) as r, \
                    open(dest, "wb") as f:
                shutil.copyfileobj(r, f)
            new_hash = sha256(dest)
            if name not in known:
                changes.append((name, "naujas failas"))
            elif known[name] != new_hash:
                changes.append((name, "pasikeitė turinys"))
        removed = sorted(set(known) - {os.path.basename(p) for p in files})
        changes += [(n, "dingo iš šaltinio") for n in removed]

        if not changes:
            print(f"Patikrinta {len(files)} failų – pakeitimų nėra.")
            set_output("changed", "false")
            return 0

        print("Rasti pakeitimai:")
        for n, why in changes:
            print(f"  - {n}: {why}")
        if args.apply:
            os.makedirs(RAW_DIR, exist_ok=True)
            for path in files:
                name = os.path.basename(path)
                shutil.copy2(os.path.join(tmp, name), os.path.join(RAW_DIR, name))
            print(f"Nauji failai įrašyti į {os.path.relpath(RAW_DIR, ROOT)}")
        set_output("changed", "true")
        return 0
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
