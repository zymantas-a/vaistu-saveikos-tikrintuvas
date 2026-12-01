# 💊 Vaistų ir papildų sąveikų tikrintuvas

Programėlė pagal įvestą vaistų ir papildų sąrašą (lietuviškais, angliškais ar prekiniais
pavadinimais) nustato veikliąsias medžiagas, randa potencialiai pavojingus derinius ir
paaiškina galimus šalutinius poveikius. Kai informacijos nėra arba ji netiksli,
programėlė aiškiai įspėja naudotis atsargiai.

> ⚠️ **Informacinis mokomasis įrankis.** Jis nepakeičia gydytojo ar vaistininko konsultacijos.

![Pavyzdys](docs/screenshots/pavyzdys_1.png)

🎬 **Vaizdo demonstracija telefone (~90 s):** [docs/demo.mp4](docs/demo.mp4)

---

## Greitas paleidimas

```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py                                   # atsidaro http://localhost:8501
```

Apdoroti duomenys ir apmokytas modelis jau yra repozitorijoje. Norint viską atkurti nuo nulio:

```bash
python -m src.data_prep     # DDInter CSV -> data/processed/   (~5 s)
python -m src.train         # eksperimentai, grafikai, modelis   (~8 min)
python -m pytest -q         # 29 testai
python -m src.fetch_data    # ar šaltinio duomenys pasikeitė (nieko nekeičia)
```

Docker:

```bash
docker build -t saveikos . && docker run -p 8501:8501 saveikos
```

---

## 1. Projekto klasifikavimas (privalomas pradinis etapas)

| Kriterijus | Atsakymas | Poveikis sprendimams |
|---|---|---|
| Duomenų pobūdis | **Struktūruoti lenteliniai duomenys** (vaistų poros, ATC grupės) + trumpas **tekstas** (įvesti pavadinimai) | pandas, scikit-learn, LightGBM; tekstui – taisyklės ir neraiškusis palyginimas (rapidfuzz), sunkūs NLP modeliai nereikalingi |
| Duomenų šaltinis | **Atviras duomenų rinkinys** (DDInter) + nedidelis rankinis literatūros papildymas | Realių žmonių duomenys nerenkami, anonimizavimo nereikia |
| Realus laikas | **Ne griežtas**, bet interaktyvus (atsakas ≈ 0,02 s) | Lengvas medžių modelis, prognozė ~ms |
| Aparatūra | **Nėra** (grynai programinis) | – |
| Sprendimo kritiškumas | **Informacinis** (pataria) | Jokių automatinių veiksmų; visur įspėjimai ir nukreipimas pas specialistą |

## 2. Duomenys

| Šaltinis | Apimtis | Paskirtis |
|---|---|---|
| DDInter (v1 atsisiuntimai, 14 ATC failų) | 234 981 unikali pora, 1 971 medžiaga | Pagrindinė sąveikų bazė |
| ↳ su žinomu sunkumu | Major 39 082 · Moderate 143 748 · Minor 9 736 | AI modelio mokymas |
| ↳ sunkumas nežinomas („Unknown“) | 42 415 | AI modelio taikymas programėlėje |
| Rankinė žinių bazė (`src/knowledge.py`) | 46 rizikos klasės, 31 porinė taisyklė + 1 trijų vaistų taisyklė (su aprašymais ir šaltiniais), 249 LT pavadinimai, 133 prekiniai ir 41 buitinis pavadinimas | Paaiškinimai, LT atpažinimas |
| VLK Kompensuojamųjų vaistinių preparatų kainynas (2027 m. I pusm. projektas) | 3 071 eilutė → 1 682 prekiniai pavadinimai (1 516 susieti su 432 DDInter medžiagomis; 141 pavadinimo medžiagų DDInter nėra) | Lietuvos rinkos prekinių pavadinimų atpažinimas |
| Literatūros įrašai | Greipfrutų sultys (11 porų), kofermentas Q10 | Medžiagos, kurių DDInter neturi |

