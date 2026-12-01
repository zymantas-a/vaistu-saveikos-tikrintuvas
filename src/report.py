"""Spausdinama ataskaita vaistininkui / gydytojui (savarankiškas HTML failas)."""
from __future__ import annotations

import datetime as dt
import html

E = html.escape
COL = {"Major": "#B4313E", "Moderate": "#B06F00", "Minor": "#2F7A4F", "Unknown": "#5B4B8A"}
LVL = {"Major": "Didelė rizika", "Moderate": "Vidutinė rizika", "Minor": "Maža rizika",
       "Unknown": "Sunkumas nenustatytas"}


def build_report(items: list[dict], verdict: tuple[str, str], groups: list[dict],
                 cards: list[dict], notes: list[str], unchecked: list[str]) -> str:
    """items: [{query, recognized}], cards: [{title, level, source, effect, advice}]."""
    today = dt.date.today().strftime("%Y-%m-%d")
    li = "".join(f"<li><b>{E(i['query'])}</b> – {E(i['recognized'])}</li>" for i in items)
    grp = "".join(f"<div class='grp'><b>{E(g['title'])}</b>: {E(g['text'])}<br>"
                  f"<i>Ką daryti:</i> {E(g['advice'])}</div>" for g in groups)
    rows = "".join(
        f"<tr><td><span class='lv' style='color:{COL.get(c['level'], '#444')}'>"
        f"{E(LVL.get(c['level'], c['level']))}</span></td><td><b>{E(c['title'])}</b>"
        f"<div class='src'>{E(c['source'])}</div></td><td>{E(c['effect'])}</td>"
        f"<td>{E(c['advice'])}</td></tr>" for c in cards)
    table = (f"<table><thead><tr><th>Rizika</th><th>Derinys</th><th>Kas gali nutikti</th>"
             f"<th>Ką daryti</th></tr></thead><tbody>{rows}</tbody></table>") if cards else \
        "<p>Reikšmingų sąveikų tarp atpažintų preparatų nerasta.</p>"
    unc = (f"<p class='warn'>Nepatikrinta (neatpažinta arba nėra duomenų bazėje): "
           f"{E(', '.join(unchecked))}</p>") if unchecked else ""
    nts = "".join(f"<li>{E(n)}</li>" for n in notes)
    return f"""<!DOCTYPE html>
<html lang="lt"><head><meta charset="utf-8">
<title>Vaistų sąveikų ataskaita {today}</title>
<style>
 body {{font-family: Arial, sans-serif; color:#1F2933; max-width: 820px; margin: 24px auto; padding: 0 16px; font-size: 15px;}}
 h1 {{font-size: 22px; margin-bottom: 2px;}} .muted {{color:#666; font-size: 13px;}}
 .verdict {{border:1px solid #ccc; border-radius:8px; padding:10px 14px; margin:14px 0;}}
 .grp {{border:1px solid #E7B3B8; background:#FDF1F2; border-radius:8px; padding:8px 12px; margin:8px 0;}}
 table {{width:100%; border-collapse: collapse; margin-top: 8px;}}
 th, td {{border:1px solid #D5DCE5; padding:6px 8px; text-align:left; vertical-align: top; font-size: 14px;}}
 th {{background:#F4F6F9;}} .lv {{font-weight: bold; white-space: nowrap;}} .src {{color:#666; font-size:12px;}}
 .warn {{color:#8A5A00;}} .print {{margin: 12px 0; padding: 8px 16px; font-size: 15px; cursor: pointer;}}
 @media print {{ .print {{display:none;}} }}
</style></head><body>
<button class="print" onclick="window.print()">Spausdinti</button>
<h1>Vaistų ir papildų sąveikų ataskaita</h1>
<div class="muted">Sudaryta {today} · Vaistų sąveikų tikrintuvas (mokomasis prototipas)</div>
<h2 style="font-size:17px">Įvesti preparatai</h2><ul>{li}</ul>{unc}
<div class="verdict"><b>{E(verdict[0])}</b><br>{E(verdict[1])}</div>{grp}
<h2 style="font-size:17px">Rastos sąveikos</h2>{table}
<h2 style="font-size:17px">Pastabos</h2><ul>{nts}
<li>Ataskaita informacinė ir nepakeičia gydytojo ar vaistininko konsultacijos.</li></ul>
<p class="muted">Šaltiniai: DDInter duomenų bazė (Xiong ir kt., 2022), papildoma žinių bazė, AI modelis (LightGBM).</p>
</body></html>"""
