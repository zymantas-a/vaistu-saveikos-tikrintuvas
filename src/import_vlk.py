"""VLK Kompensuojamųjų vaistinių preparatų kainynas -> prekinių pavadinimų žodynas.

Kainyne prie kiekvieno prekinio pavadinimo nurodytas bendrinis (lietuviškas) pavadinimas ir
ATC kodas. Skriptas:
  1. ištraukia prekinį pavadinimą („Elicea 20 mg plėvele dengtos tabletės N28 (KRKA…)“ -> „Elicea“);
  2. bendrinį pavadinimą („Escitalopramas 100 mg, geriamieji…“) susieja su DDInter medžiaga
     esamu atpažinimu (matching.py); sudėtiniai preparatai („A / B“) – su kiekviena medžiaga;
  3. grupinius įrašus („Dulagliutidas, …, Semagliutidas“) patikslina pagal ATC kodą;
  4. įrašo data/vlk_brands.csv. Medžiagos, kurių DDInter nėra, pažymimos „not_in_db“ – programa
     tada aiškiai praneša, kad sąveikos netikrinamos.

Paleidimas (atnaujinus kainyną, kas pusmetį):
    python -m src.import_vlk data/raw/vlk/kainynas_2027_I.xlsx
"""
from __future__ import annotations

import os
import re
import sys
from collections import defaultdict

import pandas as pd

from .matching import Matcher, clean, strip_accents

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "vlk_brands.csv")

# Grupiniai kainyno įrašai (kelios medžiagos vienoje eilutėje) – tikslinama pagal ATC (PSO ATC)
ATC_OVERRIDE = {
    "A10BJ01": "Exenatide", "A10BJ02": "Liraglutide", "A10BJ03": "Lixisenatide",
    "A10BJ05": "Dulaglutide", "A10BJ06": "Semaglutide",
}
# Bendriniai pavadinimai, kurių atpažinimas be pagalbos nepavyksta (druskos, rašyba)
LT_FIX = {
    "levotiroksino natrio druska": "Levothyroxine",
    "rosuvastatinas": "Rosuvastatin",
    "hidroksikarbamidas": "Hydroxyurea",
    "ibandrono rugstis": "Ibandronate",
    "leuprorelinas": "Leuprolide",
    "natrio rizedronatas": "Risedronic acid",
    "beklometazonas": "Beclomethasone dipropionate",
    "megestrolis": "Megestrol acetate",
    "glicerolio trinitratas": "Nitroglycerin",
    "kalcio folinatas": "Leucovorin",
    "natrio oksibatas": "Sodium oxybate",
    "somatropinas": "Somatotropin",
    "sulfadiazino sidabro druska": "Silver sulfadiazine (topical)",
    "kasos milteliai (lipaze, amilaze, proteaze)": "Pancrelipase",
}


def phon(s: str, lt: bool) -> str:
    """Bendras „fonetinis“ raktas LT ir EN pavadinimams palyginti (amjodaronas ~ amiodarone)."""
    s = strip_accents(s.lower())
    s = re.sub(r"\(.*?\)", " ", s)
    if lt:
        s = re.sub(r"\b(\w+?)(o|u|io)?\s+rugstis\b", r"\1", s)        # alendrono rūgštis
        s = re.sub(r"\b(natrio|kalio|kalcio|magnio)\s+druska\b", "", s)
        salts = r"(hidrochloridas|bromidas|acetatas|fumaratas|tartratas|furoatas|besilatas|maleatas|" \
                r"mesilatas|monohidratas|dipropionatas|propionatas|sukcinatas|citratas|sulfatas|natrio|pamoato)"
        if re.search(r"\s" + salts + r"\b", s):
            s = re.sub(r"\s" + salts + r"\b.*$", "", s)
            s = re.sub(r"(io|o)$", "", s.strip())          # kilmininkas: bizoprololio -> bizoprolol
        s = " ".join(re.sub(r"(iai|ai|as|is|ys|us|os|es|e|a|o)$", "", w) if len(w) > 5 else w
                     for w in s.split())
    else:
        s = re.sub(r"(ic|ous)?\s+acid\b", "", s)
        s = re.sub(r"\b(sodium|potassium|calcium|magnesium|hydrochloride|anhydrous)\b", "", s)
        s = " ".join(re.sub(r"(e|a|um)$", "", w) if len(w) > 5 else w for w in s.split())
    for a, b in [("ph", "f"), ("th", "t"), ("ck", "k"), ("qu", "kv"), ("x", "ks"), ("w", "v"),
                 ("y", "i"), ("j", "i"), ("z", "s"), ("c", "k"), ("h", "")]:
        s = s.replace(a, b)
    return " ".join(s.split())


def generic_part(text: str) -> str:
    """„Escitalopramas 100 mg, geriamieji, …“ -> „Escitalopramas“."""
    t = re.split(r"\s\d", str(text), maxsplit=1)[0]
    return t.strip(" ,")


def brand_part(name: str) -> str:
    """„Elicea 20 mg plėvele dengtos tabletės N28 (KRKA…)“ -> „Elicea“."""
    name = re.sub(r"\(.*$", "", str(name)).replace("®", "").replace("™", "")
    out = []
    for w in name.split():
        if re.match(r"^[\d,.]", w):
            break
        out.append(w)
    return " ".join(out).strip(" ,")


