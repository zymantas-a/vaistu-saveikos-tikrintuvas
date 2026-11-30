"""Kokybės vartai: ar naujai apmokytas modelis nėra prastesnis už ankstesnįjį.

Paleidimas:
  python -m src.quality_gate --old senos_metrikos.json --new reports/metrics.json --summary ataskaita.md

Sąlygos (visos turi būti įvykdytos):
  * macro F1 >= MIN_F1_MACRO (metodinių nurodymų riba 0,70 + atsarga)
  * accuracy >= MIN_ACCURACY
  * macro F1 nukrito ne daugiau kaip MAX_F1_DROP, palyginti su ankstesniu modeliu
  * Brier balas pablogėjo ne daugiau kaip MAX_BRIER_RISE

Grąžina 0, jei modelis tinkamas, 1 – jei ne. Santrauka įrašoma Markdown formatu
(naudojama Pull Request aprašymui).
"""
from __future__ import annotations

import argparse
import json
import sys

MIN_F1_MACRO = 0.75
MIN_ACCURACY = 0.80
MAX_F1_DROP = 0.02
MAX_BRIER_RISE = 0.02


def key_metrics(m: dict) -> dict:
    best = m["experiment_random_split"][m["best_model"]]
    cold = m["experiment_cold_drugs"][m["best_model_cold"]]
    cal = m.get("calibration", {}).get("lightgbm", {})
    return {
        "Porų su žinomu sunkumu": m["dataset"]["labeled"],
        "Accuracy": best["accuracy"],
        "F1 (macro)": best["f1_macro"],
        "F1 (weighted)": best["f1_weighted"],
        "F1 (macro), nauji vaistai": cold["f1_macro"],
        "Brier balas": cal.get("brier"),
    }


def evaluate(old: dict | None, new: dict) -> tuple[bool, list[str]]:
    n = key_metrics(new)
    checks = [
        (n["F1 (macro)"] >= MIN_F1_MACRO, f"macro F1 ≥ {MIN_F1_MACRO} (yra {n['F1 (macro)']:.3f})"),
        (n["Accuracy"] >= MIN_ACCURACY, f"accuracy ≥ {MIN_ACCURACY} (yra {n['Accuracy']:.3f})"),
    ]
    if old:
        o = key_metrics(old)
        drop = o["F1 (macro)"] - n["F1 (macro)"]
        checks.append((drop <= MAX_F1_DROP,
                       f"macro F1 nukrito ne daugiau kaip {MAX_F1_DROP} (pokytis {-drop:+.3f})"))
        if o["Brier balas"] is not None and n["Brier balas"] is not None:
            rise = n["Brier balas"] - o["Brier balas"]
            checks.append((rise <= MAX_BRIER_RISE,
                           f"Brier balas pablogėjo ne daugiau kaip {MAX_BRIER_RISE} (pokytis {rise:+.3f})"))
    lines = [("✅ " if ok else "❌ ") + text for ok, text in checks]
    return all(ok for ok, _ in checks), lines


def summary_md(old: dict | None, new: dict, passed: bool, lines: list[str],
               reason: str) -> str:
    n = key_metrics(new)
    o = key_metrics(old) if old else {}
    fmt = lambda v: "–" if v is None else (f"{v:,}".replace(",", " ") if isinstance(v, int) else f"{v:.3f}")
    rows = ["| Rodiklis | Ankstesnis modelis | Naujas modelis |", "|---|---|---|"]
    rows += [f"| {k} | {fmt(o.get(k))} | {fmt(v)} |" for k, v in n.items()]
    verdict = ("**Kokybės vartai praeiti** – modelį galima peržiūrėti ir patvirtinti."
               if passed else "**Kokybės vartai NEPRAEITI** – modelio nepriimti.")
    return "\n".join([
        "## Automatinis duomenų atnaujinimas", "",
        reason, "",
        verdict, "", *[f"- {l}" for l in lines], "", *rows, "",
        "**Prieš patvirtinant:** peržiūrėkite metrikas ir išbandykite kelis žinomus derinius "
        "(pvz., varfarinas + ibuprofenas). Patvirtinus Streamlit Cloud programėlė atsinaujins pati.",
    ])


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--old", help="ankstesnio modelio metrics.json (nebūtina)")
    ap.add_argument("--new", required=True)
    ap.add_argument("--summary", help="kur įrašyti Markdown santrauką")
    ap.add_argument("--reason", default="DDInter šaltinio failai pasikeitė, todėl duomenys paruošti "
                    "ir modelis apmokytas iš naujo.")
    a = ap.parse_args()
    old = None
    if a.old:
        try:
            with open(a.old, encoding="utf-8") as f:
                old = json.load(f)
        except (OSError, ValueError):
            print("Ankstesnių metrikų nerasta – lyginama tik su absoliučiomis ribomis.")
    with open(a.new, encoding="utf-8") as f:
        new = json.load(f)
    passed, lines = evaluate(old, new)
    md = summary_md(old, new, passed, lines, a.reason)
    print(md)
    if a.summary:
        with open(a.summary, "w", encoding="utf-8") as f:
            f.write(md)
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
