"""Paleidimas:  python -m pytest -q"""
import pandas as pd
import pytest

from src import knowledge as K
from src.checker import Checker
from src.features import rule_hits


@pytest.fixture(scope="module")
def checker():
    return Checker()


def test_knowledge_names_exist(checker):
    names = set(checker.all_names)
    for c in K.RISK_CLASSES.values():
        assert set(c["members"]) <= names
    for subs in K.BRANDS.values():
        assert set(subs) <= names
    assert set(K.LT_NAMES) <= names


@pytest.mark.parametrize("q,expected", [
    ("Nurofen 400 mg", ["Ibuprofen"]), ("varfarinas", ["Warfarin"]),
    ("Žuvų taukai", ["Omega-3 fatty acids"]), ("jonažolė", ["St. John's Wort"]),
    ("paracetamolis", ["Acetaminophen"]), ("ciprofloksacinas", ["Ciprofloxacin"]),
    ("Augmentin", ["Amoxicillin", "Clavulanic acid"]), ("kava", ["Caffeine"]),
    ("varfrinas", ["Warfarin"]),  # rašybos klaida
])
def test_resolution(checker, q, expected):
    assert checker.matcher.resolve(q).substances == expected


def test_not_in_db_and_unknown(checker):
    assert checker.matcher.resolve("Analginas").status == "not_in_db"
    assert checker.matcher.resolve("xyzabc").status == "unknown"


@pytest.mark.parametrize("a,b,level", [
    ("Warfarin", "Ibuprofen", "Major"), ("Clarithromycin", "Simvastatin", "Major"),
    ("Sildenafil", "Nitroglycerin", "Major"), ("Grapefruit juice", "Simvastatin", "Major"),
])
def test_known_interactions(checker, a, b, level):
    assert checker.check_pair(a, b, a, b).level == level


def test_rules():
    assert {h["id"] for h in rule_hits("Oxycodone", "Alprazolam")} == {"opioid_benzo"}
    assert rule_hits("Diclofenac (topical)", "Warfarin") == []


def test_group_warnings(checker):
    entries = checker.resolve("Nurofen\nIbumetin\nRamiprilis\nFurozemidas")
    _, groups = checker.check(entries)
    titles = " ".join(g.title for g in groups)
    assert "kartojasi" in titles and "Trigubas" in titles


def test_ai_prediction_has_caution(checker):
    pairs = pd.read_csv("data/processed/pairs.csv.gz")
    row = pairs[pairs.level == "Unknown"].iloc[0]
    r = checker.check_pair(row.drug_a, row.drug_b, "a", "b")
    assert r.source == "DDInter + AI" and r.ai_probs
    assert any("atsargiai" in c for c in r.cautions)


def test_aterolip_and_composition(checker):
    assert checker.matcher.resolve("Aterolip").substances == ["Lovastatin"]
    r = checker.matcher.resolve("Kažkas (magnis, vitaminas B6)")
    assert r.substances == ["Magnesium oxide", "Pyridoxine"]
    assert checker.matcher.resolve("Xylometazoline (nasal)").substances == ["Xylometazoline (nasal)"]


def test_statin_duplication(checker):
    pr = checker.check_pair("Lovastatin", "Atorvastatin", "Aterolip", "Atoris")
    assert any(h["id"] == "statin_dup" for h in pr.rules)


def test_no_default_level_without_model(checker):
    """Be modelio ir be taisyklės – jokios numatytosios rizikos kategorijos."""
    pairs = pd.read_csv("data/processed/pairs.csv.gz")
    unk = pairs[pairs.level == "Unknown"]
    saved, checker.model = checker.model, None
    try:
        for a, b in zip(unk.drug_a, unk.drug_b):
            r = checker.check_pair(a, b, "a", "b")
            if not r.rules:
                assert r.level == "Unknown" and r.ai_probs is None
                break
    finally:
        checker.model = saved


def test_confirm_skip_and_dose(checker):
    from src.matching import SKIP
    e = checker.resolve("varfrinas 5 mg")[0]
    assert e.res.status == "approx" and e.dose == "5 mg"
    e = checker.resolve("varfrinas 5 mg", {"varfrinas 5 mg": SKIP})[0]
    assert e.res.status == "skipped" and e.substances == []
    lab = checker.matcher.resolve("varfrinas").label
    e = checker.resolve("varfrinas", {"varfrinas": lab})[0]
    assert e.res.status == "confirmed" and e.substances == ["Warfarin"]