def main(path: str) -> None:
    from . import knowledge as K
    drugs = pd.read_csv(os.path.join(ROOT, "data", "processed", "drugs.csv"))
    names = list(drugs.name) + list(K.EXTRA_SUBSTANCES)
    m = Matcher(names, use_vlk=False)
    known = set(names)

    raw = pd.read_excel(path, header=3).iloc[:, 1:]
    raw.columns = ["grupe", "bendrinis", "atc", "pavadinimas", "matas", "bazine", "priemoka",
                   "npakid", "virsija"]
    raw = raw.dropna(subset=["pavadinimas", "bendrinis"])

    cache: dict[str, str | None] = {}
    from rapidfuzz import fuzz, process
    pidx: dict[str, str] = {}
    for n in names:
        pidx.setdefault(phon(n, lt=False), n)
    pkeys = list(pidx)

    def to_sub(lt: str) -> str | None:
        key = clean(lt)
        if key in cache:
            return cache[key]
        r = m.resolve(lt)
        sub = LT_FIX.get(" ".join(strip_accents(lt.lower()).split()))
        if not sub and r.status == "exact" and len(r.substances) == 1:
            sub = r.substances[0]
        if not sub:  # fonetinis raktas: amjodaronas ~ amiodarone, alendrono rūgštis ~ alendronic acid
            k = phon(lt, lt=True)
            if k in pidx:
                sub = pidx[k]
            else:
                best = process.extract(k, pkeys, scorer=fuzz.ratio, limit=2)
                if best and best[0][1] >= 90 and (len(best) == 1 or best[0][1] - best[1][1] >= 4):
                    sub = pidx[best[0][0]]
        if not sub:  # druskos: „Amlodipino besilatas“ -> bandome tik pirmą žodį
            r2 = m.resolve(lt.split()[0])
            if r2.status == "exact" and len(r2.substances) == 1:
                sub = r2.substances[0]
        cache[key] = sub if sub in known else None
        return cache[key]

    rows, missing = [], defaultdict(set)
    for _, r in raw.iterrows():
        gen = generic_part(r.bendrinis)
        brand = brand_part(r.pavadinimas)
        if not brand or len(clean(brand)) < 3:
            continue
        atc = str(r.atc).strip()
        if atc in ATC_OVERRIDE:
            parts = [ATC_OVERRIDE[atc]]
            subs, miss = parts, []
        elif "," in gen:      # grupinis įrašas be ATC patikslinimo – praleidžiame
            continue
        else:
            parts = [p.strip() for p in re.split(r"\s/\s|/", gen) if p.strip()]
            subs, miss = [], []
            for p in parts:
                s = to_sub(p)
                (subs.append(s) if s else miss.append(p))
        status = "ok" if subs and not miss else ("partial" if subs else "not_in_db")
        for p in miss:
            missing[p].add(brand)
        rows.append({"brand": brand, "substances": ";".join(dict.fromkeys(subs)),
                     "generic_lt": " / ".join(parts), "missing": " / ".join(miss),
                     "atc": atc, "status": status})

    df = pd.DataFrame(rows).drop_duplicates(subset=["brand", "substances", "status"])
    # Tas pats prekinis pavadinimas su skirtinga sudėtimi – paliekame tik vienareikšmius
    amb = df.groupby(df.brand.map(clean)).substances.nunique()
    df = df[df.brand.map(clean).map(amb) == 1].drop_duplicates(subset=["brand"])

    # Trumpasis pavadinimas (pirmas žodis): „DIAPREL MR“ -> „Diaprel“, jei vienareikšmis
    first = df.assign(fw=df.brand.str.split().str[0])
    first = first[(first.fw.str.len() >= 4) & first.fw.str.isalpha()]
    uniq = first.groupby(first.fw.map(clean)).substances.nunique()
    extra = first[first.fw.map(clean).map(uniq) == 1].drop_duplicates(subset=["fw"])
    extra = extra[~extra.fw.map(clean).isin(set(df.brand.map(clean)))]
    extra = extra[~extra.fw.map(lambda w: clean(w) in m.index)]   # ne bendrinis pavadinimas
    extra = extra.assign(brand=extra.fw).drop(columns="fw")
    df = pd.concat([df, extra], ignore_index=True).sort_values("brand", key=lambda s: s.str.lower())

    df.to_csv(OUT, index=False)
    n_ok = (df.status == "ok").sum()
    print(f"Kainyno eilučių: {len(raw)}; prekinių pavadinimų: {len(df)} "
          f"(susieta: {n_ok}, iš dalies: {(df.status == 'partial').sum()}, "
          f"medžiagos DDInter nėra: {(df.status == 'not_in_db').sum()})")
    print(f"Medžiagų, kurių DDInter nėra: {len(missing)}:", ", ".join(sorted(missing)))
    if os.environ.get("VLK_DEBUG"):
        for k, v in sorted(cache.items()):
            print("  ", k, "->", v)
    print("Įrašyta:", OUT)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "data", "raw", "vlk", "kainynas_2027_I.xlsx"))
