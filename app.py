"""Vaistų ir papildų sąveikų tikrintuvas – Streamlit programėlė.

Paleidimas:  streamlit run app.py
"""
from __future__ import annotations

import base64
import html
import io
import json
import os

import pandas as pd
import streamlit as st

from src import knowledge as K
from src.checker import LEVEL_LT, Checker, display_name
from src.matching import SKIP, split_input
from src.report import build_report

ROOT = os.path.dirname(os.path.abspath(__file__))
E = html.escape

# Spalvos parinktos taip, kad tekstas ant baltos atitiktų WCAG AA kontrastą (≥ 4,5:1)
COL = {"Major": "#B4313E", "Moderate": "#9A6200", "Minor": "#2F7A4F", "Unknown": "#5B4B8A",
       None: "#5F6B7A"}
BG = {"Major": "#FDF1F2", "Moderate": "#FFF7E6", "Minor": "#EEF7F1", "Unknown": "#F3F0F8",
      None: "#F4F6F9"}
ICON = {"Major": "🔴", "Moderate": "🟠", "Minor": "🟢", "Unknown": "🟣", None: "⚪"}
SRC_TAG = {"DDInter": "Duomenų bazė", "DDInter + AI": "AI prognozė", "Literatūra": "Literatūra",
           "Taisyklės": "Taisyklė – galima sąveika", "Nėra duomenų": "Nėra duomenų"}
SRC_HELP = {
    "DDInter": "Sąveika ir jos sunkumas paimti iš kuruotos klinikinės DDInter duomenų bazės.",
    "DDInter + AI": "Sąveika DDInter užfiksuota, bet sunkumas nenurodytas – jį prognozavo AI "
                    "modelis. Naudokite atsargiai.",
    "Literatūra": "Įrašas papildytas rankiniu būdu iš mokslinės literatūros (ne DDInter).",
    "Taisyklės": "DDInter šios poros neturi, bet abi medžiagos priklauso rizikos grupėms. "
                 "Tai GALIMA, o ne patvirtinta sąveika.",
}
GENERIC_EFFECT = {
    "Major": "Derinys gali sukelti sunkių nepageidaujamų reiškinių.",
    "Moderate": "Vienas preparatas gali sustiprinti ar susilpninti kito poveikį arba padidinti "
                "šalutinių reiškinių riziką.",
    "Minor": "Poveikis paprastai nedidelis ir kliniškai mažai reikšmingas.",
    "Unknown": "Sąveika užfiksuota, bet jos pobūdis ir sunkumas nenurodyti.",
}
GENERIC_ADVICE = {
    "Major": "Nevartokite kartu, kol nepasitarėte su gydytoju ar vaistininku.",
    "Moderate": "Pasitarkite su vaistininku – gali reikėti stebėti savijautą, keisti dozę "
                "ar vartojimo laiką.",
    "Minor": "Paprastai papildomų veiksmų nereikia; jei atsiranda neįprastų simptomų – pasitarkite.",
    "Unknown": "Pasitarkite su vaistininku, ar šį derinį saugu vartoti.",
}
# Pasikartojantys bendri įspėjimai – rodomi vieną kartą „Pastabose“, o ne kiekvienoje kortelėje
GENERIC_NOTES = {
    "DDInter sąveiką užfiksavo, bet sunkumo nenurodė. Sunkumas PROGNOZUOTAS":
        "„AI prognozė“ reiškia, kad sąveika DDInter užfiksuota, bet jos sunkumą įvertino AI modelis. "
        "Tai statistinis įvertis – naudokite atsargiai.",
    "DDInter šios poros neturi":
        "„Taisyklė – galima sąveika“ reiškia, kad duomenų bazėje šios poros nėra, bet abi medžiagos "
        "priklauso rizikos grupėms. Tai galima, o ne patvirtinta sąveika.",
    "Įrašas papildytas rankiniu":
        "„Literatūra“ – įrašas papildytas rankiniu būdu iš mokslinės literatūros.",
    "Mechanizmo aprašymo":
        "Duomenų bazėje sąveikų mechanizmai neaprašyti – detales pasitikslinkite pakuotės "
        "lapelyje arba pas vaistininką.",
    "Papildų ir augalinių":
        "Papildų ir augalinių preparatų sąveikų įrodymai dažnai riboti, o sudėtis tarp gamintojų "
        "skiriasi.",
}
EXAMPLES = {
    "Skausmas + kraujo skystinimas": ["Nurofen 400 mg", "Varfarinas", "Žuvų taukai"],
    "Depresija + papildai": ["Sertralinas", "Jonažolė", "Tramadolis"],
    "Širdis ir inkstai": ["Ramiprilis", "Furozemidas", "Ibumetin", "Kalis"],
    "Statinas + greipfrutas": ["Simvastatinas 40 mg", "Klaritromicinas", "Greipfrutų sultys"],
    "Skydliaukė + mineralai": ["Euthyrox 50", "Kalcis", "Geležis", "Omeprazolas"],
}

