"""Duomenų kilmės ir versijų aprašas -> data/sources.json

Paleidimas:  python -m src.provenance   (automatiškai kviečiamas po src.train)

Fiksuoja: duomenų šaltinį ir versiją, atsisiuntimo datą, kiekvieno failo eilučių skaičių ir
SHA-256 kontrolinę sumą (pagal ją galima patikrinti, ar duomenys nepasikeitė), žinių bazės
atnaujinimo datą ir modelio mokymo informaciją.
"""
from __future__ import annotations

import datetime as dt
import glob
import hashlib
import json
import os

from . import knowledge as K

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Keiskite, kai atsisiunčiate naują duomenų versiją
DDINTER_VERSION = "DDInter v1 (atsisiuntimai pagal ATC grupes, 14 failų)"
DDINTER_RETRIEVED = "2026-11-25"
DDINTER_OBTAINED_FROM = ("https://huggingface.co/datasets/amulyakh/drug-interactions-data "
                         "(failai ddinter/ddinter_<ATC>.csv)")


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def count_rows(path: str) -> int:
    import pandas as pd
    return int(len(pd.read_csv(path)))


def file_info(path: str) -> dict:
    return {"file": os.path.relpath(path, ROOT), "rows": count_rows(path), "sha256": sha256(path)}


def build() -> dict:
    raw = sorted(glob.glob(os.path.join(ROOT, "data", "raw", "ddinter", "ddinter_*.csv")))
    proc = [os.path.join(ROOT, "data", "processed", f) for f in ("drugs.csv", "pairs.csv.gz")]
    mdir = os.path.join(ROOT, "models")
    model_info = {}
    meta_path = os.path.join(mdir, "model_meta.json")
    model_path = os.path.join(mdir, "lightgbm_severity.txt.gz")
    if os.path.exists(meta_path) and os.path.exists(model_path):
        with open(meta_path, encoding="utf-8") as f:
            meta = json.load(f)
        trained = meta.get("trained_at") or dt.date.fromtimestamp(
            os.path.getmtime(model_path)).isoformat()
        model_info = {"file": os.path.relpath(model_path, ROOT), "sha256": sha256(model_path),
                      "trained_at": trained, "algorithm": "LightGBM (multiclass)",
                      "trained_on_pairs": meta.get("trained_on_pairs"),
                      "n_features": len(meta.get("features", []))}
    return {
        "generated_at": dt.date.today().isoformat(),
        "ddinter": {
            "version": DDINTER_VERSION,
            "publication": ("Xiong G. ir kt. DDInter: an online drug–drug interaction database. "
                            "Nucleic Acids Research, 2022, 50(D1):D1200–D1207"),
            "original_site": "https://ddinter.scbdd.com",
            "obtained_from": DDINTER_OBTAINED_FROM,
            "retrieved_at": DDINTER_RETRIEVED,
            "newer_version": ("DDInter 2.0 (https://ddinter2.scbdd.com, NAR 2025) – neįtraukta: "
                              "kuriant projektą svetainė nebuvo pasiekiama automatiniam atsisiuntimui. "
                              "Atnaujinimui reikia pakeisti data/raw/ failus, pritaikyti "
                              "src/data_prep.py ir iš naujo paleisti src.train."),
            "raw_files": [file_info(p) for p in raw],
        },
        "processed_files": [file_info(p) for p in proc if os.path.exists(p)],
        "knowledge_base": {
            "file": "src/knowledge.py", "updated_at": K.KB_UPDATED,
            "risk_classes": len(K.RISK_CLASSES), "rules": len(K.RULES) + 1,
            "lt_names": len(K.LT_NAMES), "brands": len(K.BRANDS),
            "generic_aliases": len(K.GENERIC_ALIASES), "curated_pairs": len(K.CURATED_PAIRS),
            "curated_sources": sorted({p["source"] for p in K.CURATED_PAIRS}),
        },
        "model": model_info,
    }


def main() -> None:
    info = build()
    path = os.path.join(ROOT, "data", "sources.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(info, f, ensure_ascii=False, indent=2)
    print(f"Įrašyta: {os.path.relpath(path, ROOT)}")


if __name__ == "__main__":
    main()
