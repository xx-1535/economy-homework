# -*- coding: utf-8 -*-
"""
05_figures.py
生成报告用图（03_output/figures/*.png）
"""

import json
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
OUT = os.path.join(BASE, "03_output")
FIG = os.path.join(OUT, "figures")
TMP = os.path.join(HERE, "_cache")
os.makedirs(FIG, exist_ok=True)

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["figure.dpi"] = 160
plt.rcParams["savefig.dpi"] = 200
plt.rcParams["axes.grid"] = True
plt.rcParams["grid.alpha"] = 0.25
plt.rcParams["grid.linewidth"] = 0.6
plt.rcParams["axes.edgecolor"] = "#888888"
plt.rcParams["axes.linewidth"] = 0.8
plt.rcParams["font.size"] = 10

C_A = "#C0504D"   # 农业
C_M = "#4F81BD"   # 制造业
C_S = "#9BBB59"   # 服务业

d = json.load(open(os.path.join(TMP, "_cache.json"), encoding="utf-8"))
q51 = json.load(open(os.path.join(TMP, "_q51.json"), encoding="utf-8"))
q52 = json.load(open(os.path.join(TMP, "_q52.json"), encoding="utf-8"))
years = np.array(d["years"])


def save(fig, name):
    fig.tight_layout()
    p = os.path.join(FIG, name)
    fig.savefig(p, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("  已保存", name)


# ---------- 图1 增加值比重 ----------
fig, ax = plt.subplots(figsize=(7.0, 4.0))
for s, c, lab in [("a", C_A, "农业"), ("m", C_M, "制造业"), ("s", C_S, "服务业")]:
    ax.plot(years, d["sVA"][s], color=c, lw=2.0, label=lab)
ax.axvline(2012, color="#999999", ls=":", lw=1)
ax.text(2012.6, 62, "2012 服务业超制造业", fontsize=8.5, color="#666666")
ax.set_xlabel("年份"); ax.set_ylabel("占 GDP 比重（%）")
ax.set_xlim(1978, 2025); ax.set_ylim(0, 65)
ax.legend(loc="upper left", frameon=False, fontsize=9.5)
save(fig, "fig1_增加值比重.png")

# ---------- 图2 就业比重 ----------
fig, ax = plt.subplots(figsize=(7.0, 4.0))
for s, c, lab in [("a", C_A, "农业"), ("m", C_M, "制造业"), ("s", C_S, "服务业")]:
    ax.plot(years, d["sL"][s], color=c, lw=2.0, label=lab)
ax.set_xlabel("年份"); ax.set_ylabel("占总就业比重（%）")
ax.set_xlim(1978, 2025); ax.set_ylim(0, 78)
ax.legend(loc="upper right", frameon=False, fontsize=9.5)
save(fig, "fig2_就业比重.png")

# ---------- 图3 劳动生产率 ----------
fig, ax = plt.subplots(figsize=(7.0, 4.0))
for s, c, lab in [("a", C_A, "农业"), ("m", C_M, "制造业"), ("s", C_S, "服务业")]:
    ax.plot(years, d["A"][s], color=c, lw=2.0, label=lab)
ax.set_yscale("log")
ax.set_xlabel("年份"); ax.set_ylabel("劳动生产率（元/人，1978 年不变价，对数刻度）")
ax.set_xlim(1978, 2025)
ax.legend(loc="upper left", frameon=False, fontsize=9.5)
save(fig, "fig3_劳动生产率.png")

# ---------- 图4 相对价格 ----------
P = d["P"]
Pm = np.array(P["m"]); Ps = np.array(P["s"]); Pa = np.array(P["a"])
fig, ax = plt.subplots(figsize=(7.0, 4.0))
ax.plot(years, Ps / Pm, color=C_S, lw=2.0, label="服务业 / 制造业")
ax.plot(years, Pa / Pm, color=C_A, lw=2.0, label="农业 / 制造业")
ax.axhline(1.0, color="#999999", lw=0.8, ls="--")
ax.set_xlabel("年份"); ax.set_ylabel("相对价格（倍，1978 年 = 1）")
ax.set_xlim(1978, 2025)
ax.legend(loc="upper left", frameon=False, fontsize=9.5)
save(fig, "fig4_相对价格.png")

# ---------- 图5 题5(1) 拟合 ----------
fig, ax = plt.subplots(figsize=(7.0, 4.0))
ax.plot(years, np.array(q51["s_S_act"]) * 100, color="#333333", lw=2.2, label="实际值")
ax.plot(years, np.array(q51["s_S_mod"]) * 100, color="#E36C0A", lw=2.0, ls="--",
        label="模型值")
ax.set_xlabel("年份"); ax.set_ylabel("服务业占非农就业比重（%）")
ax.set_xlim(1978, 2025)
ax.legend(loc="lower right", frameon=False, fontsize=9.5)
save(fig, "fig5_题5-1拟合.png")

# ---------- 图6 题5(2) 拟合 ----------
fig, axes = plt.subplots(1, 3, figsize=(11.0, 3.6), sharey=True)
for ax, s, mod, c, lab in [
    (axes[0], "a", "La_mod", C_A, "农业"),
    (axes[1], "m", "Lm_mod", C_M, "制造业"),
    (axes[2], "s", "Ls_mod", C_S, "服务业"),
]:
    ax.plot(years, np.array(q52["L_" + s]) * 100, color="#333333", lw=2.2, label="实际值")
    ax.plot(years, np.array(q52[mod]) * 100, color="#E36C0A", lw=2.0, ls="--", label="模型值")
    ax.set_xlabel("年份")
    ax.set_xlim(1978, 2025)
axes[0].set_ylabel("就业份额（%）")
axes[0].set_ylim(0, 80)
axes[0].legend(loc="upper right", frameon=False, fontsize=9)
save(fig, "fig6_题5-2拟合.png")

print("全部图形已生成于", FIG)