MASCOT = os.path.join(ROOT, "assets", "kapsule.png")              # naršyklės skirtuko ikona
HEADER_IMG = os.path.join(ROOT, "assets", "kapsule_tablete.png")  # antraštės paveikslėlis
st.set_page_config(page_title="Vaistų sąveikų tikrintuvas",
                   page_icon=MASCOT if os.path.exists(MASCOT) else "💊",
                   layout="wide", initial_sidebar_state="collapsed")

st.markdown("""
<style>
.block-container {padding-top: 2.6rem; max-width: 1080px;}
.hdr {display:flex; align-items:center; gap:18px; margin-bottom: 6px;}
.hdr img {height: 112px; width:auto;}
.hdr h1 {font-size: 2rem !important; line-height:1.15 !important; margin:0; padding:0 !important;}
.hdr p {margin: 4px 0 0 0; color:#4A5563;}
@media (max-width: 640px) { .hdr {gap:10px;} .hdr img {height: 58px;} .hdr h1 {font-size: 1.3rem !important;} .hdr p {font-size: .9rem; line-height:1.35;} }
.stButton button, .stDownloadButton button {min-height: 44px;}
.verdict {border-radius: 14px; padding: 16px 20px; margin: 8px 0 14px 0; border: 2px solid;}
.verdict .t {font-size: 1.3rem; font-weight: 700; margin-bottom: 4px;}
.verdict .d {font-size: 1.02rem;}
.verdict .c {font-size: .92rem; margin-top: 8px; color:#3D4652;}
.card {border-radius: 12px; padding: 14px 18px 12px 18px; margin: 0 0 4px 0;
       border: 1px solid #DDE3EA; border-left-width: 7px; background: #fff;}
.card h4 {margin: 0 0 6px 0; font-size: 1.15rem; padding: 0;}
.badge {display:inline-block; padding: 3px 12px; border-radius: 999px; color: #fff;
        font-size: .85rem; font-weight: 600; margin: 0 6px 4px 0;}
.tag {display:inline-block; padding: 2px 10px; border-radius: 999px; background:#EEF1F5;
      color:#2B3440; font-size: .85rem; margin: 0 6px 4px 0; border:1px solid #D5DCE5;}
.row {margin: 6px 0 0 0;}
.row b {color:#1F2933;}
.warn {background:#FFF6DD; border:1px solid #EBCB72; border-radius:8px; padding:6px 10px;
       margin-top:8px; font-size:.93rem; color:#5C4500;}
.prob {display:flex; height:20px; border-radius:6px; overflow:hidden; margin:6px 0 2px 0;
       font-size:.78rem; color:#fff; font-weight:600;}
.prob div {display:flex; align-items:center; justify-content:center; white-space:nowrap;}
.chips {line-height: 2.1;}
.chip {display:inline-block; padding: 2px 10px; border-radius: 999px; margin: 0 6px 0 0;
       font-size: .92rem; border:1px solid #D5DCE5; background:#F7F9FB;}
.chip.bad {background:#FDF1F2; border-color:#E7B3B8;}
.chip.mid {background:#FFF7E6; border-color:#EBCB72;}
.muted {color:#4A5563; font-size:.92rem;}
.foot {margin-top: 28px; padding-top: 10px; border-top: 1px solid #E3E8EE; color:#3D4652;
       font-size: .95rem;}
</style>
""", unsafe_allow_html=True)


@st.cache_resource(show_spinner="Įkeliama duomenų bazė ir AI modelis…")
def get_checker() -> Checker:
    return Checker(ROOT)


