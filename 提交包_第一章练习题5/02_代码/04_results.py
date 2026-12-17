# -*- coding: utf-8 -*-
"""
04_results.py
汇总题5(1)、题5(2) 的估计结果，输出 03_output/results.xlsx
"""

import json
import os
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
OUT = os.path.join(BASE, "03_output")
TMP = os.path.join(HERE, "_cache")
os.makedirs(OUT, exist_ok=True)

d = json.load(open(os.path.join(TMP, "_cache.json"), encoding="utf-8"))
q51 = json.load(open(os.path.join(TMP, "_q51.json"), encoding="utf-8"))
q52 = json.load(open(os.path.join(TMP, "_q52.json"), encoding="utf-8"))
years = d["years"]

HEAD = Font(bold=True, color="FFFFFF", size=11)
FILL = PatternFill("solid", fgColor="4A6FA5")
THIN = Side(style="thin", color="BFBFBF")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)


def style_header(ws, row=1):
    for c in ws[row]:
        c.font = HEAD
        c.fill = FILL
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = BORDER


def auto_width(ws, widths):
    for col, w in widths.items():
        ws.column_dimensions[col].width = w


wb = openpyxl.Workbook()

# ---------------- 表1 参数校准 ----------------
ws = wb.active
ws.title = "表1_参数校准"
ws.append(["参数", "含义", "估计值", "识别方式"])
rows = [
    ("ε", "制造品与服务的替代弹性（题1/课本 (1.82) 式）", round(q51["eps"], 4),
     "ln(L_M/L_S) 对 ln(A_M/A_S) 回归的斜率 + 1"),
    ("ω", "制造品在 CES 中的权重", round(q51["w_M"], 4),
     "回归截距换算 ln(ω/(1-ω))"),
    ("γ", "制造+服务复合品相对于农产品的效用权重", round(q52["gamma"], 4),
     "L_a 对 1/A_a 回归：γ = 1/α - 1"),
    ("C̄", "农产品生存消费（元/人，1978 年不变价）", round(q52["Cbar"], 2),
     "同一回归：C̄ = β/(1-α)"),
]
for r in rows:
    ws.append(list(r))
style_header(ws)
auto_width(ws, {"A": 10, "B": 46, "C": 12, "D": 42})

# ---------------- 表2 题5(1) ----------------
ws = wb.create_sheet("表2_题5-1拟合")
ws.append(["年份", "制造业劳动生产率(元/人)", "服务业劳动生产率(元/人)",
           "实际服务业比重(%)", "模型服务业比重(%)", "误差(百分点)"])
A = d["A"]
for k, y in enumerate(years):
    ws.append([y, round(A["m"][k], 1), round(A["s"][k], 1),
               round(q51["s_S_act"][k] * 100, 2),
               round(q51["s_S_mod"][k] * 100, 2),
               round((q51["s_S_mod"][k] - q51["s_S_act"][k]) * 100, 2)])
style_header(ws)
auto_width(ws, {"A": 8, "B": 22, "C": 22, "D": 18, "E": 18, "F": 13})
ws.freeze_panes = "A2"

# ---------------- 表3 题5(2) ----------------
ws = wb.create_sheet("表3_题5-2拟合")
ws.append(["年份",
           "农业实际(%)", "农业模型(%)",
           "制造业实际(%)", "制造业模型(%)",
           "服务业实际(%)", "服务业模型(%)",
           "农业增加值(%)", "制造业增加值(%)", "服务业增加值(%)"])
for k, y in enumerate(years):
    ws.append([y,
               round(q52["L_a"][k] * 100, 2), round(q52["La_mod"][k] * 100, 2),
               round(q52["L_m"][k] * 100, 2), round(q52["Lm_mod"][k] * 100, 2),
               round(q52["L_s"][k] * 100, 2), round(q52["Ls_mod"][k] * 100, 2),
               round(d["sVA"]["a"][k], 2), round(d["sVA"]["m"][k], 2),
               round(d["sVA"]["s"][k], 2)])
style_header(ws)
auto_width(ws, {"A": 8, "B": 12, "C": 12, "D": 13, "E": 13,
                "F": 12, "G": 12, "H": 14, "I": 15, "J": 15})
ws.freeze_panes = "A2"

# ---------------- 表4 节点表（正文用） ----------------
ws = wb.create_sheet("表4_关键节点")
ws.append(["年份", "农业增加值(%)", "制造业增加值(%)", "服务业增加值(%)",
           "农业就业(%)", "制造业就业(%)", "服务业就业(%)",
           "服务业/制造业(倍)"])
for y in [1978, 1985, 1990, 2000, 2006, 2012, 2014, 2020, 2025]:
    k = years.index(y)
    ws.append([y,
               round(d["sVA"]["a"][k], 2), round(d["sVA"]["m"][k], 2), round(d["sVA"]["s"][k], 2),
               round(d["sL"]["a"][k], 2), round(d["sL"]["m"][k], 2), round(d["sL"]["s"][k], 2),
               round(d["sVA"]["s"][k] / d["sVA"]["m"][k], 2)])
style_header(ws)
auto_width(ws, {"A": 8, "B": 14, "C": 15, "D": 14, "E": 12, "F": 13, "G": 12, "H": 14})

# ---------------- 表5 拟合优度 ----------------
ws = wb.create_sheet("表5_拟合优度")
ws.append(["模型", "指标", "数值"])
fit_rows = [
    ("题5(1) 两部门", "R²（对数回归）", round(q51["r2"], 4)),
    ("题5(1) 两部门", "服务业比重 RMSE（百分点）", round(q51["rmse"], 2)),
    ("题5(2) 三部门", "R²（农业方程）", round(q52["r2_a"], 4)),
    ("题5(2) 三部门", "R²（制造/服务方程）", round(q52["r2_ms"], 4)),
    ("题5(2) 三部门", "农业就业份额 RMSE（百分点）", round(q52["rmse"]["a"], 2)),
    ("题5(2) 三部门", "制造业就业份额 RMSE（百分点）", round(q52["rmse"]["m"], 2)),
    ("题5(2) 三部门", "服务业就业份额 RMSE（百分点）", round(q52["rmse"]["s"], 2)),
]
for r in fit_rows:
    ws.append(list(r))
style_header(ws)
auto_width(ws, {"A": 18, "B": 34, "C": 12})

path = os.path.join(OUT, "results.xlsx")
wb.save(path)
print("已保存:", path)
