"""Rankiniu būdu sudaryta žinių bazė.

Turinys:
  * RISK_CLASSES  – farmakologinės rizikos klasės (kraujavimas, serotoninas, QT ...)
  * RULES         – taisyklės „klasė + klasė -> galimas šalutinis poveikis“
  * LT_NAMES      – DDInter (angliškas) pavadinimas -> lietuviškas pavadinimas
  * BRANDS        – Lietuvoje paplitę prekiniai pavadinimai -> veikliosios medžiagos
  * GENERIC_ALIASES – buitiniai pavadinimai („žuvų taukai“, „magnis“, „kava“ ...)
  * NOT_IN_DB     – populiarios LT medžiagos, kurių DDInter neturi
  * CURATED_PAIRS – papildomi literatūros įrašai (greipfrutų sultys, kofermentas Q10)

Visi vaistų pavadinimai rašomi TIKSLIAI taip, kaip DDInter (patikrinama testais).
Taisyklės yra supaprastintos ir skirtos PAAIŠKINTI galimą mechanizmą – jos
nepakeičia klinikinės duomenų bazės ir specialisto vertinimo.
"""
from __future__ import annotations

# Atnaujinkite datą, kai keičiate šį failą (rodoma programėlėje ir data/sources.json)
KB_UPDATED = "2026-11-30"

# --------------------------------------------------------------------------
# 1. Rizikos klasės
# --------------------------------------------------------------------------
_CALCIUM = ["Calcium acetate", "Calcium carbonate", "Calcium citrate", "Calcium gluconate",
            "Calcium lactate", "Calcium Phosphate", "Calcium glubionate anhydrous",
            "Calcium glucoheptonate", "Calcium glycerophosphate"]
_MAGNESIUM = ["Magnesium carbonate", "Magnesium chloride", "Magnesium citrate",
              "Magnesium gluconate", "Magnesium glycinate", "Magnesium hydroxide",
              "Magnesium oxide", "Magaldrate"]
_IRON = ["Iron", "Ferrous sulfate anhydrous", "Ferrous fumarate", "Ferrous gluconate",
         "Iron protein succinylate", "Tetraferric tricitrate decahydrate"]
_ZINC = ["Zinc acetate", "Zinc gluconate", "Zinc sulfate", "Zinc chloride"]