checker = get_checker()


def lt_name(sub: str) -> str:
    """Tik lietuviškas pavadinimas (jei yra), be angliško."""
    return K.LT_NAMES.get(sub, sub)


@st.cache_data(show_spinner=False)
def option_map() -> dict[str, list[str]]:
    """Sąrašo pasirinkimai: medžiagos (LT pirma) ir prekiniai pavadinimai -> medžiagos."""
    m = {display_name(s): [s] for s in checker.all_names}
    for brand, subs in list(K.BRANDS.items()) + list(checker.matcher.vlk_brands.items()):
        label = f"{brand} – " + ", ".join(lt_name(s) for s in subs)
        m.setdefault(label, list(subs))
    return dict(sorted(m.items(), key=lambda kv: kv[0].lower()))


@st.cache_data(show_spinner=False, max_entries=500)
def explain(a: str, b: str):
    return checker.ai_explain(a, b)


def plural(n: int, one: str, few: str, many: str) -> str:
    """Lietuviškas daugiskaitos linksnis: 1 sąveika, 2 sąveikos, 10 sąveikų."""
    if n % 10 == 1 and n % 100 != 11:
        return one
    if 2 <= n % 10 <= 9 and not 12 <= n % 100 <= 19:
        return few
    return many


try:
    with open(os.path.join(ROOT, "data", "sources.json"), encoding="utf-8") as f:
        SRC = json.load(f)
except (OSError, ValueError):
    SRC = None

# ------------------------------------------------------------------ Būsena ir veiksmai
ss = st.session_state
ss.setdefault("items", [])
ss.setdefault("overrides", {})
for k in ("show_minor", "show_nodata", "show_ai"):
    ss.setdefault(k, True)


def _clear():
    ss["items"] = []
    ss.overrides = {}


def _load_example():
    name = ss.get("example")
    if name:
        ss["items"] = list(EXAMPLES[name])
        ss.overrides = {}
    ss["example"] = None


def _add_pasted():
    new = [x for x in split_input(ss.get("paste", "")) if x and x not in ss["items"]]
    ss["items"] = ss["items"] + new
    ss["paste"] = ""


def _set_override(query: str, key: str):
    choice = ss.get(key)
    if choice and not choice.startswith("— pasirinkite"):
        ss.overrides[query] = choice


# ------------------------------------------------------------------ Šoninė juosta (antraeilė)
with st.sidebar:
    st.markdown("### 🚑 Skubi pagalba")
    st.markdown("Pasireiškus sunkiems simptomams – **112**\n\n"
                "Apsinuodijimų informacijos biuras: **+370 5 236 2052**")
    st.divider()
    st.markdown("### 📦 Duomenys")
    if SRC:
        st.caption(f"DDInter v1, atsisiųsta {SRC['ddinter']['retrieved_at']}\n\n"
                   f"Žinių bazė atnaujinta {SRC['knowledge_base']['updated_at']}\n\n"
                   f"AI modelis apmokytas {SRC['model'].get('trained_at', '–')}")
    st.caption("Daugiau – skirtukuose „AI modelis“ ir „Apie ir ribotumai“.")

# ------------------------------------------------------------------ Antraštė
img_tag = ""
if os.path.exists(HEADER_IMG):
    with open(HEADER_IMG, "rb") as f:
        img_tag = f"<img src='data:image/png;base64,{base64.b64encode(f.read()).decode()}' alt=''>"
st.markdown(f"<div class='hdr'>{img_tag}<div><h1>Vaistų ir papildų sąveikų tikrintuvas</h1>"
            "<p>Įrašykite, ką vartojate – parodysime, kurie deriniai gali būti pavojingi.</p>"
            "</div></div>", unsafe_allow_html=True)

tab_check, tab_model, tab_about = st.tabs(["🔍 Tikrinimas", "📊 AI modelis", "📚 Apie ir ribotumai"])