Valymas: dublikatų šalinimas, porų simetrizavimas (A,B)=(B,A), konfliktuojantiems
lygiams imamas griežčiausias. 1-o lygio ATC grupės išvedamos iš to, kuriuose ATC failuose
yra vaisto poros (žr. `src/data_prep.py`). Duomenų pasiskirstymas – `reports/figures/01_*.png`,
`02_*.png`. Klasės nesubalansuotos (Minor tik 5 %).

## 3. Sistemos architektūra

```
 Vartotojo tekstas ──► [matching.py]  valymas → tikslus/LT kamieno/fuzzy atitikmuo
                                       │ (EN, LT, prekiniai, buitiniai pavadinimai)
                                       ▼
                         Veikliųjų medžiagų sąrašas
                                       │
            ┌──────────────────────────┼─────────────────────────────┐
            ▼                          ▼                             ▼
   DDInter paieška             Taisyklės (features.py)       Sąrašo lygmens patikros
   (Major/Moderate/Minor)      šalutinis poveikis,           dvigubas dozavimas,
            │                  mechanizmas, patarimas        „trigubas smūgis“ inkstams
            ▼ jei „Unknown“
   LightGBM + SHAP (models/)
            │
            └──────────► [checker.py] įspėjimų generavimas ──► [app.py] Streamlit UI
```

| Failas | Paskirtis |
|---|---|
| `app.py` | Streamlit sąsaja (tikrinimas, modelio rezultatai, apie) |
| `src/data_prep.py` | DDInter → `data/processed/` |
| `src/knowledge.py` | Rizikos klasės, taisyklės, LT ir prekiniai pavadinimai |
| `src/import_vlk.py` | VLK kainynas → `data/vlk_brands.csv` (prekinis pavadinimas → medžiaga) |
| `src/report.py` | Spausdinama ataskaita vaistininkui |
| `src/matching.py` | Pavadinimų atpažinimas |
| `src/features.py` | Taisyklių variklis ir modelio požymiai |
| `src/train.py` | Eksperimentai, metrikos, grafikai, galutinis modelis |
| `src/checker.py` | Tikrinimo logika ir įspėjimai |
| `src/provenance.py` | Duomenų versijos ir SHA-256 sumos → `data/sources.json` |
| `src/fetch_data.py` | Patikrina, ar šaltinio duomenys pasikeitė (automatiniam atnaujinimui) |
| `src/quality_gate.py` | Kokybės vartai: ar naujas modelis ne prastesnis už senąjį |
| `.github/workflows/atnaujinimas.yml` | Mėnesinis automatinis atnaujinimas (GitHub Actions) |
| `tests/` | pytest testai |

## 4. Modelis

**Užduotis:** pagal vaistų poros požymius prognozuoti sąveikos sunkumą (3 klasės).

**Požymiai (104):** abiejų vaistų ATC grupės, farmakologinės rizikos klasės, suveikusios
taisyklės, vietinio vartojimo forma, papildo žymė ir vaisto „istorija“ (sąveikų skaičius,
Major/Minor dalis). Istorijos požymiai mokymo eilutėms skaičiuojami **out-of-fold** (5 dalys),
kad nebūtų tikslo nutekėjimo.

**Pasirinkimo pagrindimas** (pagal metodinių nurodymų hierarchiją): duomenų > 5000, bet jie
lenteliniai, todėl gilieji tinklai nėra pranašesni – pasirinktas gradientinio stiprinimo
modelis **LightGBM**. Hiperparametrai: `learning_rate=0.05`, `num_leaves=63`,
`min_child_samples=30`, `feature_fraction=0.8`, `bagging_fraction=0.8`, `lambda_l2=1`,
ankstyvas sustabdymas po 50 iteracijų be pagerėjimo (validacijos imtis – 10 % mokymo).
Paaiškinamumas: integruotas **TreeSHAP** (`pred_contrib=True`) – grafikas
`07_shap_svarbiausi.png` ir paaiškinimas kiekvienai prognozei programėlėje.
SHAP paaiškina, **kurie duomenų požymiai lėmė modelio prognozę**, bet tai nėra farmakologinis
sąveikos mechanizmas. Programėlėje tai atskirta: „AI paaiškinimas (ne farmakologinis
mechanizmas)“ ir „Galimas mechanizmas (pagal vaistų grupes)“ iš taisyklių.

