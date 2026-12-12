#!/usr/bin/env python3
"""Build the paid product 'Home Energy Cost Planner' (.xlsx) into private/ (gitignored, never commit the output).
Run: python3 scripts/make_planner.py"""
import json
import pathlib

from openpyxl import Workbook
from openpyxl.formatting.rule import DataBarRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "private" / "Home-Energy-Cost-Planner.xlsx"
appliances = json.loads((ROOT / "data/appliances.json").read_text())

GREEN = "0B6E4F"
H = Font(bold=True, color="FFFFFF")
HFILL = PatternFill("solid", fgColor=GREEN)
INPUT = PatternFill("solid", fgColor="FFF6D5")
TITLE = Font(bold=True, size=16, color=GREEN)
GBP = '£#,##0.00'


def header(ws, row, labels, widths=None):
    for i, text in enumerate(labels, 1):
        c = ws.cell(row=row, column=i, value=text)
        c.font, c.fill = H, HFILL
        c.alignment = Alignment(wrap_text=True, vertical="center")
    if widths:
        for i, w in enumerate(widths, 1):
            ws.column_dimensions[chr(64 + i)].width = w


wb = Workbook()

# 1. Start here
s = wb.active
s.title = "Start here"
s.column_dimensions["A"].width = 100
lines = [
    ("Home Energy Cost Planner", TITLE),
    ("Find out what each appliance really costs you, track your meter, and plan savings.", None),
    ("", None),
    ("1. Settings tab: enter your electricity unit rate and standing charge from your bill.", None),
    ("2. Appliances tab: common appliances start switched on (7 days a week). Set 'Days per week' above 0 for anything else you own, 0 for things you don't, and add your own in the empty rows.", None),
    ("3. Meter tab: enter a meter reading on the same day each month to see real usage and cost.", None),
    ("4. Savings tab: tick actions you'll take and see the estimated yearly saving.", None),
    ("5. Tariff tab: check whether a day/night (off-peak) tariff would save you money.", None),
    ("", None),
    ("Yellow cells are for your input. Everything else calculates automatically.", Font(bold=True)),
    ("Tip: the watt rating is on the appliance's rating plate or in its manual. A plug-in energy monitor gives exact figures.", None),
    ("All figures are estimates. Real usage depends on your appliances, settings and habits.", Font(italic=True, color="666666")),
]
for i, (text, font) in enumerate(lines, 1):
    c = s.cell(row=i, column=1, value=text)
    c.alignment = Alignment(wrap_text=True)
    if font:
        c.font = font

# 2. Settings
st = wb.create_sheet("Settings")
st.column_dimensions["A"].width = 38
st.column_dimensions["B"].width = 14
st["A1"], st["A1"].font = "Settings", TITLE
rows = [("Electricity unit rate (£ per kWh)", 0.25, '£0.000'),
        ("Standing charge (£ per day)", 0.55, '£0.000'),
        ("Off-peak (night) rate, if quoted (£ per kWh)", 0.13, '£0.000'),
        ("Day rate on off-peak tariff (£ per kWh)", 0.30, '£0.000')]
for i, (label, val, fmt) in enumerate(rows, 3):
    st.cell(row=i, column=1, value=label)
    c = st.cell(row=i, column=2, value=val)
    c.fill, c.number_format = INPUT, fmt
st["A8"] = "Replace the example numbers with the ones from your own bill or supplier quote."
st["A8"].font = Font(italic=True, color="666666")
RATE, STANDING, NIGHT, DAY = "Settings!$B$3", "Settings!$B$4", "Settings!$B$5", "Settings!$B$6"

# 3. Appliances
ap = wb.create_sheet("Appliances")
header(ap, 1, ["Appliance", "Watts", "Hours per day", "Days per week", "kWh per year", "Cost per year", "Cost per month", "Share of total"],
       [30, 10, 13, 13, 13, 14, 14, 13])