RISK_CLASSES: dict[str, dict] = {
    "anticoagulant": {
        "lt": "antikoaguliantai",
        "members": ["Warfarin", "Acenocoumarol", "Dicoumarol", "Anisindione", "Apixaban",
                    "Rivaroxaban", "Edoxaban", "Betrixaban", "Heparin", "Enoxaparin",
                    "Dalteparin", "Tinzaparin", "Fondaparinux", "Argatroban", "Bivalirudin",
                    "Desirudin", "Lepirudin", "Danaparoid", "Ardeparin"],
    },
    "antiplatelet": {
        "lt": "antiagregantai",
        "members": ["Acetylsalicylic acid", "Clopidogrel", "Prasugrel", "Ticagrelor",
                    "Ticlopidine", "Cilostazol", "Dipyridamole", "Vorapaxar", "Cangrelor",
                    "Eptifibatide", "Tirofiban", "Abciximab"],
    },
    "nsaid": {
        "lt": "NVNU (nesteroidiniai vaistai nuo uždegimo)",
        "members": ["Ibuprofen", "Naproxen", "Diclofenac", "Ketoprofen", "Ketorolac",
                    "Indomethacin", "Meloxicam", "Piroxicam", "Celecoxib", "Etodolac",
                    "Nabumetone", "Flurbiprofen", "Fenoprofen", "Mefenamic acid",
                    "Meclofenamic acid", "Sulindac", "Tolmetin", "Oxaprozin", "Diflunisal",
                    "Salsalate", "Rofecoxib", "Valdecoxib", "Phenylbutazone"],
    },
    "bleeding_supplement": {
        "lt": "papildai, galintys didinti kraujavimą",
        "members": ["Ginkgo biloba", "Garlic", "Omega-3 fatty acids", "Icosapent",
                    "Vitamin E", "Turmeric", "Ginger"],
    },
    "ssri_snri": {
        "lt": "SSRI/SNRI antidepresantai",
        "members": ["Citalopram", "Escitalopram", "Fluoxetine", "Fluvoxamine", "Paroxetine",
                    "Sertraline", "Venlafaxine", "Desvenlafaxine", "Duloxetine",
                    "Milnacipran", "Levomilnacipran", "Vilazodone", "Vortioxetine"],
    },
    "maoi": {
        "lt": "MAO inhibitoriai",
        "members": ["Phenelzine", "Tranylcypromine", "Isocarboxazid", "Selegiline",
                    "Rasagiline", "Linezolid", "Methylene blue", "Safinamide"],
    },
    "serotonergic": {
        "lt": "serotoninerginiai vaistai",
        "members": ["Citalopram", "Escitalopram", "Fluoxetine", "Fluvoxamine", "Paroxetine",
                    "Sertraline", "Venlafaxine", "Desvenlafaxine", "Duloxetine",
                    "Milnacipran", "Levomilnacipran", "Vilazodone", "Vortioxetine",
                    "Clomipramine", "Imipramine", "Amitriptyline", "Phenelzine",
                    "Tranylcypromine", "Isocarboxazid", "Selegiline", "Rasagiline",
                    "Linezolid", "Methylene blue", "Tramadol", "Tapentadol", "Meperidine",
                    "Methadone", "Fentanyl", "Dextromethorphan", "Sumatriptan", "Rizatriptan",
                    "Zolmitriptan", "Naratriptan", "Almotriptan", "Eletriptan", "Frovatriptan",
                    "Lasmiditan", "Lithium carbonate", "Buspirone", "Trazodone", "Nefazodone",
                    "Mirtazapine", "St. John's Wort", "Tryptophan", "Oxitriptan"],
    },
    "qt": {
        "lt": "QT intervalą ilginantys vaistai",
        "members": ["Amiodarone", "Dronedarone", "Sotalol", "Dofetilide", "Ibutilide",
                    "Quinidine", "Procainamide", "Disopyramide", "Haloperidol", "Droperidol",
                    "Thioridazine", "Pimozide", "Chlorpromazine", "Ziprasidone", "Citalopram",
                    "Escitalopram", "Methadone", "Clarithromycin", "Erythromycin",
                    "Azithromycin", "Levofloxacin", "Moxifloxacin", "Ciprofloxacin",
                    "Ondansetron", "Hydroxychloroquine", "Chloroquine", "Quinine",
                    "Halofantrine", "Arsenic trioxide", "Vandetanib", "Cisapride",
                    "Astemizole", "Terfenadine", "Bedaquiline", "Fluconazole", "Pentamidine"],
    },
    "opioid": {
        "lt": "opioidai",
        "members": ["Morphine", "Oxycodone", "Hydrocodone", "Hydromorphone", "Codeine",
                    "Fentanyl", "Tramadol", "Tapentadol", "Methadone", "Buprenorphine",
                    "Oxymorphone", "Meperidine", "Dihydrocodeine", "Diamorphine", "Sufentanil",
                    "Remifentanil", "Alfentanil", "Levorphanol", "Pentazocine", "Butorphanol",
                    "Nalbuphine", "Opium"],
    },
    "benzodiazepine": {
        "lt": "benzodiazepinai ir Z-vaistai",
        "members": ["Alprazolam", "Diazepam", "Lorazepam", "Clonazepam", "Midazolam",
                    "Triazolam", "Temazepam", "Oxazepam", "Chlordiazepoxide", "Clorazepic acid",
                    "Estazolam", "Flurazepam", "Nitrazepam", "Quazepam", "Halazepam",
                    "Clobazam", "Zolpidem", "Zopiclone", "Eszopiclone", "Zaleplon"],
    },
    "cns_depressant": {
        "lt": "CNS slopinančios medžiagos",
        "members": ["Phenobarbital", "Pentobarbital", "Secobarbital", "Butalbital",
                    "Amobarbital", "Butabarbital", "Gabapentin", "Pregabalin",
                    "Diphenhydramine", "Doxylamine", "Hydroxyzine", "Promethazine",
                    "Clemastine", "Baclofen", "Tizanidine", "Carisoprodol", "Cyclobenzaprine",
                    "Methocarbamol", "Ethanol", "Sodium oxybate", "Chloral hydrate",
                    "Meprobamate", "Quetiapine", "Olanzapine", "Mirtazapine", "Trazodone",
                    "Valerian", "Kava", "Dexmedetomidine", "Propofol"],
    },
    "hyperkalemia": {
        "lt": "kalio kiekį kraujyje didinančios medžiagos",
        "members": ["Captopril", "Enalapril", "Lisinopril", "Ramipril", "Perindopril",
                    "Quinapril", "Benazepril", "Fosinopril", "Moexipril", "Trandolapril",
                    "Losartan", "Valsartan", "Irbesartan", "Olmesartan", "Telmisartan",
                    "Eprosartan", "Azilsartan medoxomil", "Aliskiren", "Spironolactone",
                    "Eplerenone", "Amiloride", "Triamterene", "Potassium chloride",
                    "Potassium citrate", "Potassium bicarbonate", "Potassium gluconate",
                    "Potassium acetate", "Trimethoprim", "Cyclosporine", "Tacrolimus"],
    },
    "acei_arb": {
        "lt": "AKF inhibitoriai / sartanai",
        "members": ["Captopril", "Enalapril", "Lisinopril", "Ramipril", "Perindopril",
                    "Quinapril", "Benazepril", "Fosinopril", "Moexipril", "Trandolapril",
                    "Losartan", "Valsartan", "Irbesartan", "Olmesartan", "Telmisartan",
                    "Eprosartan", "Azilsartan medoxomil", "Aliskiren"],
    },
    "diuretic": {
        "lt": "diuretikai",
        "members": ["Furosemide", "Torasemide", "Bumetanide", "Etacrynic acid",
                    "Hydrochlorothiazide", "Chlorthalidone", "Indapamide", "Metolazone",
                    "Chlorothiazide", "Bendroflumethiazide", "Spironolactone", "Eplerenone",
                    "Amiloride", "Triamterene"],
    },
    "cyp3a4_inhibitor": {
        "lt": "CYP3A4 fermento inhibitoriai",
        "members": ["Clarithromycin", "Telithromycin", "Erythromycin", "Ketoconazole",
                    "Itraconazole", "Posaconazole", "Voriconazole", "Fluconazole",
                    "Ritonavir", "Cobicistat", "Indinavir", "Nelfinavir", "Saquinavir",
                    "Boceprevir", "Telaprevir", "Nefazodone", "Conivaptan", "Troleandomycin",
                    "Idelalisib", "Diltiazem", "Verapamil", "Grapefruit juice"],
    },
    "cyp3a4_inducer": {
        "lt": "CYP3A4 fermento induktoriai",
        "members": ["Rifampicin", "Rifabutin", "Rifapentine", "Carbamazepine", "Phenytoin",
                    "Fosphenytoin", "Phenobarbital", "Primidone", "St. John's Wort",
                    "Enzalutamide", "Apalutamide", "Mitotane", "Efavirenz", "Bosentan"],
    },
    "cyp3a4_substrate": {
        "lt": "per CYP3A4 metabolizuojami jautrūs vaistai",
        "members": ["Simvastatin", "Lovastatin", "Atorvastatin", "Midazolam", "Triazolam",
                    "Alprazolam", "Cyclosporine", "Tacrolimus", "Sirolimus", "Everolimus",
                    "Quetiapine", "Colchicine", "Ivabradine", "Ticagrelor", "Apixaban",
                    "Rivaroxaban", "Fentanyl", "Oxycodone", "Felodipine", "Nifedipine",
                    "Amlodipine", "Sildenafil", "Tadalafil", "Ibrutinib", "Lurasidone",
                    "Pimozide", "Ergotamine", "Dihydroergotamine", "Buspirone", "Eplerenone"],
    },
    "hormonal_contraceptive": {
        "lt": "hormoniniai kontraceptikai",
        "members": ["Ethinylestradiol", "Levonorgestrel", "Norethisterone", "Desogestrel",
                    "Drospirenone", "Etonogestrel", "Norgestimate", "Dienogest",
                    "Norelgestromin", "Norgestrel"],
    },
    "chelation_target": {
        "lt": "vaistai, kurių įsisavinimą mažina mineralai",
        "members": ["Levothyroxine", "Ciprofloxacin", "Levofloxacin", "Moxifloxacin",
                    "Ofloxacin", "Norfloxacin", "Gemifloxacin", "Delafloxacin", "Tetracycline",
                    "Doxycycline", "Minocycline", "Demeclocycline", "Omadacycline",
                    "Sarecycline", "Alendronic acid", "Risedronic acid", "Ibandronate",
                    "Etidronic acid", "Dolutegravir", "Bictegravir", "Raltegravir",
                    "Elvitegravir", "Penicillamine", "Eltrombopag", "Levodopa"],
    },
    "polyvalent_cation": {
        "lt": "kalcio, magnio, geležies, cinko, aliuminio preparatai",
        "members": _CALCIUM + _MAGNESIUM + _IRON + _ZINC + [
            "Aluminum hydroxide", "Sucralfate", "Lanthanum carbonate", "Sevelamer",
            "Bismuth subsalicylate"],
    },
    "statin": {
        "lt": "statinai (įskaitant raudonųjų mielių ryžių monakoliną K)",
        "members": ["Atorvastatin", "Rosuvastatin", "Simvastatin", "Pravastatin", "Lovastatin",
                    "Fluvastatin", "Pitavastatin", "Cerivastatin"],
    },
    "pde5": {
        "lt": "PDE5 inhibitoriai",
        "members": ["Sildenafil", "Tadalafil", "Vardenafil", "Avanafil"],
    },
    "nitrate": {
        "lt": "nitratai",
        "members": ["Nitroglycerin", "Isosorbide mononitrate", "Isosorbide dinitrate",
                    "Isosorbide", "Amyl Nitrite", "Nitroprusside"],
    },
    # --- Papildyta 2026-11-30: klasės, kad dažniems deriniams būtų konkretus aprašymas ---
    "potassium_wasting_diuretic": {
        "lt": "kalį šalinantys diuretikai (kilpiniai ir tiazidiniai)",
        "members": ["Furosemide", "Torasemide", "Bumetanide", "Etacrynic acid",
                    "Hydrochlorothiazide", "Chlorthalidone", "Indapamide", "Metolazone",
                    "Chlorothiazide", "Bendroflumethiazide"],
    },
    "potassium_sparing": {
        "lt": "kalio papildai ir kalį tausojantys diuretikai",
        "members": ["Potassium chloride", "Potassium citrate", "Potassium bicarbonate",
                    "Potassium gluconate", "Potassium acetate", "Spironolactone",
                    "Eplerenone", "Amiloride", "Triamterene"],
    },
    "potassium_supplement": {
        "lt": "kalio papildai",
        "members": ["Potassium chloride", "Potassium citrate", "Potassium bicarbonate",
                    "Potassium gluconate", "Potassium acetate"],
    },
    "acid_suppressant": {
        "lt": "skrandžio rūgštingumą mažinantys vaistai (PSI, H2 blokatoriai)",
        "members": ["Omeprazole", "Esomeprazole", "Pantoprazole", "Lansoprazole",
                    "Dexlansoprazole", "Rabeprazole", "Famotidine", "Ranitidine",
                    "Cimetidine", "Nizatidine"],
    },
    "acid_dependent": {
        "lt": "vaistai, kurių įsisavinimui reikia rūgščios skrandžio terpės",
        "members": ["Iron", "Ferrous sulfate anhydrous", "Ferrous fumarate", "Ferrous gluconate",
                    "Iron protein succinylate", "Levothyroxine", "Ketoconazole",
                    "Itraconazole", "Atazanavir", "Rilpivirine"],
    },
    "calcium_salt": {
        "lt": "kalcio preparatai",
        "members": ["Calcium acetate", "Calcium carbonate", "Calcium citrate",
                    "Calcium gluconate", "Calcium lactate", "Calcium Phosphate",
                    "Calcium glubionate anhydrous", "Calcium glucoheptonate",
                    "Calcium glycerophosphate"],
    },
    "iron_salt": {
        "lt": "geležies preparatai",
        "members": ["Iron", "Ferrous sulfate anhydrous", "Ferrous fumarate", "Ferrous gluconate",
                    "Iron protein succinylate", "Tetraferric tricitrate decahydrate"],
    },
    "oral_anticoagulant": {
        "lt": "geriamieji antikoaguliantai",
        "members": ["Warfarin", "Acenocoumarol", "Dicoumarol", "Apixaban", "Rivaroxaban",
                    "Edoxaban"],
    },    "vka": {"lt": "vitamino K antagonistai (varfarinas)",
            "members": ["Warfarin", "Acenocoumarol", "Dicoumarol"]},
    "vka_potentiator": {
        "lt": "varfarino poveikį stiprinantys vaistai",
        "members": ["Amiodarone", "Dronedarone", "Clarithromycin", "Erythromycin",
                    "Ciprofloxacin", "Levofloxacin", "Moxifloxacin", "Fluconazole",
                    "Miconazole", "Metronidazole", "Sulfamethoxazole"],
    },
    "paracetamol": {"lt": "paracetamolis", "members": ["Acetaminophen"]},
    "ethanol": {"lt": "alkoholis", "members": ["Ethanol"]},
    "metformin": {"lt": "metforminas", "members": ["Metformin"]},
    "clopidogrel": {"lt": "klopidogrelis", "members": ["Clopidogrel"]},
    "cyp2c19_ppi": {"lt": "omeprazolas, esomeprazolas", "members": ["Omeprazole", "Esomeprazole"]},
    "ace_inhibitor": {
        "lt": "AKF inhibitoriai",
        "members": ["Captopril", "Enalapril", "Lisinopril", "Ramipril", "Perindopril",
                    "Quinapril", "Benazepril", "Fosinopril", "Moexipril", "Trandolapril"],
    },
    "allopurinol": {"lt": "alopurinolis", "members": ["Allopurinol"]},
    "simva_lova": {"lt": "simvastatinas, lovastatinas", "members": ["Simvastatin", "Lovastatin"]},
    "simva_limit": {
        "lt": "vaistai, su kuriais ribojama simvastatino dozė",
        "members": ["Amlodipine", "Amiodarone", "Dronedarone", "Ranolazine"],
    },
    "digoxin": {"lt": "digoksinas", "members": ["Digoxin"]},
    "digoxin_raiser": {
        "lt": "digoksino koncentraciją didinantys vaistai",
        "members": ["Amiodarone", "Dronedarone", "Clarithromycin", "Erythromycin", "Verapamil",
                    "Quinidine", "Itraconazole"],
    },
    "fluoroquinolone": {
        "lt": "fluorochinolonai",
        "members": ["Ciprofloxacin", "Levofloxacin", "Moxifloxacin", "Ofloxacin", "Norfloxacin"],
    },
    "systemic_corticosteroid": {
        "lt": "sisteminiai kortikosteroidai",
        "members": ["Prednisolone", "Prednisone", "Methylprednisolone", "Dexamethasone",
                    "Hydrocortisone", "Betamethasone"],
    },
}