## 5. Eksperimentai (Baseline vs Proposed)

Pilna lentelė: `reports/metrics_table.md`, `reports/metrics.json`.

**1 eksperimentas – atsitiktinis porų padalijimas 80/20**

| Modelis | Accuracy | F1 (macro) | F1 (weighted) | F1 Minor | F1 Major |
|---|---|---|---|---|---|
| B0: dažniausia klasė | 0.746 | 0.285 | 0.638 | 0.000 | 0.000 |
| B1: taisyklės | 0.752 | 0.307 | 0.653 | 0.000 | 0.064 |
| B2: logistinė regresija | 0.542 | 0.451 | 0.587 | 0.235 | 0.476 |
| **P: LightGBM** | **0.890** | **0.796** | **0.887** | **0.669** | **0.789** |
| P: LightGBM (subalansuoti svoriai) | 0.843 | 0.760 | 0.852 | 0.627 | 0.761 |

**2 eksperimentas – nauji vaistai** (10 % vaistų visai neįtraukti į mokymą): LightGBM
macro F1 **0.581** (accuracy 0.761), logistinė regresija 0.436.

**Tikimybių kalibravimas** (1 eksperimento testo imtis, grafikas `08_kalibravimas.png`):

| Rodiklis (mažiau – geriau) | LightGBM | Bazinis (klasių dažniai) |
|---|---|---|
| Brier balas | **0.162** | 0.399 |
| Log-loss | **0.281** | 0.693 |
| ECE | 0.017 | ≈0 |

Prognozuotos tikimybės gana gerai atitinka tikrus dažnius. Didelės rizikos klasei modelis
šiek tiek per daug užtikrintas (pvz., prognozė 75 % → tikras dažnis ~66 %), mažos rizikos –
per mažai. Bazinio modelio ECE ≈ 0 tik todėl, kad jis visada spėja tą pačią klasę su tikimybe,
lygia jos dažniui, todėl ECE vienas nėra pakankamas rodiklis ir vertinamas kartu su Brier balu.
**Ribotumas:** kalibravimas patikrintas porose su žinomu sunkumu; poroms, kurių sunkumas
DDInter nenurodytas (būtent jas prognozuoja programėlė), pasiskirstymas gali skirtis.
Programėlėje tikimybės vadinamos „statistiniu įverčiu, ne medicinine tikimybe“.

**Interpretacija.** Tikslumas (accuracy) čia klaidina: vien „Moderate“ spėjimas duoda 74,6 %,
todėl pagrindinė metrika yra **macro F1**. LightGBM ją pagerina beveik 3 kartus, palyginti su
B0. Svarbiausi požymiai – vaistų sąveikų istorija ir ATC grupės. Taisyklės (B1) kaip
klasifikatorius silpnos, nes suveikia tik ~4 % porų, tačiau kai jos numato „Major“, DDInter
sutampa 84 % atvejų, todėl jos naudingos paaiškinimams. Subalansuoti svoriai padidino Minor
recall, bet sumažino precision ir macro F1.

**Nesėkmės ir ribotumai**
- Su naujais vaistais modelis gerokai silpnesnis (0,58 vs 0,80) – jis daug „mokosi“ iš
  vaisto istorijos.
- Konkretus klaidos pavyzdys: *furozemidas + kalio chloridas* prognozuojamas kaip „Major“
  (99 %), nors kliniškai šis derinys dažnai skiriamas sąmoningai. Priežastis – kalio
  chloridas turi daug „Major“ sąveikų, ir modelis tai perkelia į šią porą. Todėl programėlėje
  kiekviena AI prognozė žymima „AI prognozė – naudokite atsargiai“.