ap.freeze_panes = "A2"
# Typical-home items start switched on (7 days); the rest start at 0 days so the example total is realistic.
COMMON = {"kettle", "washing-machine", "fridge-freezer", "tv", "microwave", "electric-oven", "dishwasher",
          "led-bulb", "laptop", "wifi-router", "hair-dryer", "vacuum-cleaner", "iron", "electric-hob"}
n = len(appliances) + 15  # spare rows for user's own items
for r in range(2, n + 2):
    if r - 2 < len(appliances):
        a = appliances[r - 2]
        vals = [a["name"], a["watts"], a["hours"], 7 if a["slug"] in COMMON else 0]
    else:
        vals = [None, None, None, None]
    for col, v in enumerate(vals, 1):
        c = ap.cell(row=r, column=col, value=v)
        c.fill = INPUT
    ap.cell(row=r, column=5, value=f'=IF(B{r}="","",B{r}/1000*C{r}*D{r}*52)').number_format = '#,##0.0'
    ap.cell(row=r, column=6, value=f'=IF(E{r}="","",E{r}*{RATE})').number_format = GBP
    ap.cell(row=r, column=7, value=f'=IF(F{r}="","",F{r}/12)').number_format = GBP
    ap.cell(row=r, column=8, value=f'=IF(F{r}="","",F{r}/MAX(F${n + 3},0.0001))').number_format = '0%'
tot = n + 3
ap.cell(row=tot, column=1, value="TOTAL (appliances)").font = Font(bold=True)
ap.cell(row=tot, column=5, value=f"=SUM(E2:E{n + 1})").number_format = '#,##0'
ap.cell(row=tot, column=6, value=f"=SUM(F2:F{n + 1})").number_format = GBP
ap.cell(row=tot, column=7, value=f"=SUM(G2:G{n + 1})").number_format = GBP
ap.cell(row=tot + 1, column=1, value="Standing charge per year")
ap.cell(row=tot + 1, column=6, value=f"={STANDING}*365").number_format = GBP
ap.cell(row=tot + 2, column=1, value="ESTIMATED YEARLY ELECTRICITY BILL").font = Font(bold=True, color=GREEN)
c = ap.cell(row=tot + 2, column=6, value=f"=F{tot}+F{tot + 1}")
c.number_format, c.font = GBP, Font(bold=True, color=GREEN)
for f in range(tot, tot + 3):
    for col in (5, 6, 7):
        ap.cell(row=f, column=col).font = Font(bold=True)
ap.conditional_formatting.add(f"F2:F{n + 1}", DataBarRule(start_type="min", end_type="max", color="7FC8A9"))
ap.auto_filter.ref = f"A1:H{n + 1}"

# 4. Meter
me = wb.create_sheet("Meter")
header(me, 1, ["Date", "Meter reading (kWh)", "kWh used", "Days", "kWh per day", "Cost incl. standing", "Change vs previous"],
       [13, 20, 11, 8, 13, 18, 18])
me.freeze_panes = "A2"
for r in range(2, 26):
    me.cell(row=r, column=1).fill = INPUT
    me.cell(row=r, column=1).number_format = "DD/MM/YYYY"
    me.cell(row=r, column=2).fill = INPUT
    if r > 2:
        me.cell(row=r, column=3, value=f'=IF(OR(B{r}="",B{r - 1}=""),"",B{r}-B{r - 1})').number_format = '#,##0'
        me.cell(row=r, column=4, value=f'=IF(OR(A{r}="",A{r - 1}=""),"",A{r}-A{r - 1})')
        me.cell(row=r, column=5, value=f'=IF(OR(C{r}="",D{r}="",D{r}=0),"",C{r}/D{r})').number_format = '0.0'
        me.cell(row=r, column=6, value=f'=IF(OR(C{r}="",D{r}=""),"",C{r}*{RATE}+D{r}*{STANDING})').number_format = GBP
    if r > 3:
        me.cell(row=r, column=7, value=f'=IF(OR(F{r}="",F{r - 1}=""),"",F{r}-F{r - 1})').number_format = '+£#,##0.00;-£#,##0.00'