# ================================================================== REZULTATAI
def verdict_html(found, groups, n_pairs) -> tuple[str, str, str, str]:
    """Grąžina (lygis, antraštė, patarimas, skaičių eilutė)."""
    cnt = {l: sum(r.level == l for r in found) for l in ("Major", "Moderate", "Minor", "Unknown")}
    n = len(found)
    if cnt["Major"] or any(g.level == "Major" for g in groups):
        lvl, t = "Major", "Rasta pavojingų derinių"
        d = "Prieš vartodami šiuos preparatus kartu, būtinai pasitarkite su gydytoju ar vaistininku."
    elif cnt["Moderate"]:
        lvl, t = "Moderate", "Rasta derinių, kuriems reikia atidumo"
        d = "Pasitarkite su vaistininku – gali reikėti stebėti savijautą, keisti dozę ar vartojimo laiką."
    elif cnt["Unknown"]:
        lvl, t = "Unknown", "Rasta sąveikų, kurių sunkumas nežinomas"
        d = "Pasitarkite su vaistininku, ar šiuos preparatus saugu vartoti kartu."
    elif cnt["Minor"]:
        lvl, t = "Minor", "Rasta tik mažai reikšmingų sąveikų"
        d = "Paprastai papildomų veiksmų nereikia. Jei atsiranda neįprastų simptomų – pasitarkite."
    else:
        lvl, t = None, "Reikšmingų sąveikų nerasta"
        d = ("Tai nereiškia, kad derinys tikrai saugus – duomenys gali būti neišsamūs, ypač "
             "papildams. Jei abejojate, pasitarkite su vaistininku.")
    # Kilmininkas („2 didelės rizikos“) tinka su bet kuriuo skaičiumi
    parts = [f"{ICON[l]} {cnt[l]} {lab}" for l, lab in
             (("Major", "didelės rizikos"), ("Moderate", "vidutinės rizikos"),
              ("Minor", "mažos rizikos"), ("Unknown", "nenustatyto sunkumo")) if cnt[l]]
    c = (f"Patikrinta {n_pairs} {plural(n_pairs, 'pora', 'poros', 'porų')}, rasta {n} "
         f"{plural(n, 'sąveika', 'sąveikos', 'sąveikų')}" + (": " + " · ".join(parts) if parts else "."))
    return lvl, t, d, c


def card_parts(r):
    """Kortelės tekstai paprasta kalba: kas gali nutikti, ką daryti, svarbūs įspėjimai."""
    effects = [h["effect"] for h in r.rules]
    advice = [h["advice"] for h in r.rules]
    if r.extra:
        effects.insert(0, r.extra["effect"])
        if r.extra.get("advice"):
            advice.insert(0, r.extra["advice"])
    generic = not advice
    effect = " ".join(dict.fromkeys(effects)) or GENERIC_EFFECT.get(r.level, "")
    adv = " ".join(dict.fromkeys(advice)) or GENERIC_ADVICE.get(r.level, "")
    notes, warns = [], []
    for c in r.cautions:
        key = next((k for k in GENERIC_NOTES if c.startswith(k)), None)
        if key:
            notes.append(GENERIC_NOTES[key])
        else:
            warns.append(c)
    return effect, adv, generic, warns, notes