# --------------------------------------------------------------------------
# 2. Taisyklės (porinės). level – numatytas sunkumas, jei DDInter įrašo nėra.
# --------------------------------------------------------------------------
RULES: list[dict] = [
    {"id": "bleeding_major", "a": ["anticoagulant"],
     "b": ["anticoagulant", "antiplatelet", "nsaid"], "level": "Major",
     "effect": "Padidėjusi kraujavimo rizika (įskaitant virškinamojo trakto ir vidinį kraujavimą).",
     "mechanism": "Abi medžiagos veikia kraujo krešėjimą skirtingais keliais – poveikis sumuojasi.",
     "advice": "Venkite derinio be gydytojo nurodymo; stebėkite kraujavimo požymius (mėlynės, juodos išmatos)."},
    {"id": "bleeding_moderate", "a": ["antiplatelet", "nsaid"], "b": ["antiplatelet", "nsaid"],
     "level": "Moderate",
     "effect": "Didesnė kraujavimo ir skrandžio gleivinės pažeidimo rizika.",
     "mechanism": "Trombocitų funkcijos slopinimas ir skrandžio gleivinės pažeidimas sumuojasi.",
     "advice": "Nevartokite dviejų NVNU kartu; jei skirta, aptarkite skrandžio apsaugą su gydytoju."},
    {"id": "bleeding_supp", "a": ["anticoagulant", "antiplatelet", "nsaid"],
     "b": ["bleeding_supplement", "ssri_snri"], "level": "Moderate",
     "effect": "Galimai padidėjusi kraujavimo rizika.",
     "mechanism": "Medžiaga gali silpninti trombocitų funkciją (papildams įrodymai riboti).",
     "advice": "Pasakykite gydytojui apie vartojamus papildus, ypač prieš operacijas."},
    {"id": "serotonin_major", "a": ["maoi"], "b": ["serotonergic"], "level": "Major",
     "effect": "Serotonino sindromas: sujaudinimas, karščiavimas, raumenų trūkčiojimas, tachikardija.",
     "mechanism": "MAO inhibitorius slopina serotonino skaidymą, kita medžiaga didina jo kiekį.",
     "advice": "Paprastai derinys draudžiamas – būtina gydytojo konsultacija."},
    {"id": "serotonin", "a": ["serotonergic"], "b": ["serotonergic"], "level": "Moderate",
     "effect": "Serotonino sindromo rizika (prakaitavimas, drebulys, sumišimas, karščiavimas).",
     "mechanism": "Abi medžiagos didina serotonino aktyvumą centrinėje nervų sistemoje.",
     "advice": "Pajutę minėtus simptomus, nedelsdami kreipkitės į gydytoją."},
    {"id": "qt", "a": ["qt"], "b": ["qt"], "level": "Moderate",
     "effect": "QT intervalo pailgėjimas, pavojingų širdies ritmo sutrikimų (torsades de pointes) rizika.",
     "mechanism": "Abi medžiagos lėtina širdies repoliarizaciją – poveikis sumuojasi.",
     "advice": "Gali reikėti EKG stebėsenos; ypač atsargiai esant mažam kalio ar magnio kiekiui."},
    {"id": "opioid_benzo", "a": ["opioid"], "b": ["benzodiazepine"], "level": "Major",
     "effect": "Stiprus mieguistumas, kvėpavimo slopinimas, koma, mirties rizika.",
     "mechanism": "Abi grupės slopina centrinę nervų sistemą ir kvėpavimo centrą.",
     "advice": "Derinti tik griežtai prižiūrint gydytojui; nevartoti alkoholio."},
    {"id": "cns", "a": ["opioid", "benzodiazepine", "cns_depressant"],
     "b": ["opioid", "benzodiazepine", "cns_depressant"], "level": "Moderate",
     "effect": "Padidėjęs mieguistumas, galvos svaigimas, sutrikusi koordinacija, griuvimų rizika.",
     "mechanism": "Centrinės nervų sistemos slopinimas sumuojasi.",
     "advice": "Nevairuokite, kol nežinote, kaip derinys veikia; venkite alkoholio."},
    {"id": "hyperkalemia", "a": ["hyperkalemia"], "b": ["hyperkalemia"], "level": "Moderate",
     "effect": "Hiperkalemija (per didelis kalio kiekis) – raumenų silpnumas, širdies ritmo sutrikimai.",
     "mechanism": "Abi medžiagos mažina kalio išsiskyrimą arba jį papildo.",
     "advice": "Reguliariai tikrinkite kalio kiekį kraujyje; nevartokite kalio papildų savavališkai."},
    {"id": "cyp_inhib", "a": ["cyp3a4_inhibitor"], "b": ["cyp3a4_substrate"], "level": "Moderate",
     "effect": "Padidėjusi vaisto koncentracija ir šalutinis poveikis (pvz., statinams – raumenų pažeidimas).",
     "mechanism": "CYP3A4 inhibitorius lėtina kito vaisto metabolizmą kepenyse.",
     "advice": "Gali reikėti keisti dozę ar vaistą – pasitarkite su gydytoju."},
    {"id": "cyp_induc", "a": ["cyp3a4_inducer"], "b": ["cyp3a4_substrate", "hormonal_contraceptive"],
     "level": "Moderate",
     "effect": "Sumažėjęs vaisto veiksmingumas (pvz., kontracepcijos nesėkmė, atmetimo reakcija).",
     "mechanism": "CYP3A4 induktorius pagreitina kito vaisto skaidymą.",
     "advice": "Gali reikėti papildomos kontracepcijos ar dozės keitimo – pasitarkite su gydytoju."},
    {"id": "chelation", "a": ["polyvalent_cation"], "b": ["chelation_target"], "level": "Moderate",
     "effect": "Sumažėjęs vaisto įsisavinimas ir poveikis.",
     "mechanism": "Mineralai virškinamajame trakte suriša vaistą į sunkiai įsisavinamus junginius.",
     "advice": "Vartokite atskirai – dažniausiai su 2–4 val. pertrauka (tiksliai – pakuotės lapelyje)."},
    {"id": "statin_dup", "a": ["statin"], "b": ["statin"], "level": "Major",
     "effect": "Dviguba statinų dozė – raumenų pažeidimo (miopatijos, rabdomiolizės) ir kepenų pažeidimo rizika.",
     "mechanism": "Abi medžiagos slopina tą patį fermentą (HMG-KoA reduktazę) – vienos grupės vaistai dubliuojasi.",
     "advice": "Paprastai du statinai kartu nevartojami. Raudonųjų mielių ryžių papildų nevartokite su paskirtu statinu be gydytojo žinios."},
    {"id": "pde5_nitrate", "a": ["pde5"], "b": ["nitrate"], "level": "Major",
     "effect": "Staigus ir pavojingas kraujospūdžio kritimas, alpimas.",
     "mechanism": "Abi grupės plečia kraujagysles per cGMP kelią – poveikis stipriai sustiprėja.",
     "advice": "Derinys draudžiamas."},
    # --- Papildyta 2026-11-30 ---
    {"id": "nsaid_bp", "a": ["nsaid"], "b": ["acei_arb", "diuretic"], "level": "Moderate",
     "effect": "Silpnesnis kraujospūdį mažinančio ar šlapimą varančio vaisto poveikis; "
               "didesnė inkstų pažeidimo rizika (ypač senyviems, esant skysčių trūkumui).",
     "mechanism": "NVNU slopina prostaglandinų gamybą inkstuose – organizmas sulaiko natrį ir "
                  "vandenį, mažėja inkstų kraujotaka.",
     "advice": "Trumpam skausmui malšinti, jei tinka, rinkitės paracetamolį. Jei NVNU būtini – "
               "kuo trumpiau, gerkite pakankamai skysčių, stebėkite kraujospūdį.",
     "source": "Ibuprofeno, diklofenako ir AKF inhibitorių preparatų charakteristikų santraukos; "
               "BNF (Interactions)."},
    {"id": "acei_diuretic", "a": ["acei_arb"], "b": ["potassium_wasting_diuretic"],
     "level": "Moderate",
     "effect": "Stipresnis kraujospūdžio sumažėjimas, ypač gydymo pradžioje ar padidinus dozę – "
               "galvos svaigimas, silpnumas atsistojus; gali keistis elektrolitų ir inkstų rodikliai.",
     "mechanism": "Abu vaistai mažina kraujospūdį skirtingais keliais; diuretiko sukeltas skysčių "
                  "netekimas sustiprina AKF inhibitoriaus ar sartano poveikį.",
     "advice": "Tai dažnas ir dažniausiai tikslingas derinys – nenutraukite gydymo. Atsistokite "
               "lėtai, sekite kraujospūdį; gydytojas paprastai skiria kraujo tyrimus.",
     "source": "AKF inhibitorių ir sartanų preparatų charakteristikų santraukos; BNF (Interactions)."},
    {"id": "diuretic_potassium", "a": ["potassium_wasting_diuretic"], "b": ["potassium_supplement"],
     "level": "Moderate",
     "effect": "Kalio kiekis kraujyje gali svyruoti: diuretikas kalį šalina, papildas – papildo.",
     "mechanism": "Kilpiniai ir tiazidiniai diuretikai didina kalio išsiskyrimą su šlapimu, todėl "
                  "kalio papildas dažnai skiriamas kartu sąmoningai.",
     "advice": "Vartokite tiksliai taip, kaip paskirta; kalio papildų savavališkai nepradėkite ir "
               "nedidinkite. Reguliariai tikrinkite kalio kiekį kraujyje.",
     "source": "Furozemido ir kalio chlorido preparatų charakteristikų santraukos."},
    {"id": "nsaid_potassium", "a": ["nsaid"], "b": ["potassium_sparing"], "level": "Moderate",
     "effect": "Gali padidėti kalio kiekis kraujyje (hiperkalemija) ir suprastėti inkstų funkcija.",
     "mechanism": "NVNU mažina inkstų kraujotaką ir aldosterono poveikį, todėl kalis prasčiau "
                  "šalinamas iš organizmo.",
     "advice": "Venkite ilgalaikio NVNU vartojimo; jei būtina – tikrinkite kalio kiekį ir inkstų "
               "rodiklius kraujyje.",
     "source": "Spironolaktono ir NVNU preparatų charakteristikų santraukos; BNF (Interactions)."},
    {"id": "acid_absorption", "a": ["acid_suppressant"], "b": ["acid_dependent"],
     "level": "Moderate",
     "effect": "Gali sumažėti geležies, levotiroksino ar kito vaisto įsisavinimas – jis gali veikti "
               "silpniau (pvz., lieka mažakraujystė ar pakinta skydliaukės rodikliai).",
     "mechanism": "Šie vaistai įsisavinami geriau rūgščioje skrandžio terpėje, o PSI ir H2 "
                  "blokatoriai rūgštingumą mažina.",
     "advice": "Ilgai vartojant kartu, gydytojas gali patikrinti atitinkamus kraujo rodiklius "
               "(hemoglobiną, feritiną, TSH). Dozės savavališkai nekeiskite.",
     "source": "Levotiroksino (Euthyrox) ir geležies preparatų charakteristikų santraukos."},
    {"id": "calcium_iron", "a": ["calcium_salt"], "b": ["iron_salt"], "level": "Moderate",
     "effect": "Kalcis sumažina geležies įsisavinimą – geležies preparatas gali veikti silpniau.",
     "mechanism": "Vartojami kartu, kalcis ir geležis konkuruoja dėl įsisavinimo žarnyne.",
     "advice": "Vartokite atskirai – su bent 2 val. pertrauka (tiksliai – pakuotės lapelyje).",
     "source": "Geležies preparatų charakteristikų santraukos."},
    {"id": "inducer_anticoag", "a": ["cyp3a4_inducer"], "b": ["oral_anticoagulant"],
     "level": "Major",
     "effect": "Silpnesnis antikoaguliacinis poveikis – didesnė trombų ir insulto rizika; staiga "
               "nutraukus induktorių (pvz., jonažolę), varfarino poveikis gali per daug sustiprėti.",
     "mechanism": "Induktorius pagreitina antikoagulianto skaidymą kepenyse (CYP fermentai, "
                  "P-glikoproteinas), todėl kraujyje jo lieka mažiau.",
     "advice": "Jonažolės ir kitų induktorių su antikoaguliantais venkite. Jei jau vartojate – "
               "staiga nenutraukite, pasitarkite su gydytoju (gali reikėti INR kontrolės).",
     "source": "MHRA/CSM įspėjimas dėl jonažolės (2000); apiksabano ir rivaroksabano preparatų "
               "charakteristikų santraukos."},
    {"id": "vka_potentiation", "a": ["vka"], "b": ["vka_potentiator"], "level": "Major",
     "effect": "Stipresnis varfarino poveikis (didėja INR) – kraujavimo rizika.",
     "mechanism": "Šie vaistai lėtina varfarino skaidymą kepenyse (CYP2C9/CYP3A4) arba keičia "
                  "žarnyno bakterijų gaminamo vitamino K kiekį.",
     "advice": "Pradedant ar baigiant gydymą šiuo vaistu, dažniau tikrinkite INR; stebėkite "
               "kraujavimo požymius. Gydytojas gali sumažinti varfarino dozę.",
     "source": "Varfarino preparatų charakteristikų santrauka; BNF (Interactions)."},
    {"id": "vka_paracetamol", "a": ["vka"], "b": ["paracetamol"], "level": "Moderate",
     "effect": "Reguliariai kelias dienas vartojant paracetamolį, gali padidėti INR ir "
               "kraujavimo rizika.",
     "mechanism": "Paracetamolio metabolitai gali trikdyti nuo vitamino K priklausomų krešėjimo "
                  "faktorių gamybą.",
     "advice": "Pavienės paracetamolio dozės paprastai saugios ir dažnai rekomenduojamos vietoje "
               "NVNU. Vartojant reguliariai – pasakykite gydytojui, gali reikėti patikrinti INR.",
     "source": "Varfarino preparatų charakteristikų santrauka; Stockley's Drug Interactions."},
    {"id": "ethanol_paracetamol", "a": ["ethanol"], "b": ["paracetamol"], "level": "Moderate",
     "effect": "Didesnė kepenų pažeidimo rizika, ypač reguliariai vartojant alkoholį.",
     "mechanism": "Alkoholis skatina toksiško paracetamolio metabolito susidarymą ir mažina "
                  "kepenų apsaugines atsargas (glutationą).",
     "advice": "Nevartokite alkoholio su paracetamoliu; jei alkoholį vartojate reguliariai, "
               "pasitarkite dėl saugios paros dozės.",
     "source": "Paracetamolio preparatų charakteristikų santraukos."},
    {"id": "ethanol_metformin", "a": ["ethanol"], "b": ["metformin"], "level": "Moderate",
     "effect": "Didesnė pieno rūgšties acidozės ir hipoglikemijos rizika.",
     "mechanism": "Alkoholis trikdo pieno rūgšties šalinimą kepenyse ir sustiprina gliukozės "
                  "kiekio kraujyje mažėjimą.",
     "advice": "Venkite didesnio alkoholio kiekio; ypač nevartokite jo badaujant.",
     "source": "Metformino preparatų charakteristikų santraukos."},
    {"id": "clopidogrel_ppi", "a": ["clopidogrel"], "b": ["cyp2c19_ppi"], "level": "Moderate",
     "effect": "Silpnesnis klopidogrelio poveikis – didesnė trombozės rizika.",
     "mechanism": "Omeprazolas ir esomeprazolas slopina CYP2C19 fermentą, kuris klopidogrelį "
                  "paverčia veikliąja forma.",
     "advice": "Paprastai rekomenduojama kito PSI (pvz., pantoprazolo) – pasitarkite su gydytoju.",
     "source": "EMA: klopidogrelio preparato charakteristikų santrauka (Plavix)."},
    {"id": "ace_allopurinol", "a": ["ace_inhibitor"], "b": ["allopurinol"], "level": "Moderate",
     "effect": "Didesnė padidėjusio jautrumo reakcijų (bėrimo) ir leukocitų sumažėjimo rizika, "
               "ypač esant sutrikusiai inkstų funkcijai.",
     "mechanism": "Tikslus mechanizmas neaiškus; aprašyti pavieniai sunkių reakcijų atvejai.",
     "advice": "Pastebėję bėrimą, karščiavimą ar dažnas infekcijas, kreipkitės į gydytoją.",
     "source": "Kaptoprilio ir alopurinolio preparatų charakteristikų santraukos."},
    {"id": "simva_limit", "a": ["simva_lova"], "b": ["simva_limit"], "level": "Moderate",
     "effect": "Didesnė simvastatino koncentracija – raumenų pažeidimo (miopatijos) rizika.",
     "mechanism": "Vaistas lėtina simvastatino skaidymą (CYP3A4).",
     "advice": "Vartojant kartu, simvastatino dozė paprastai ribojama (pvz., ne daugiau kaip "
               "20 mg su amlodipinu ar amiodaronu). Raumenų skausmą ar silpnumą praneškite gydytojui.",
     "source": "FDA (2011) simvastatino dozavimo rekomendacijos; simvastatino preparatų "
               "charakteristikų santraukos."},
    {"id": "digoxin_raise", "a": ["digoxin"], "b": ["digoxin_raiser"], "level": "Major",
     "effect": "Padidėjusi digoksino koncentracija – apsinuodijimo požymiai (pykinimas, regėjimo "
               "sutrikimai, lėtas ar nereguliarus pulsas).",
     "mechanism": "Šie vaistai slopina P-glikoproteiną ir mažina digoksino šalinimą.",
     "advice": "Paprastai mažinama digoksino dozė ir tikrinama jo koncentracija kraujyje – "
               "pasitarkite su gydytoju.",
     "source": "Digoksino preparatų charakteristikų santrauka; BNF (Interactions)."},
    {"id": "hypokalemia_qt", "a": ["potassium_wasting_diuretic"], "b": ["qt"], "level": "Moderate",
     "effect": "Diuretiko sukeltas kalio ar magnio trūkumas didina pavojingų širdies ritmo "
               "sutrikimų riziką.",
     "mechanism": "Mažas kalio kiekis papildomai ilgina QT intervalą.",
     "advice": "Reguliariai tikrinkite kalio ir magnio kiekį kraujyje; esant širdies plakimui ar "
               "alpimui – skubiai kreipkitės į gydytoją.",
     "source": "Amiodarono ir diuretikų preparatų charakteristikų santraukos."},
    {"id": "fq_steroid", "a": ["fluoroquinolone"], "b": ["systemic_corticosteroid"],
     "level": "Moderate",
     "effect": "Didesnė sausgyslių uždegimo ir plyšimo rizika (ypač vyresniems nei 60 m.).",
     "mechanism": "Abu vaistai neigiamai veikia sausgyslių audinį – rizika sumuojasi.",
     "advice": "Pajutę skausmą ar patinimą sausgyslės srityje (dažniausiai ties kulnu), nutraukite "
               "fizinį krūvį ir kreipkitės į gydytoją.",
     "source": "EMA (2018) fluorochinolonų saugumo įspėjimas."},
]