me["I2"] = "Enter your first reading in row 2. Each following row compares with the one above."
me["I2"].font = Font(italic=True, color="666666")

# 5. Savings
sv = wb.create_sheet("Savings")
header(sv, 1, ["Action", "Estimated kWh saved per year", "Doing it? (Yes/No)", "Saving per year"], [62, 16, 16, 16])
actions = [
    ("Wash at 30°C instead of 40°C", 40), ("Air-dry or heated airer instead of tumble dryer half the time", 300),
    ("Only boil the water you need in the kettle", 50), ("Turn off standby on TV, console and set-top box (~20 W)", 175),
    ("Swap 10 old bulbs for LEDs (vs halogen)", 150), ("Use microwave / air fryer instead of oven 3x a week", 150),
    ("Electric blanket instead of heater 2 hrs a night in winter (~120 nights)", 465),
    ("Shower 2 minutes shorter (electric shower, daily)", 110), ("Run dishwasher on eco and only when full", 60),
    ("Defrost freezer and keep it full", 40), ("Timer on immersion heater (1 hr less per day)", 1095),
    ("Your own idea", None), ("Your own idea", None),
]
dv = DataValidation(type="list", formula1='"Yes,No"', allow_blank=True)
sv.add_data_validation(dv)
for i, (act, kwh) in enumerate(actions, 2):
    sv.cell(row=i, column=1, value=act).fill = INPUT if kwh is None else PatternFill()
    sv.cell(row=i, column=2, value=kwh).fill = INPUT
    c = sv.cell(row=i, column=3, value="No")
    c.fill = INPUT
    dv.add(c)
    sv.cell(row=i, column=4, value=f'=IF(AND(C{i}="Yes",B{i}<>""),B{i}*{RATE},0)').number_format = GBP
last = len(actions) + 1
sv.cell(row=last + 2, column=1, value="TOTAL ESTIMATED SAVING PER YEAR").font = Font(bold=True, color=GREEN)
c = sv.cell(row=last + 2, column=4, value=f"=SUM(D2:D{last})")
c.number_format, c.font = GBP, Font(bold=True, color=GREEN)
sv.cell(row=last + 4, column=1, value="kWh figures are rough typical estimates; edit them to match your home.").font = Font(italic=True, color="666666")

# 6. Tariff
tf = wb.create_sheet("Tariff")
tf.column_dimensions["A"].width = 52
tf.column_dimensions["B"].width = 16
tf["A1"], tf["A1"].font = "Would an off-peak tariff save me money?", TITLE
tf["A3"] = "Yearly electricity use (kWh) - from your bill"
tf["B3"] = 2700
tf["A4"] = "Share you could use at night (0% to 100%)"
tf["B4"] = 0.3
for cell in ("B3", "B4"):
    tf[cell].fill = INPUT
tf["B4"].number_format = "0%"
tf["A6"], tf["B6"] = "Cost on your current single rate", f"=B3*{RATE}"
tf["A7"], tf["B7"] = "Cost on day/night tariff", f"=B3*(1-B4)*{DAY}+B3*B4*{NIGHT}"
tf["A9"], tf["B9"] = "Difference per year (positive = off-peak saves)", "=B6-B7"
tf["A10"], tf["B10"] = "Verdict", '=IF(B9>0,"Off-peak looks cheaper","Stay on single rate")'
for cell in ("B6", "B7", "B9"):
    tf[cell].number_format = GBP
for cell in ("A9", "B9", "A10", "B10"):
    tf[cell].font = Font(bold=True, color=GREEN)
tf["A12"] = "Standing charges can differ between tariffs: compare them too. Set day and night rates on the Settings tab."
tf["A12"].font = Font(italic=True, color="666666")

OUT.parent.mkdir(exist_ok=True)
wb.save(OUT)
print("Saved", OUT)