def render_results():
    preset = option_map()
    entries = checker.resolve_items(ss["items"], ss.overrides, preset)

    # ---------------- Atpažinimas: glaustai + tik tai, ką reikia patikslinti
    need_fix = [e for e in entries if e.res.status in ("suggest", "approx", "unknown", "not_in_db")]
    ok = [e for e in entries if e.res.status in ("exact", "approx", "confirmed")]
    unchecked = [e for e in entries if e.res.status in ("suggest", "unknown", "not_in_db", "skipped")]

    fixable = [e for e in need_fix if e.res.status in ("suggest", "approx") and e.res.suggestions]
    if fixable:
        with st.container(border=True):
            st.markdown("**Patikslinkite, ką turėjote omenyje**")
            for i, e in enumerate(dict((e.query, e) for e in fixable).values()):
                labels = list(dict.fromkeys(s for s, _ in e.res.suggestions))
                if e.res.status == "suggest":
                    opts = ["— pasirinkite —"] + labels + [SKIP]
                    idx = 0
                else:
                    opts = labels + [SKIP]
                    idx = opts.index(e.res.label) if e.res.label in opts else 0
                st.selectbox(f"„{e.query}“ – ar tai:", opts, index=idx, key=f"fix_{i}_{e.query}",
                             format_func=lambda s: display_name(s) if s in checker.all_names else s,
                             on_change=_set_override, args=(e.query, f"fix_{i}_{e.query}"))
    hard = [e for e in entries if e.res.status in ("unknown", "not_in_db")]
    if hard:
        msgs = []
        for e in hard:
            if e.res.status == "not_in_db":
                msgs.append(f"**{e.query}** – {e.res.label}: šios medžiagos duomenų bazėje nėra")
            else:
                msgs.append(f"**{e.query}** – neatpažinta")
        st.warning("Nepatikrinta: " + "; ".join(msgs) + ".\n\n**Ką daryti:** įrašykite veikliąją "
                   "medžiagą (bendrinį pavadinimą) – ji nurodyta ant pakuotės po prekiniu pavadinimu, "
                   "pvz., *escitalopramas*. Papildams sudėtį galima nurodyti skliaustuose: "
                   "*Aterolip (raudonųjų mielių ryžiai, berberinas)*. Jei medžiagos duomenų bazėje "
                   "nėra, sąveikas pasitikslinkite pas vaistininką.", icon="⚠️")

    with st.expander(f"Kaip atpažinti preparatai ({len(ok)} iš {len(entries)})"):
        icon = {"exact": "✅", "approx": "🟡", "confirmed": "☑️", "suggest": "❓",
                "skipped": "⏭️", "not_in_db": "⛔", "unknown": "❌"}
        for e in entries:
            subs = " + ".join(display_name(s) for s in e.res.substances) or "—"
            dose = f" · dozė {E(e.dose)} (į vertinimą neįtraukiama)" if e.dose else ""
            st.markdown(f"{icon[e.res.status]} **{E(e.query)}** → {E(subs)}"
                        f"<span class='muted'>{dose}</span>", unsafe_allow_html=True)
        st.caption("✅ atpažinta tiksliai · 🟡 apytiksliai (patikrinkite) · ☑️ patvirtinta jūsų · "
                   "⏭️ praleista · ⛔ nėra duomenų bazėje · ❌ neatpažinta")

    n_subs = len({s for e in entries for s in e.substances})
    if n_subs < 2:
        st.info("Sąveikoms patikrinti reikia bent dviejų atpažintų preparatų.")
        return

    results, groups = checker.check(entries)
    found = [r for r in results if r.level]
    nodata = [r for r in results if not r.level]

    # ---------------- 1. Išvada pirmiausia
    lvl, t, d, c = verdict_html(found, groups, len(results))
    st.markdown(f"<div class='verdict' role='status' style='border-color:{COL[lvl]};"
                f"background:{BG[lvl]}'><div class='t' style='color:{COL[lvl]}'>{ICON[lvl]} {t}</div>"
                f"<div class='d'>{d}</div><div class='c'>{c}</div></div>", unsafe_allow_html=True)
    if unchecked:
        st.caption(f"⚠️ {len(unchecked)} {plural(len(unchecked), 'įrašas', 'įrašai', 'įrašų')} "
                   "nepatikrinta – rezultatai gali būti neišsamūs.")

    for g in groups:
        st.error(f"**{g.title}** ({LEVEL_LT[g.level].lower()}): {g.text}\n\n**Ką daryti:** {g.advice}",
                 icon="🚨")

    # ---------------- Antraštė + nustatymai
    h1, h2, h3 = st.columns([5, 2, 2], vertical_alignment="center")
    h1.markdown("#### Rastos sąveikos")
    with h2.popover("⚙️ Rodymas", width="stretch"):
        st.toggle("Rodyti mažos rizikos sąveikas", key="show_minor")
        st.toggle("Rodyti poras be duomenų", key="show_nodata")
        st.toggle("Leisti rodyti AI paaiškinimą", key="show_ai")
    with h3.popover("ℹ️ Spalvos", width="stretch"):
        st.markdown(
            f"{ICON['Major']} **Didelė rizika** – derinio dažniausiai reikia vengti\n\n"
            f"{ICON['Moderate']} **Vidutinė** – gali reikėti stebėti ar keisti dozę\n\n"
            f"{ICON['Minor']} **Maža** – kliniškai mažai reikšminga\n\n"
            f"{ICON['Unknown']} **Sunkumas nenustatytas** – sąveika žinoma, sunkumas ne\n\n"
            f"{ICON[None]} **Nėra duomenų** – NEREIŠKIA, kad derinys saugus")

    shown = [r for r in found if ss.show_minor or r.level != "Minor"]
    if not shown:
        st.markdown("<span class='muted'>Rodytinų sąveikų nėra.</span>", unsafe_allow_html=True)
    all_notes: list[str] = []
    report_cards = []
    for idx, r in enumerate(shown):
        lv = r.level
        effect, adv, generic, warns, notes = card_parts(r)
        all_notes += notes
        report_cards.append({"title": f"{lt_name(r.a)} + {lt_name(r.b)}", "level": lv,
                             "source": SRC_TAG[r.source], "effect": effect, "advice": adv})
        warn_html = "".join(f"<div class='warn'>⚠️ {E(w)}</div>" for w in warns)
        st.markdown(
            f"<div class='card' style='border-left-color:{COL[lv]}'>"
            f"<h4>{ICON[lv]} {E(lt_name(r.a))} + {E(lt_name(r.b))}</h4>"
            f"<span class='badge' style='background:{COL[lv]}'>{LEVEL_LT[lv]}</span>"
            f"<span class='tag' title='{E(SRC_HELP.get(r.source, ''))}'>{SRC_TAG[r.source]}</span>"
            f"<div class='row'><b>Kas gali nutikti:</b> {E(effect)}</div>"
            f"<div class='row'><b>Ką daryti:</b> {E(adv)}"
            f"{' <span class=muted>(bendra rekomendacija)</span>' if generic else ''}</div>"
            f"{warn_html}</div>", unsafe_allow_html=True)
        with st.expander("Daugiau informacijos"):
            st.markdown(f"**Medžiagos:** {display_name(r.a)} + {display_name(r.b)}  \n"
                        f"**Iš įrašų:** „{r.from_a}“ ir „{r.from_b}“  \n"
                        f"**Šaltinis:** {SRC_HELP.get(r.source, r.source)}")
            for h in r.rules:
                st.markdown(f"**Galimas mechanizmas (pagal vaistų grupes):** {h['mechanism']}"
                            + (f"  \n**Šaltinis:** {h['source']}" if h.get("source") else ""))
            if r.extra:
                st.markdown(f"**Mechanizmas (literatūra):** {r.extra['mechanism']}  \n"
                            f"**Literatūra:** {r.extra['source']}")
            if r.ai_probs:
                p = r.ai_probs
                segs = "".join(
                    f"<div style='width:{p[l] * 100:.1f}%;background:{COL[l]}'>"
                    f"{(LEVEL_LT[l].split()[0] + ' ' + f'{p[l]:.0%}') if p[l] > 0.12 else ''}</div>"
                    for l in ("Minor", "Moderate", "Major"))
                st.markdown(f"**🤖 AI sunkumo įvertis** <span class='muted'>(statistinis įvertis, "
                            f"ne medicininė tikimybė)</span><div class='prob'>{segs}</div>",
                            unsafe_allow_html=True)
                if ss.show_ai and st.toggle("Kodėl modelis taip prognozavo?", key=f"shap_{idx}_{r.a}_{r.b}"):
                    df = pd.DataFrame(explain(r.a, r.b), columns=["Požymis", "Indėlis"])
                    st.caption("SHAP rodo, kurie duomenų požymiai labiausiai lėmė prognozę. Tai "
                               "paaiškina modelio „sprendimą“, bet NĖRA farmakologinis mechanizmas.")
                    st.bar_chart(df.set_index("Požymis"), horizontal=True, height=220)

    if ss.show_nodata and nodata:
        with st.expander(f"{ICON[None]} Poros, apie kurias duomenų nėra ({len(nodata)})"):
            st.caption("Šių porų duomenų bazėje nėra ir jos nepateko į rizikos taisykles. Dažniausiai "
                       "tai reiškia, kad reikšminga sąveika nežinoma, bet **negarantuoja saugumo**.")
            for r in nodata:
                extra = f" – {r.cautions[0]}" if r.cautions else ""
                st.markdown(f"{ICON[None]} {lt_name(r.a)} + {lt_name(r.b)}"
                            f"<span class='muted'>{E(extra)}</span>", unsafe_allow_html=True)

    notes = list(dict.fromkeys(all_notes))
    if notes:
        st.markdown("<div class='muted'><b>Pastabos.</b> " + " ".join(E(n) for n in notes) + "</div>",
                    unsafe_allow_html=True)

    # ---------------- Ataskaita vaistininkui ir CSV
    rep_html = build_report(
        [{"query": e.query, "recognized": " + ".join(display_name(s) for s in e.res.substances)
          or ("nėra duomenų bazėje" if e.res.status == "not_in_db" else "neatpažinta")}
         for e in entries],
        (t, d), [{"title": g.title, "text": g.text, "advice": g.advice} for g in groups],
        report_cards, notes, [e.query for e in unchecked])
    rep = pd.DataFrame([{
        "Medžiaga A": display_name(r.a), "Medžiaga B": display_name(r.b),
        "Sunkumas": LEVEL_LT.get(r.level, "Nėra duomenų"), "Šaltinis": SRC_TAG[r.source],
        "Kas gali nutikti": card_parts(r)[0] if r.level else "",
        "Ką daryti": card_parts(r)[1] if r.level else "",
        "Įspėjimai": " | ".join(r.cautions),
        "AI tikimybės": json.dumps({k: round(v, 3) for k, v in r.ai_probs.items()})
        if r.ai_probs else "",
    } for r in results])
    buf = io.StringIO()
    rep.to_csv(buf, index=False)
    st.write("")
    d1, d2, _ = st.columns([3, 2, 3])
    d1.download_button("🖨️ Ataskaita vaistininkui", rep_html.encode("utf-8"),
                       "saveiku_ataskaita.html", "text/html", type="primary", width="stretch",
                       help="Atsisiųskite, atidarykite ir atspausdinkite arba parodykite telefone.")
    d2.download_button("⬇️ CSV lentelė", buf.getvalue().encode("utf-8-sig"),
                       "saveiku_ataskaita.csv", "text/csv", width="stretch")