def test_resolve_items_preset_and_free_text(checker):
    es = checker.resolve_items(["Nurofen – Ibuprofenas", "varfarinas"], {},
                               {"Nurofen – Ibuprofenas": ["Ibuprofen"]})
    assert es[0].res.status == "exact" and es[0].substances == ["Ibuprofen"]
    assert "Warfarin" in es[1].substances


def test_ai_batch_matches_single(checker):
    pairs = [("Furosemide", "Potassium chloride"), ("Ibuprofen", "Lovastatin")]
    batch = checker.ai_predict_batch(pairs)
    for a, b in pairs:
        single = checker.ai_predict_batch([(a, b)])[frozenset((a, b))][0]
        got = batch[frozenset((a, b))][0]
        assert all(abs(single[k] - got[k]) < 1e-9 for k in single)
        assert abs(sum(got.values()) - 1) < 1e-6


def _pair(checker, items, a, b):
    res, _ = checker.check(checker.resolve_items(items))
    return next(r for r in res if {r.a, r.b} == {a, b})


def test_new_rules_give_descriptions(checker):
    cases = [
        (["Ramiprilis", "Ibuprofenas"], "Ramipril", "Ibuprofen", "nsaid_bp"),
        (["Furozemidas", "Kalis"], "Furosemide", "Potassium chloride", "diuretic_potassium"),
        (["Omeprazolas", "Geležis"], "Omeprazole", "Ferrous sulfate anhydrous", "acid_absorption"),
        (["Kalcis", "Geležis"], "Calcium carbonate", "Ferrous sulfate anhydrous", "calcium_iron"),
        (["Varfarinas", "Jonažolė"], "Warfarin", "St. John's Wort", "inducer_anticoag"),
        (["Varfarinas", "Klaritromicinas"], "Warfarin", "Clarithromycin", "vka_potentiation"),
        (["Klopidogrelis", "Omeprazolas"], "Clopidogrel", "Omeprazole", "clopidogrel_ppi"),
    ]
    for items, a, b, rid in cases:
        r = _pair(checker, items, a, b)
        assert rid in [h["id"] for h in r.rules], (items, [h["id"] for h in r.rules])
        assert all(h.get("source") for h in r.rules if h["id"] == rid)


def test_rules_never_lower_ddinter_level(checker):
    # Varfarinas + jonažolė: DDInter – vidutinė, taisyklė griežtesnė -> rodomas DDInter lygis + įspėjimas
    r = _pair(checker, ["Varfarinas", "Jonažolė"], "Warfarin", "St. John's Wort")
    assert r.source == "DDInter" and r.level == "Moderate"
    assert any("griežčiau" in c for c in r.cautions)


def test_curated_overrides_ai(checker):
    r = _pair(checker, ["Paracetamolis", "Tramadolis"], "Acetaminophen", "Tramadol")
    assert r.source == "Literatūra" and r.level == "Minor"


def test_vlk_brands_recognized(checker):
    """Prekiniai pavadinimai iš VLK kompensuojamųjų vaistų kainyno (vaistininkės pastaba)."""
    for q, sub in [("Elicea", "Escitalopram"), ("Ezoleta 10 mg", "Ezetimibe"),
                   ("Concor", "Bisoprolol"), ("Euthyrox 50", "Levothyroxine")]:
        e = checker.resolve(q)[0]
        assert e.res.status == "exact" and e.substances == [sub], (q, e.res.status, e.substances)


def test_missing_substances_clearly_flagged(checker):
    for q in ["Mounjaro", "Tirzepatidas", "Diaprel"]:
        e = checker.resolve(q)[0]
        assert e.res.status == "not_in_db" and not e.substances, q


def test_report_pdf_with_lithuanian_text():
    from src.report import build_report_pdf
    pdf = build_report_pdf([{"query": "Žuvų taukai", "recognized": "Omega-3"}],
                           ("Rasta pavojingų derinių", "Pasitarkite su vaistininku."), [],
                           [{"title": "Ibuprofenas + Varfarinas", "level": "Major", "source": "Duomenų bazė",
                             "effect": "Kraujavimo rizika.", "advice": "Nevartokite kartu."}], [], [])
    assert pdf[:5] == b"%PDF-" and len(pdf) > 5000