# Daugiavaistė taisyklė: „trigubas smūgis“ inkstams.
TRIPLE_WHAMMY = {
    "id": "triple_whammy", "classes": ["nsaid", "acei_arb", "diuretic"], "level": "Major",
    "effect": "Ūminio inkstų pažeidimo rizika („trigubas smūgis“).",
    "mechanism": "NVNU, AKF inhibitorius/sartanas ir diuretikas kartu sumažina inkstų kraujotaką.",
    "advice": "Venkite NVNU vartojant šiuos vaistus; jei būtina – stebėkite inkstų funkciją.",
}

# --------------------------------------------------------------------------
# 3. Papildomi literatūros įrašai (medžiagos, kurių DDInter v1 neturi)
# --------------------------------------------------------------------------
EXTRA_SUBSTANCES = {
    "Grapefruit juice": {"lt": "Greipfrutų sultys", "kind": "maistas"},
    "Coenzyme Q10": {"lt": "Kofermentas Q10", "kind": "papildas"},
}
CURATED_SOURCE_GRAPEFRUIT = ("Bailey DG ir kt. Grapefruit–medication interactions. CMAJ 2013;185(4):309–316; "
                             "FDA: Grapefruit Juice and Some Drugs Don't Mix")
CURATED_PAIRS: list[dict] = [
    {"a": "Acetaminophen", "b": "Tramadol", "level": "Minor",
     "source": "Tramadolio ir paracetamolio fiksuotos kombinacijos (pvz., Zaldiar) preparato "
               "charakteristikų santrauka",
     "effect": "Kliniškai reikšmingos sąveikos nėra – šie vaistai gaminami ir kaip vienas "
               "kombinuotas preparatas.",
     "mechanism": "Skausmą malšina skirtingais mechanizmais, todėl derinami tikslingai.",
     "advice": "Neviršykite bendros paracetamolio paros dozės, jei vartojate ir kitų jo turinčių vaistų."},
    *[{"a": "Grapefruit juice", "b": d, "level": lvl, "source": CURATED_SOURCE_GRAPEFRUIT,
       "effect": "Padidėjusi vaisto koncentracija kraujyje ir šalutinis poveikis.",
       "mechanism": "Greipfrutų furanokumarinai slopina žarnyno CYP3A4."}
      for d, lvl in [("Simvastatin", "Major"), ("Lovastatin", "Major"), ("Atorvastatin", "Moderate"),
                     ("Felodipine", "Moderate"), ("Nifedipine", "Moderate"), ("Cyclosporine", "Moderate"),
                     ("Tacrolimus", "Moderate"), ("Amiodarone", "Moderate"), ("Midazolam", "Moderate"),
                     ("Triazolam", "Moderate"), ("Buspirone", "Moderate")]],
    {"a": "Coenzyme Q10", "b": "Warfarin", "level": "Moderate",
     "source": "NCCIH: Coenzyme Q10 (informacinis lapas)",
     "effect": "Galimai susilpnėjęs antikoaguliacinis poveikis (INR pokyčiai).",
     "mechanism": "Struktūriškai panašus į vitaminą K; tikslus mechanizmas neaiškus."},
]