# ================================================================== TIKRINIMAS
with tab_check:
    opts = list(option_map())
    st.multiselect(
        "Ką vartojate? Įrašykite vaistą, papildą ar prekinį pavadinimą ir spauskite Enter",
        options=opts, key="items", accept_new_options=True, select_all=False, filter_mode="contains",
        placeholder="pvz., Nurofen, varfarinas, žuvų taukai…",
        help="Tinka lietuviški, angliški ir prekiniai pavadinimai, dozės nebūtinos. Jei programa "
             "preparato nežino, įrašykite sudėtį skliaustuose: Pavadinimas (magnis, vitaminas B6).")
    if ss["items"]:
        st.button("Išvalyti sąrašą", type="tertiary", on_click=_clear, icon=":material/close:")
    else:
        st.pills("Arba išbandykite pavyzdį:", list(EXAMPLES), key="example", on_change=_load_example)
    with st.expander("📋 Įklijuoti visą sąrašą iš karto"):
        st.text_area("Kiekvienas preparatas – naujoje eilutėje arba atskirtas kableliu",
                     key="paste", height=110, placeholder="Nurofen 400 mg\nVarfarinas\nŽuvų taukai")
        st.button("Pridėti į sąrašą", on_click=_add_pasted)

    if not ss["items"]:
        st.markdown("<div class='muted'>💡 Įrašykite ir papildus (vitaminus, mineralus, žolelių "
                    "preparatus), alkoholį, greipfrutų sultis – jie taip pat gali sąveikauti.</div>", unsafe_allow_html=True)
    elif len(ss["items"]) == 1:
        st.info("Įrašykite dar bent vieną preparatą – sąveikos tikrinamos automatiškai.")
        render_results()
    else:
        render_results()

    st.markdown("<div class='foot'>ℹ️ <b>Informacinis mokomasis įrankis</b> – nepakeičia gydytojo ar "
                "vaistininko konsultacijos. Nekeiskite ir nenutraukite paskirto gydymo vien "
                "remdamiesi šiais rezultatais.<br>🚑 Skubi pagalba: <b>112</b> · "
                "Apsinuodijimų informacija: <b>+370 5 236 2052</b></div>", unsafe_allow_html=True)