- apie 42 % Minor porų klasifikuojamos kaip Moderate (konfuzijos matrica `04_*.png`).

## 6. Įspėjimų logika („naudoti atsargiai“)

| Situacija | Rodoma |
|---|---|
| Neatpažintas pavadinimas / medžiagos DDInter nėra (pvz., metamizolas) | ❌ / ⛔, sąveikos netikrintos |
| Apytikslis atpažinimas | 🟡 + laukelis atitikmeniui patvirtinti, pakeisti ar praleisti |
| Neaiškus įrašas | ❓ + pasiūlymų sąrašas (be pasirinkimo – netikrinamas) |
| Įvesta dozė | 💊 rodoma, bet į vertinimą neįtraukiama (DDInter neturi dozių duomenų) |
| Sąveika yra, bet sunkumo nustatyti nepavyko (pvz., modelis neįkeltas) | 🟣 „Sunkumas nenustatytas“ – jokia rizikos kategorija nepriskiriama |
| Sunkumą prognozavo AI | ⚠️ ženkliukas „AI prognozė“, tikimybės, SHAP |
| AI tikimybė < 60 % | ⚠️ „modelis nėra tikras“ |
| Sąveika tik pagal taisykles | ⚠️ „galima, o ne patvirtinta sąveika“ |
| DDInter ir taisyklės nesutaria | ⚠️ rodomas griežtesnis vertinimas |
| Nėra mechanizmo aprašymo | ⚠️ siūloma tikrinti pakuotės lapelyje / pas vaistininką |
| Dalyvauja papildas | ⚠️ įrodymai riboti |
| Poros duomenų nėra | ⚪ „tai NEREIŠKIA, kad derinys saugus“ |

## 7. Etika, sauga ir privatumas

- Asmens duomenys **nerenkami ir nesaugomi**; naudojami tik vieši duomenų rinkiniai.
- Sprendimo kritiškumas – **informacinis**: jokių automatinių veiksmų, nuolatinis
  priminimas kreiptis į specialistą, nurodyti pagalbos telefonai (112; VVKT apsinuodijimų
  informacija +370 5 236 2052).
- Rizika: vartotojas gali klaidingai interpretuoti „nėra duomenų“ kaip „saugu“ – todėl tai
  aiškiai paneigiama kiekviename rezultate.
- Komercinės uždaro kodo API nenaudojamos – viskas veikia neprisijungus (offline).

## 8. Ribotumai

DDInter v1 neturi mechanizmų tekstų; neįvertinamos dozės, amžius, inkstų ir kepenų funkcija;
dalies Lietuvoje dažnai skiriamų medžiagų DDInter v1 nėra (pvz., kandesartanas, moksonidinas, lerkanidipinas, gliklazidas, tirzepatidas – iš viso 77 kainyno medžiagos; programa jas atpažįsta ir aiškiai praneša, kad sąveikos netikrinamos); nekompensuojamų vaistų prekiniai pavadinimai atpažįstami tik iš rankinio sąrašo; atskirų
vaistų šalutiniai poveikiai (SIDER) neįtraukti – rodomi tik derinių galimi poveikiai;
ATC grupės išvestos netiesiogiai; naudojama DDInter v1, o ne naujesnė 2.0 versija.

**Duomenų atsekamumas.** Failas `data/sources.json` (generuojamas `python -m src.provenance`,
automatiškai po `src.train`) fiksuoja duomenų versiją, šaltinį, atsisiuntimo datą, kiekvieno
failo eilučių skaičių ir SHA-256 kontrolinę sumą, žinių bazės atnaujinimo datą (`KB_UPDATED`
faile `src/knowledge.py`) ir modelio mokymo datą. Ši informacija rodoma ir programėlėje.

## 8.1 Automatinis duomenų atnaujinimas (MLOps)