# --------------------------------------------------------------------------
# 4. Lietuviški pavadinimai (DDInter pavadinimas -> LT)
# --------------------------------------------------------------------------
LT_NAMES: dict[str, str] = {
    # Skausmas, uždegimas
    "Acetaminophen": "Paracetamolis", "Acetylsalicylic acid": "Acetilsalicilo rūgštis",
    "Ibuprofen": "Ibuprofenas", "Naproxen": "Naproksenas", "Diclofenac": "Diklofenakas",
    "Ketoprofen": "Ketoprofenas", "Meloxicam": "Meloksikamas", "Celecoxib": "Celekoksibas",
    "Indomethacin": "Indometacinas", "Ketorolac": "Ketorolakas",
    "Tramadol": "Tramadolis", "Morphine": "Morfinas", "Oxycodone": "Oksikodonas",
    "Codeine": "Kodeinas", "Fentanyl": "Fentanilis", "Methadone": "Metadonas",
    "Buprenorphine": "Buprenorfinas", "Tapentadol": "Tapentadolis", "Naloxone": "Naloksonas",
    # Kraujo krešėjimas
    "Warfarin": "Varfarinas", "Acenocoumarol": "Acenokumarolis", "Apixaban": "Apiksabanas",
    "Rivaroxaban": "Rivaroksabanas", "Edoxaban": "Edoksabanas", "Heparin": "Heparinas",
    "Enoxaparin": "Enoksaparinas", "Clopidogrel": "Klopidogrelis", "Ticagrelor": "Tikagreloras",
    "Prasugrel": "Prasugrelis",
    # Širdis, kraujagyslės
    "Amlodipine": "Amlodipinas", "Nifedipine": "Nifedipinas", "Felodipine": "Felodipinas",
    "Diltiazem": "Diltiazemas", "Verapamil": "Verapamilis", "Metoprolol": "Metoprololis",
    "Bisoprolol": "Bisoprololis", "Nebivolol": "Nebivololis", "Carvedilol": "Karvedilolis",
    "Atenolol": "Atenololis", "Propranolol": "Propranololis", "Enalapril": "Enalaprilis",
    "Lisinopril": "Lizinoprilis", "Ramipril": "Ramiprilis", "Perindopril": "Perindoprilis",
    "Captopril": "Kaptoprilis", "Quinapril": "Kvinaprilis", "Losartan": "Losartanas",
    "Valsartan": "Valsartanas", "Telmisartan": "Telmisartanas", "Irbesartan": "Irbesartanas",
    "Olmesartan": "Olmesartanas", "Hydrochlorothiazide": "Hidrochlorotiazidas",
    "Indapamide": "Indapamidas", "Furosemide": "Furozemidas", "Torasemide": "Torasemidas",
    "Spironolactone": "Spironolaktonas", "Eplerenone": "Eplerenonas", "Digoxin": "Digoksinas",
    "Amiodarone": "Amiodaronas", "Sotalol": "Sotalolis", "Nitroglycerin": "Nitroglicerinas",
    "Isosorbide mononitrate": "Izosorbido mononitratas", "Ivabradine": "Ivabradinas",
    "Atorvastatin": "Atorvastatinas", "Rosuvastatin": "Rosuvastatinas",
    "Simvastatin": "Simvastatinas", "Pravastatin": "Pravastatinas", "Lovastatin": "Lovastatinas",
    "Fenofibrate": "Fenofibratas", "Gemfibrozil": "Gemfibrozilis", "Ezetimibe": "Ezetimibas",
    # Diabetas, hormonai
    "Metformin": "Metforminas", "Glimepiride": "Glimepiridas", "Sitagliptin": "Sitagliptinas",
    "Empagliflozin": "Empagliflozinas", "Dapagliflozin": "Dapagliflozinas",
    "Semaglutide": "Semaglutidas", "Insulin glargine": "Insulinas glarginas",
    "Levothyroxine": "Levotiroksinas", "Methimazole": "Tiamazolas",
    "Prednisolone": "Prednizolonas", "Prednisone": "Prednizonas",
    "Methylprednisolone": "Metilprednizolonas", "Dexamethasone": "Deksametazonas",
    "Hydrocortisone": "Hidrokortizonas", "Ethinylestradiol": "Etinilestradiolis",
    "Levonorgestrel": "Levonorgestrelis", "Estradiol": "Estradiolis",
    "Drospirenone": "Drospirenonas", "Desogestrel": "Dezogestrelis",
    # Virškinimas
    "Omeprazole": "Omeprazolas", "Pantoprazole": "Pantoprazolas", "Esomeprazole": "Esomeprazolas",
    "Lansoprazole": "Lansoprazolas", "Rabeprazole": "Rabeprazolas", "Famotidine": "Famotidinas",
    "Metoclopramide": "Metoklopramidas", "Loperamide": "Loperamidas", "Ondansetron": "Ondansetronas",
    "Lactulose": "Laktuliozė", "Bisacodyl": "Bisakodilis", "Simethicone": "Simetikonas",
    "Activated charcoal": "Aktyvuota anglis",
    # Infekcijos
    "Amoxicillin": "Amoksicilinas", "Clavulanic acid": "Klavulano rūgštis",
    "Azithromycin": "Azitromicinas", "Clarithromycin": "Klaritromicinas",
    "Erythromycin": "Eritromicinas", "Ciprofloxacin": "Ciprofloksacinas",
    "Levofloxacin": "Levofloksacinas", "Moxifloxacin": "Moksifloksacinas",
    "Doxycycline": "Doksiciklinas", "Tetracycline": "Tetraciklinas", "Metronidazole": "Metronidazolas",
    "Sulfamethoxazole": "Sulfametoksazolas", "Trimethoprim": "Trimetoprimas",
    "Nitrofurantoin": "Nitrofurantoinas", "Cefuroxime": "Cefuroksimas", "Cephalexin": "Cefaleksinas",
    "Clindamycin": "Klindamicinas", "Fluconazole": "Flukonazolas", "Ketoconazole": "Ketokonazolas",
    "Itraconazole": "Itrakonazolas", "Terbinafine": "Terbinafinas", "Acyclovir": "Acikloviras",
    "Valaciclovir": "Valacikloviras", "Rifampicin": "Rifampicinas", "Linezolid": "Linezolidas",
    # Psichika, nervų sistema
    "Sertraline": "Sertralinas", "Citalopram": "Citalopramas", "Escitalopram": "Escitalopramas",
    "Fluoxetine": "Fluoksetinas", "Paroxetine": "Paroksetinas", "Fluvoxamine": "Fluvoksaminas",
    "Venlafaxine": "Venlafaksinas", "Duloxetine": "Duloksetinas", "Mirtazapine": "Mirtazapinas",
    "Trazodone": "Trazodonas", "Amitriptyline": "Amitriptilinas", "Bupropion": "Bupropionas",
    "Vortioxetine": "Vortioksetinas", "Lithium carbonate": "Ličio karbonatas",
    "Quetiapine": "Kvetiapinas", "Olanzapine": "Olanzapinas", "Risperidone": "Risperidonas",
    "Aripiprazole": "Aripiprazolas", "Haloperidol": "Haloperidolis", "Clozapine": "Klozapinas",
    "Chlorpromazine": "Chlorpromazinas", "Alprazolam": "Alprazolamas", "Diazepam": "Diazepamas",
    "Lorazepam": "Lorazepamas", "Clonazepam": "Klonazepamas", "Midazolam": "Midazolamas",
    "Oxazepam": "Oksazepamas", "Zolpidem": "Zolpidemas", "Zopiclone": "Zopiklonas",
    "Hydroxyzine": "Hidroksizinas", "Gabapentin": "Gabapentinas", "Pregabalin": "Pregabalinas",
    "Carbamazepine": "Karbamazepinas", "Oxcarbazepine": "Okskarbazepinas",
    "Valproic acid": "Valproinė rūgštis", "Lamotrigine": "Lamotriginas",
    "Levetiracetam": "Levetiracetamas", "Phenytoin": "Fenitoinas", "Phenobarbital": "Fenobarbitalis",
    "Topiramate": "Topiramatas", "Sumatriptan": "Sumatriptanas", "Donepezil": "Donepezilis",
    "Memantine": "Memantinas", "Levodopa": "Levodopa",
    # Kiti
    "Allopurinol": "Alopurinolis", "Febuxostat": "Febuksostatas", "Colchicine": "Kolchicinas",
    "Methotrexate": "Metotreksatas", "Sildenafil": "Sildenafilis", "Tadalafil": "Tadalafilis",
    "Tamsulosin": "Tamsulozinas", "Finasteride": "Finasteridas", "Cetirizine": "Cetirizinas",
    "Levocetirizine": "Levocetirizinas", "Loratadine": "Loratadinas",
    "Desloratadine": "Desloratadinas", "Fexofenadine": "Feksofenadinas",
    "Montelukast": "Montelukastas", "Salbutamol": "Salbutamolis",
    "Diphenhydramine": "Difenhidraminas", "Cyclosporine": "Ciklosporinas",
    "Tacrolimus": "Takrolimuzas", "Pseudoephedrine": "Pseudoefedrinas",
    "Phenylephrine": "Fenilefrinas", "Xylometazoline (nasal)": "Ksilometazolinas (nosies)",
    "Dextromethorphan": "Dekstrometorfanas", "Acetylcysteine": "Acetilcisteinas",
    "Pentoxifylline": "Pentoksifilinas", "Nicotine": "Nikotinas",
    # Papildai, vitaminai, mineralai, maistas
    "St. John's Wort": "Jonažolė", "Ginkgo biloba": "Ginkmedis (Ginkgo biloba)",
    "Garlic": "Česnakas", "Ginseng": "Ženšenis",
    "Omega-3 fatty acids": "Omega-3 riebalų rūgštys (žuvų taukai)", "Melatonin": "Melatoninas",
    "Valerian": "Valerijonas", "Turmeric": "Ciberžolė", "Echinacea": "Ežiuolė",
    "Ginger": "Imbieras", "Chamomile": "Ramunėlė", "Milk thistle": "Margainis",
    "Cranberry": "Spanguolė", "Licorice": "Saldymedis", "Kava": "Kava kava (Piper methysticum)",
    "Saw palmetto": "Serenoja (saw palmetto)", "Flax seed": "Sėmenys",
    "Glucosamine": "Gliukozaminas", "Chondroitin sulfate": "Chondroitino sulfatas",
    "Creatine": "Kreatinas", "Caffeine": "Kofeinas", "Ethanol": "Alkoholis (etanolis)",
    "Vitamin A": "Vitaminas A", "Vitamin D": "Vitaminas D",
    "Cholecalciferol": "Vitaminas D3 (cholekalciferolis)",
    "Ergocalciferol": "Vitaminas D2 (ergokalciferolis)", "Vitamin E": "Vitaminas E",
    "Phylloquinone": "Vitaminas K1 (filochinonas)", "Ascorbic acid": "Vitaminas C (askorbo rūgštis)",
    "Cyanocobalamin": "Vitaminas B12 (cianokobalaminas)", "Pyridoxine": "Vitaminas B6 (piridoksinas)",
    "Folic acid": "Folio rūgštis", "Niacin": "Vitaminas B3 (niacinas)",
    "Beta carotene": "Beta karotenas", "Calcium carbonate": "Kalcio karbonatas",
    "Calcium citrate": "Kalcio citratas", "Magnesium oxide": "Magnio oksidas",
    "Magnesium citrate": "Magnio citratas", "Magnesium glycinate": "Magnio glicinatas",
    "Ferrous sulfate anhydrous": "Geležies sulfatas", "Ferrous fumarate": "Geležies fumaratas",
    "Iron": "Geležis", "Zinc gluconate": "Cinko gliukonatas", "Zinc sulfate": "Cinko sulfatas",
    "Selenium": "Selenas", "Potassium chloride": "Kalio chloridas", "Iodine": "Jodas",
    "Lactobacillus acidophilus": "Probiotikai (Lactobacillus acidophilus)",
    "Lutein": "Liuteinas", "Lipoic acid": "Alfa lipoinė rūgštis",
    "Grapefruit juice": "Greipfrutų sultys", "Coenzyme Q10": "Kofermentas Q10",
}