# ================================================================== MODELIS
with tab_model:
    mpath = os.path.join(ROOT, "reports", "metrics.json")
    if not os.path.exists(mpath):
        st.warning("Modelio ataskaita nerasta. Paleiskite `python -m src.train`.")
    else:
        with open(mpath, encoding="utf-8") as f:
            m = json.load(f)
        ds = m["dataset"]
        st.markdown("#### Ką daro AI modelis?")
        st.markdown(
            f"DDInter turi **{ds['unknown']:_}** porų, kurių sąveika užfiksuota, bet **sunkumas "
            "nenurodytas**. AI modelis (LightGBM) pagal vaistų ATC grupes, farmakologines klases, "
            "taisykles ir vaistų sąveikų istoriją prognozuoja tokių porų sunkumą. Mokyta su "
            f"**{ds['labeled']:_}** porų su žinomu sunkumu.".replace("_", " "))
        best = m["experiment_random_split"][m["best_model"]]
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Tikslumas (accuracy)", f"{best['accuracy']:.1%}")
        k2.metric("Macro F1", f"{best['f1_macro']:.3f}")
        k3.metric("Weighted F1", f"{best['f1_weighted']:.3f}")
        k4.metric("Macro F1 su naujais vaistais", f"{m['experiment_cold_drugs'][m['best_model_cold']]['f1_macro']:.3f}")
        if "calibration" in m:
            cal, pri = m["calibration"]["lightgbm"], m["calibration"]["prior_baseline"]
            st.markdown(
                f"**Tikimybių patikimumas.** Brier balas {cal['brier']:.3f} (bazinio – {pri['brier']:.3f}), "
                f"ECE {cal['ece']:.3f}: testo imtyje prognozuotos tikimybės gana gerai atitinka tikrus "
                "dažnius. Didelės rizikos klasei modelis šiek tiek per daug užtikrintas, mažos – per "
                "mažai. Svarbu: kalibravimas patikrintas porose su žinomu sunkumu; poroms, kurių "
                "sunkumas DDInter nenurodytas, patikimumas gali būti mažesnis.")
        with open(os.path.join(ROOT, "reports", "metrics_table.md"), encoding="utf-8") as f:
            st.markdown(f.read().replace("## ", "##### "))
        figs = [("01_klasiu_pasiskirstymas.png", "Klasių pasiskirstymas"),
                ("02_saveiku_skaicius.png", "Sąveikų skaičius vienam vaistui"),
                ("03_konfuzija_baseline.png", "Konfuzijos matrica: baseline"),
                ("04_konfuzija_lightgbm.png", "Konfuzijos matrica: LightGBM"),
                ("05_mokymosi_kreive.png", "Mokymosi kreivė"),
                ("06_modeliu_palyginimas.png", "Modelių palyginimas"),
                ("07_shap_svarbiausi.png", "Svarbiausi požymiai (SHAP)"),
                ("08_kalibravimas.png", "Tikimybių kalibravimas")]
        for i in range(0, len(figs), 2):
            cc = st.columns(2)
            for c, (f, cap) in zip(cc, figs[i:i + 2]):
                p = os.path.join(ROOT, "reports", "figures", f)
                if os.path.exists(p):
                    c.image(p, caption=cap, width="stretch")