Projekte įdiegtas periodinis duomenų atnaujinimas su **kokybės vartais** ir **žmogaus
patvirtinimu** (`.github/workflows/atnaujinimas.yml`). Kiekvieno mėnesio 1 d. GitHub Actions:

1. atsisiunčia DDInter failus ir palygina jų SHA-256 sumas su `data/sources.json`
   (`src/fetch_data.py`). Jei niekas nepasikeitė, darbas baigiamas – modelis be reikalo nemokomas;
2. jei duomenys pasikeitė: paruošia duomenis, iš naujo apmoko modelį ir paleidžia testus;
3. **kokybės vartai** (`src/quality_gate.py`): macro F1 ≥ 0,75, accuracy ≥ 0,80, macro F1 nukrito
   ne daugiau kaip 0,02, Brier balas pablogėjo ne daugiau kaip 0,02, palyginti su ankstesniu modeliu;
4. jei vartai praeiti – sukuriamas **Pull Request** su metrikų palyginimu. Naujas modelis į
   programėlę patenka **tik žmogui jį peržiūrėjus ir patvirtinus** (Merge); tada Streamlit Cloud
   atsinaujina pats.

**Vienkartinis įjungimas GitHub'e:** *Settings → Actions → General → Workflow permissions*:
pažymėti **Read and write permissions** ir **Allow GitHub Actions to create and approve pull
requests**. Rankinis paleidimas: *Actions → Duomenų atnaujinimas → Run workflow* (galima pažymėti
„Apmokyti iš naujo net jei duomenys nepasikeitė“).

**VLK kainyno atnaujinimas (kas pusmetį, rankiniu būdu):** naują kainyno Excel failą įdėkite į `data/raw/vlk/` ir paleiskite `python -m src.import_vlk data/raw/vlk/<failas>.xlsx`. Modelio iš naujo mokyti nereikia – prekiniai pavadinimai jo požymiams įtakos neturi.

**Ko automatika nedaro:** papildomos žinių bazės (`src/knowledge.py` – LT ir prekiniai
pavadinimai, taisyklės) ji neatnaujina – tai daroma rankiniu būdu. DDInter atnaujinamas retai, o
naudojama kopija statiška, todėl dažniausiai rezultatas bus „pakeitimų nėra“. Perėjimui prie
DDInter 2.0 reikėtų pakeisti šaltinį `src/fetch_data.py` ir pritaikyti `src/data_prep.py`.

## 9. Literatūra

1. Xiong G. ir kt. DDInter: an online drug–drug interaction database towards improving clinical decision-making and patient safety. *Nucleic Acids Research*, 2022, 50(D1):D1200–D1207.
2. DDInter 2.0: an enhanced drug interaction resource with expanded data coverage, new interaction types, and improved user interface. *Nucleic Acids Research*, 2025, 53(D1):D1356.
3. Phansalkar S. ir kt. High-priority drug–drug interactions for use in electronic health records. *JAMIA*, 2012, 19(5):735–743.
4. Phansalkar S. ir kt. Criteria for assessing high-priority drug-drug interactions for clinical decision support in electronic health records. *BMC Med Inform Decis Mak*, 2013, 13:65.
5. Kuhn M. ir kt. The SIDER database of drugs and side effects. *Nucleic Acids Research*, 2016, 44(D1):D1075–D1079.
6. Bailey D.G. ir kt. Grapefruit–medication interactions: forbidden fruit or avoidable consequences? *CMAJ*, 2013, 185(4):309–316.
7. Ke G. ir kt. LightGBM: A Highly Efficient Gradient Boosting Decision Tree. *NeurIPS*, 2017.
8. Lundberg S.M., Lee S.-I. A Unified Approach to Interpreting Model Predictions (SHAP). *NeurIPS*, 2017.

## 10. Priedai

- GitHub: https://github.com/zymantas-a/vaistu-saveikos-tikrintuvas
- Ekrano nuotraukos: `docs/screenshots/`
- Visi grafikai: `reports/figures/`