# Kurie įrašai laikomi papildais / maistu (UI žymėjimui)
SUPPLEMENTS = {
    "St. John's Wort", "Ginkgo biloba", "Garlic", "Ginseng", "Omega-3 fatty acids", "Melatonin",
    "Valerian", "Turmeric", "Echinacea", "Ginger", "Chamomile", "Milk thistle", "Cranberry",
    "Licorice", "Kava", "Saw palmetto", "Flax seed", "Glucosamine", "Chondroitin sulfate",
    "Creatine", "Caffeine", "Ethanol", "Vitamin A", "Vitamin D", "Cholecalciferol",
    "Ergocalciferol", "Vitamin E", "Phylloquinone", "Ascorbic acid", "Cyanocobalamin",
    "Pyridoxine", "Folic acid", "Niacin", "Beta carotene", "Calcium carbonate", "Calcium citrate",
    "Magnesium oxide", "Magnesium citrate", "Magnesium glycinate", "Ferrous sulfate anhydrous",
    "Ferrous fumarate", "Iron", "Zinc gluconate", "Zinc sulfate", "Selenium", "Potassium chloride",
    "Lactobacillus acidophilus", "Lutein", "Lipoic acid", "Grapefruit juice", "Coenzyme Q10",
    "Goldenseal", "Capsicum", "Clove", "Papaya", "Chromium picolinate", "Plantago seed",
}