# ================================================================== APIE
with tab_about:
    with open(os.path.join(ROOT, "docs", "apie.md"), encoding="utf-8") as f:
        st.markdown(f.read())
    if SRC:
        st.markdown("#### Duomenų versijos ir atsekamumas")
        dd = SRC["ddinter"]
        st.markdown(
            f"- **Duomenų bazė:** {dd['version']}\n"
            f"- **Gauta iš:** {dd['obtained_from']}, **atsisiųsta** {dd['retrieved_at']}\n"
            f"- **Naujesnė versija:** {dd['newer_version']}\n"
            f"- **Žinių bazė** (`src/knowledge.py`) atnaujinta {SRC['knowledge_base']['updated_at']}\n"
            f"- **Modelis** apmokytas {SRC['model'].get('trained_at', '–')} su "
            f"{SRC['model'].get('trained_on_pairs', '–')} porų")
        rows = [{"Failas": x["file"], "Eilučių": x["rows"], "SHA-256 (pradžia)": x["sha256"][:16] + "…"}
                for x in dd["raw_files"] + SRC["processed_files"]]
        with st.expander("Failų kontrolinės sumos (SHA-256)"):
            st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
            st.caption("Pilnos sumos – faile data/sources.json. Pagal jas galima patikrinti, ar duomenys "
                       "nepasikeitė.")
