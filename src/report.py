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


# ---------------------------------------------------------------- PDF ataskaita
FONT_DIR = __import__("os").path.join(
    __import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.abspath(__file__))),
    "assets", "fonts")
RGB = {"Major": (180, 49, 62), "Moderate": (154, 98, 0), "Minor": (47, 122, 79), "Unknown": (91, 75, 138)}


def build_report_pdf(items: list[dict], verdict: tuple[str, str], groups: list[dict],
                     cards: list[dict], notes: list[str], unchecked: list[str]) -> bytes:
    """Ta pati ataskaita PDF formatu (A4) – patogu atsispausdinti ar parodyti telefone."""
    import os
    from fpdf import FPDF
    from fpdf.fonts import FontFace

    pdf = FPDF(format="A4")
    pdf.set_margins(16, 16, 16)
    pdf.set_auto_page_break(True, 16)
    pdf.add_font("DejaVu", "", os.path.join(FONT_DIR, "DejaVuSans.ttf"))
    pdf.add_font("DejaVu", "B", os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf"))
    pdf.add_font("DejaVu", "I", os.path.join(FONT_DIR, "DejaVuSans-Oblique.ttf"))
    pdf.set_title("Vaistų ir papildų sąveikų ataskaita")
    pdf.add_page()
    W = pdf.epw

    def txt(s, size=10, style="", color=(31, 41, 51), h=5.2, after=1.5):
        pdf.set_font("DejaVu", style, size)
        pdf.set_text_color(*color)
        pdf.multi_cell(W, h, s, align="L", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(after)

    txt("Vaistų ir papildų sąveikų ataskaita", 17, "B", (25, 43, 69), 8, 0)
    txt(f"Sudaryta {dt.date.today():%Y-%m-%d} · Vaistų sąveikų tikrintuvas (mokomasis prototipas)",
        9, "", (105, 116, 130), 5, 4)

    txt("Įvesti preparatai", 12, "B", (48, 105, 173), 6, 1)
    for i in items:
        txt(f"• {i['query']} – {i['recognized']}", 10, after=0.5)
    if unchecked:
        txt("Nepatikrinta (neatpažinta arba nėra duomenų bazėje): " + ", ".join(unchecked),
            10, "", (138, 90, 0), after=0.5)
    pdf.ln(3)

    # Išvada rėmelyje
    y0 = pdf.get_y()
    pdf.set_x(pdf.l_margin + 4)
    pdf.set_font("DejaVu", "B", 12); pdf.set_text_color(25, 43, 69)
    pdf.multi_cell(W - 8, 6, verdict[0], align="L", new_x="LMARGIN", new_y="NEXT")
    pdf.set_x(pdf.l_margin + 4)
    pdf.set_font("DejaVu", "", 10); pdf.set_text_color(31, 41, 51)
    pdf.multi_cell(W - 8, 5.2, verdict[1], align="L", new_x="LMARGIN", new_y="NEXT")
    pdf.set_draw_color(160, 170, 182)
    pdf.rect(pdf.l_margin, y0 - 2.5, W, pdf.get_y() - y0 + 5, round_corners=True)
    pdf.ln(6)

    for g in groups:
        txt(f"{g['title']}: {g['text']}", 10, "B", RGB["Major"], after=0.5)
        txt(f"Ką daryti: {g['advice']}", 10, after=3)

    txt("Rastos sąveikos", 12, "B", (48, 105, 173), 6, 1.5)
    if not cards:
        txt("Reikšmingų sąveikų tarp atpažintų preparatų nerasta.", 10, after=3)
    else:
        pdf.set_font("DejaVu", "", 8.5)
        pdf.set_text_color(31, 41, 51)
        pdf.set_draw_color(213, 220, 229)
        head = FontFace(emphasis="BOLD", color=(255, 255, 255), fill_color=(25, 43, 69))
        with pdf.table(col_widths=(24, 40, 58, 58), line_height=4.4, padding=1.6,
                       headings_style=head, text_align="LEFT") as table:
            table.row(["Rizika", "Derinys", "Kas gali nutikti", "Ką daryti"])
            for c in cards:
                row = table.row()
                row.cell(LVL.get(c["level"], c["level"]),
                         style=FontFace(emphasis="BOLD", color=RGB.get(c["level"], (68, 68, 68))))
                row.cell(f"{c['title']}\n({c['source']})")
                row.cell(c["effect"])
                row.cell(c["advice"])
        pdf.ln(4)

    txt("Pastabos", 12, "B", (48, 105, 173), 6, 1)
    for n in notes + ["Ataskaita informacinė ir nepakeičia gydytojo ar vaistininko konsultacijos."]:
        txt(f"• {n}", 9, after=0.5)
    pdf.ln(2)
    txt("Šaltiniai: DDInter duomenų bazė (Xiong ir kt., 2022), papildoma žinių bazė, AI modelis "
        "(LightGBM). Skubi pagalba: 112 · Apsinuodijimų informacija: +370 5 236 2052.",
        8, "I", (105, 116, 130), 4.2, 0)
    return bytes(pdf.output())