# --------------------------------------------------------------------------
# 5. Buitiniai / bendriniai pavadinimai -> atstovaujanti DDInter medžiaga
# --------------------------------------------------------------------------
GENERIC_ALIASES: dict[str, tuple[list[str], str | None]] = {
    # raktas (be lietuviškų raidžių): ([medžiagos], pastaba)
    "zuvu taukai": (["Omega-3 fatty acids"], None),
    "zuvies taukai": (["Omega-3 fatty acids"], None),
    "fish oil": (["Omega-3 fatty acids"], None),
    "omega 3": (["Omega-3 fatty acids"], None),
    "magnis": (["Magnesium oxide"], "Bendras magnio įrašas – naudojamas magnio oksidas kaip atstovas."),
    "magnesium": (["Magnesium oxide"], "Bendras magnio įrašas – naudojamas magnio oksidas kaip atstovas."),
    "kalcis": (["Calcium carbonate"], "Bendras kalcio įrašas – naudojamas kalcio karbonatas kaip atstovas."),
    "calcium": (["Calcium carbonate"], "Bendras kalcio įrašas – naudojamas kalcio karbonatas kaip atstovas."),
    "gelezis": (["Ferrous sulfate anhydrous"], "Bendras geležies įrašas – naudojamas geležies sulfatas kaip atstovas."),
    "cinkas": (["Zinc gluconate"], "Bendras cinko įrašas – naudojamas cinko gliukonatas kaip atstovas."),
    "zinc": (["Zinc gluconate"], "Bendras cinko įrašas – naudojamas cinko gliukonatas kaip atstovas."),
    "kalis": (["Potassium chloride"], "Bendras kalio įrašas – naudojamas kalio chloridas kaip atstovas."),
    "vitaminas d": (["Cholecalciferol"], None), "vitaminas d3": (["Cholecalciferol"], None),
    "vitamin d3": (["Cholecalciferol"], None), "d3": (["Cholecalciferol"], None),
    "vitaminas k": (["Phylloquinone"], None), "vitamin k": (["Phylloquinone"], None),
    "vitaminas c": (["Ascorbic acid"], None), "vitamin c": (["Ascorbic acid"], None),
    "vitaminas e": (["Vitamin E"], None), "vitaminas a": (["Vitamin A"], None),
    "vitaminas b12": (["Cyanocobalamin"], None), "b12": (["Cyanocobalamin"], None),
    "vitaminas b6": (["Pyridoxine"], None),
    "alkoholis": (["Ethanol"], None), "alcohol": (["Ethanol"], None),
    "kava": (["Caffeine"], "„Kava“ suprasta kaip gėrimas (kofeinas). Augalui rinkitės „Kava kava“."),
    "coffee": (["Caffeine"], None),
    "kava kava": (["Kava"], None),
    "greipfrutas": (["Grapefruit juice"], None), "greipfrutai": (["Grapefruit juice"], None),
    "grapefruit": (["Grapefruit juice"], None),
    "q10": (["Coenzyme Q10"], None), "koenzimas q10": (["Coenzyme Q10"], None),
    "probiotikai": (["Lactobacillus acidophilus"], "Naudojamas Lactobacillus acidophilus kaip atstovas."),
    "aspirinas": (["Acetylsalicylic acid"], None),
    "raudonuju mieliu ryziai": (["Lovastatin"], "Raudonųjų mielių ryžių monakolinas K chemiškai yra lovastatinas."),
    "red yeast rice": (["Lovastatin"], "Red yeast rice monacolin K is chemically identical to lovastatin."),
    "monakolinas k": (["Lovastatin"], "Monakolinas K chemiškai yra lovastatinas."),
    "monakolinas": (["Lovastatin"], "Monakolinas K chemiškai yra lovastatinas."),
}

# --------------------------------------------------------------------------
# 6. Prekiniai pavadinimai (pavyzdinis, NEPILNAS sąrašas)
# --------------------------------------------------------------------------
BRANDS: dict[str, list[str]] = {
    "Nurofen": ["Ibuprofen"], "Ibumetin": ["Ibuprofen"], "Ibuprom": ["Ibuprofen"],
    "Panadol": ["Acetaminophen"], "Aspirin": ["Acetylsalicylic acid"],
    "Cardiomagnyl": ["Acetylsalicylic acid", "Magnesium hydroxide"],
    "Voltaren": ["Diclofenac"], "Diclac": ["Diclofenac"], "Naklofen": ["Diclofenac"],
    "Ketonal": ["Ketoprofen"], "Movalis": ["Meloxicam"], "Celebrex": ["Celecoxib"],
    "Nalgesin": ["Naproxen"], "Tramal": ["Tramadol"],
    "Zaldiar": ["Tramadol", "Acetaminophen"],
    "Xarelto": ["Rivaroxaban"], "Eliquis": ["Apixaban"], "Lixiana": ["Edoxaban"],
    "Warfarin Orion": ["Warfarin"], "Plavix": ["Clopidogrel"], "Brilique": ["Ticagrelor"],
    "Concor": ["Bisoprolol"], "Betaloc": ["Metoprolol"], "Egilok": ["Metoprolol"],
    "Nebilet": ["Nebivolol"], "Norvasc": ["Amlodipine"], "Prestarium": ["Perindopril"],
    "Noliprel": ["Perindopril", "Indapamide"], "Tritace": ["Ramipril"], "Enap": ["Enalapril"],
    "Lorista": ["Losartan"], "Cozaar": ["Losartan"], "Diovan": ["Valsartan"],
    "Micardis": ["Telmisartan"], "Arifon": ["Indapamide"], "Trifas": ["Torasemide"],
    "Verospiron": ["Spironolactone"], "Cordarone": ["Amiodarone"],
    "Atoris": ["Atorvastatin"], "Lipitor": ["Atorvastatin"], "Sortis": ["Atorvastatin"],
    "Crestor": ["Rosuvastatin"], "Roxera": ["Rosuvastatin"], "Zocor": ["Simvastatin"],
    "Euthyrox": ["Levothyroxine"], "Letrox": ["Levothyroxine"], "L-Thyroxin": ["Levothyroxine"],
    "Glucophage": ["Metformin"], "Siofor": ["Metformin"], "Amaryl": ["Glimepiride"],
    "Januvia": ["Sitagliptin"], "Jardiance": ["Empagliflozin"], "Forxiga": ["Dapagliflozin"],
    "Ozempic": ["Semaglutide"],
    "Controloc": ["Pantoprazole"], "Nolpaza": ["Pantoprazole"], "Losec": ["Omeprazole"],
    "Nexium": ["Esomeprazole"], "Emanera": ["Esomeprazole"], "Quamatel": ["Famotidine"],
    "Imodium": ["Loperamide"], "Cerucal": ["Metoclopramide"],
    "Augmentin": ["Amoxicillin", "Clavulanic acid"], "Amoksiklav": ["Amoxicillin", "Clavulanic acid"],
    "Ospamox": ["Amoxicillin"], "Sumamed": ["Azithromycin"], "Klacid": ["Clarithromycin"],
    "Fromilid": ["Clarithromycin"], "Ciprinol": ["Ciprofloxacin"], "Tavanic": ["Levofloxacin"],
    "Biseptol": ["Sulfamethoxazole", "Trimethoprim"], "Diflucan": ["Fluconazole"],
    "Zoloft": ["Sertraline"], "Asentra": ["Sertraline"], "Cipralex": ["Escitalopram"],
    "Prozac": ["Fluoxetine"], "Paxil": ["Paroxetine"], "Velaxin": ["Venlafaxine"],
    "Cymbalta": ["Duloxetine"], "Remeron": ["Mirtazapine"], "Trittico": ["Trazodone"],
    "Xanax": ["Alprazolam"], "Valium": ["Diazepam"], "Relanium": ["Diazepam"],
    "Lorafen": ["Lorazepam"], "Rivotril": ["Clonazepam"], "Stilnox": ["Zolpidem"],
    "Imovane": ["Zopiclone"], "Atarax": ["Hydroxyzine"], "Seroquel": ["Quetiapine"],
    "Zyprexa": ["Olanzapine"], "Rispolept": ["Risperidone"], "Abilify": ["Aripiprazole"],
    "Lyrica": ["Pregabalin"], "Neurontin": ["Gabapentin"], "Tegretol": ["Carbamazepine"],
    "Finlepsin": ["Carbamazepine"], "Depakine": ["Valproic acid"], "Lamictal": ["Lamotrigine"],
    "Keppra": ["Levetiracetam"], "Medrol": ["Methylprednisolone"],
    "Milurit": ["Allopurinol"], "Zyloric": ["Allopurinol"], "Viagra": ["Sildenafil"],
    "Cialis": ["Tadalafil"], "Omnic": ["Tamsulosin"], "Zyrtec": ["Cetirizine"],
    "Zodac": ["Cetirizine"], "Xyzal": ["Levocetirizine"], "Claritine": ["Loratadine"],
    "Aerius": ["Desloratadine"], "Telfast": ["Fexofenadine"], "Singulair": ["Montelukast"],
    "Ventolin": ["Salbutamol"], "Otrivin": ["Xylometazoline (nasal)"],
    "ACC": ["Acetylcysteine"], "Fluimucil": ["Acetylcysteine"], "Trental": ["Pentoxifylline"],
    "Magne B6": ["Magnesium oxide", "Pyridoxine"],
    "Calcium-D3 Nycomed": ["Calcium carbonate", "Cholecalciferol"],
    "Tardyferon": ["Ferrous sulfate anhydrous"],
    "Sorbifer Durules": ["Ferrous sulfate anhydrous", "Ascorbic acid"],
    "Vigantol": ["Cholecalciferol"], "Vigantoletten": ["Cholecalciferol"],
    "Detrimax": ["Cholecalciferol"], "Persen": ["Valerian"],
    "Valocordin": ["Phenobarbital"], "Corvalol": ["Phenobarbital"],
    # Aterolip papildų serija (sudėtis skiriasi tarp variantų)
    "Aterolip": ["Lovastatin"],
    "Aterolip Complex": ["Turmeric", "Niacin", "Cyanocobalamin"],
    "Aterolip D": ["Chromium picolinate", "Pyridoxine", "Cholecalciferol"],
    "Aterolip 5D": ["Cholecalciferol", "Ascorbic acid", "Zinc gluconate", "Melatonin"],
    "Aterolip Fiber": ["Plantago seed"],
}
BRAND_NOTES = {
    "Magne B6": "Preparate yra magnio laktatas; naudojamas magnio oksidas kaip atstovas.",
    "Persen": "Sudėtyje yra ir melisos bei mėtų ekstraktų – jų sąveikos netikrinamos.",
    "Valocordin": "Sudėtyje yra ir etilo bromizovalerato – jo sąveikos netikrinamos.",
    "Corvalol": "Sudėtyje yra ir etilo bromizovalerato – jo sąveikos netikrinamos.",
    "Aterolip": ("Sudėtyje raudonųjų mielių ryžių monakolinas K (chemiškai tas pats kaip lovastatinas, "
                 "~10 mg), berberinas ir flavonoidai. Tikrinamas lovastatinas; berberino ir flavonoidų "
                 "sąveikos netikrinamos. Patikrinkite, ar turite būtent šį Aterolip variantą."),
    "Aterolip Complex": "Cholino ir alyvmedžio lapų ekstrakto sąveikos netikrinamos.",
    "Aterolip D": "Cinamono sąveikos netikrinamos; chromo forma – atstovaujanti (chromo pikolinatas).",
    "Aterolip 5D": "Kvercetino sąveikos netikrinamos.",
    "Aterolip Fiber": "Beta gliukanų sąveikos netikrinamos; skaidulos gali mažinti kitų vaistų įsisavinimą.",
}

# --------------------------------------------------------------------------
# 7. Populiarios medžiagos, kurių DDInter v1 NETURI (svarbu įspėti vartotoją)
# --------------------------------------------------------------------------
NOT_IN_DB: dict[str, str] = {
    # Nauji vaistai (registruoti po DDInter v1 sudarymo) ir nekompensuojami – ne VLK kainyne
    "tirzepatidas": "Tirzepatidas (Mounjaro)", "tirzepatide": "Tirzepatidas (Mounjaro)",
    "mounjaro": "Tirzepatidas (Mounjaro)",
    "metamizolas": "Metamizolas (Analginas)", "metamizole": "Metamizolas (Analginas)",
    "analginas": "Metamizolas (Analginas)", "analgin": "Metamizolas (Analginas)",
    "nimesulidas": "Nimesulidas (Nimesil)", "nimesil": "Nimesulidas (Nimesil)",
    "drotaverinas": "Drotaverinas (No-Spa)", "no-spa": "Drotaverinas (No-Spa)",
    "nospa": "Drotaverinas (No-Spa)",
    "meldonis": "Meldonis (Mildronate)", "mildronate": "Meldonis (Mildronate)",
    "gliklazidas": "Gliklazidas (Diaprel)", "diaprel": "Gliklazidas (Diaprel)",
    "dabigatranas": "Dabigatranas (Pradaxa)", "pradaxa": "Dabigatranas (Pradaxa)",
    "kandesartanas": "Kandesartanas", "lerkanidipinas": "Lerkanidipinas",
    "betahistinas": "Betahistinas (Betaserc)", "betaserc": "Betahistinas (Betaserc)",
    "trimetazidinas": "Trimetazidinas (Preductal)", "preductal": "Trimetazidinas (Preductal)",
    "piracetamas": "Piracetamas (Nootropil)", "nootropil": "Piracetamas (Nootropil)",
    "ambroksolis": "Ambroksolis (Lazolvan)", "lazolvan": "Ambroksolis (Lazolvan)",
    "validolis": "Validolis",
    "berberinas": "Berberinas", "berberine": "Berberinas",
    "kvercetinas": "Kvercetinas", "quercetin": "Kvercetinas",
    "cholinas": "Cholinas", "choline": "Cholinas",
}
