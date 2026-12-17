# -*- coding: utf-8 -*-
"""
03_q5_2.py
题5(2)：三部门（农业 / 制造业 / 服务业）静态一般均衡模型

消费者（题1 的设定）：
    U = ln(c_a - C̄) + γ ln[ (ω^{1/ε} c_m^{(ε-1)/ε} + (1-ω)^{1/ε} c_s^{(ε-1)/ε})^{ε/(ε-1)} ]
    s.t.  p_a c_a + p_m c_m + p_s c_s = E

生产者（题面：线性生产技术）：
    Y_j = A_j L_j ,   j ∈ {a, m, s}
    完全竞争  =>  p_j = W / A_j

市场出清：
    c_j = Y_j ,   L_a + L_m + L_s = L̄ = 1

一阶条件：
    (i)   p_a (c_a - C̄) = 1/λ
    (ii)  P_ms C_ms = γ/λ ,   P_ms = [ω p_m^{1-ε} + (1-ω) p_s^{1-ε}]^{1/(1-ε)}
    (iii) p_m c_m / (p_s c_s) = ω/(1-ω) · (p_m/p_s)^{1-ε}

预算约束  p_a c_a + P_ms C_ms = E  代入 (i)(ii) 得
    1/λ = (E - p_a C̄)/(1+γ)

标准化 W = 1（L̄ = 1 时 E = W = 1），p_j = 1/A_j，于是

    c_a = (A_a + γC̄)/(1+γ)
    L_a = c_a / A_a = (1 + γC̄/A_a)/(1+γ)                       (★1)
    L_m + L_s = 1 - L_a = γ(1 - C̄/A_a)/(1+γ)
    L_m / L_s = (ω/(1-ω)) (A_m/A_s)^{ε-1}                       (★2)

(★1) 对 1/A_a 是线性的：L_a = α + β·(1/A_a)，其中 α = 1/(1+γ)，β = γC̄/(1+γ)。
由此 γ = 1/α - 1，C̄ = β/(1-α)。
(★2) 取对数后为线性方程，斜率 = ε-1。

模型含义：名义增加值比重 p_j Y_j / Σ p_j Y_j = W L_j / (W L̄) = L_j，
即「增加值比重 = 就业比重」。这是线性技术 + 单一劳动要素的直接推论。
"""

import json
import os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
TMP = os.path.join(HERE, "_cache")
os.makedirs(TMP, exist_ok=True)


def main():
    d = json.load(open(os.path.join(TMP, "_cache.json"), encoding="utf-8"))
    years = d["years"]
    A, L = d["A"], d["L"]
    sL_act = d["sL"]
    sVA_act = d["sVA"]

    A_a = np.array(A["a"]); A_m = np.array(A["m"]); A_s = np.array(A["s"])
    L_a = np.array(L["a"]) / np.array(d["L_tot"])
    L_m = np.array(L["m"]) / np.array(d["L_tot"])
    L_s = np.array(L["s"]) / np.array(d["L_tot"])

    # ---------- 农业：L_a = α + β·(1/A_a) ----------
    x1 = 1.0 / A_a
    beta, alpha = np.polyfit(x1, L_a, 1)
    pred = alpha + beta * x1
    r2_a = 1 - np.sum((L_a - pred) ** 2) / np.sum((L_a - L_a.mean()) ** 2)

    gamma = 1.0 / alpha - 1.0
    Cbar = beta / (1.0 - alpha)

    # ---------- 制造 vs 服务：ln(L_m/L_s) = c + (ε-1)·ln(A_m/A_s) ----------
    x2 = np.log(A_m / A_s)
    y2 = np.log(L_m / L_s)
    slope, icpt = np.polyfit(x2, y2, 1)
    eps = 1.0 + slope
    r2_ms = 1 - np.sum((y2 - (icpt + slope * x2)) ** 2) / np.sum((y2 - y2.mean()) ** 2)
    omega = float(np.exp(icpt) / (1 + np.exp(icpt)))

    # ---------- 模型隐含份额 ----------
    La_mod = (1.0 + gamma * Cbar / A_a) / (1.0 + gamma)
    Lms = 1.0 - La_mod
    ratio = (omega / (1 - omega)) * (A_m / A_s) ** (eps - 1)
    Ls_mod = Lms / (1.0 + ratio)
    Lm_mod = Lms - Ls_mod

    rmse = lambda act, mod: float(np.sqrt(np.mean((np.array(mod) - np.array(act)) ** 2)) * 100)
    e_a, e_m, e_s = rmse(L_a, La_mod), rmse(L_m, Lm_mod), rmse(L_s, Ls_mod)

    print("=" * 70)
    print("题5(2)  三部门静态一般均衡")
    print("=" * 70)
    print(f"样本区间      : {years[0]}-{years[-1]}（{len(years)} 年）")
    print("\n【参数】")
    print(f"  γ  (制造+服务相对权重) : {gamma:.4f}")
    print(f"  C̄  (农产品生存消费)    : {Cbar:.2f} 元/人（1978 年不变价）")
    print(f"  ω  (制造品 CES 权重)   : {omega:.4f}")
    print(f"  ε  (制造-服务替代弹性) : {eps:.4f}")
    print(f"\n  辅助：α = {alpha:.6f}, β = {beta:.2f}")
    print(f"  拟合优度：农业方程 R² = {r2_a:.4f}；制造/服务方程 R² = {r2_ms:.4f}")
    print(f"\n【拟合误差 RMSE（百分点）】农业 {e_a:.2f} | 制造业 {e_m:.2f} | 服务业 {e_s:.2f}")

    print("\n年份   农业:实际/模型   制造业:实际/模型   服务业:实际/模型   | 增加值:农业/制造/服务")
    for y0 in [1978, 1990, 2000, 2006, 2014, 2025]:
        k = years.index(y0)
        print(f"{y0}  {L_a[k]*100:5.1f}/{La_mod[k]*100:5.1f}   "
              f"{L_m[k]*100:5.1f}/{Lm_mod[k]*100:5.1f}   "
              f"{L_s[k]*100:5.1f}/{Ls_mod[k]*100:5.1f}  |  "
              f"{sVA_act['a'][k]:5.1f}/{sVA_act['m'][k]:5.1f}/{sVA_act['s'][k]:5.1f}")

    # ---------- 效应分解 ----------
    # 农业：若 C̄ = 0，则 L_a = 1/(1+γ) 为常数 → 农业份额的全部下降来自收入效应
    const_share = 1.0 / (1.0 + gamma)
    print("\n【效应分解】")
    print(f"  若 C̄ = 0，农业就业份额恒为 1/(1+γ) = {const_share*100:.2f}%（无结构变化）")
    print(f"  实际 1978 → 2025：{L_a[0]*100:.2f}% → {L_a[-1]*100:.2f}%，"
          f"下降 {(L_a[0]-L_a[-1])*100:.2f} 个百分点，全部由 C̄ > 0 的收入效应驱动")
    print(f"  制造/服务之间：由相对生产率驱动，ε = {eps:.3f} < 1 时"
          f"服务业相对价格上升 → 服务业份额上升（价格效应）")

    res = {
        "gamma": float(gamma), "Cbar": float(Cbar), "omega": float(omega),
        "eps": float(eps), "alpha": float(alpha), "beta": float(beta),
        "r2_a": float(r2_a), "r2_ms": float(r2_ms),
        "rmse": {"a": e_a, "m": e_m, "s": e_s},
        "La_mod": La_mod.tolist(), "Lm_mod": Lm_mod.tolist(), "Ls_mod": Ls_mod.tolist(),
        "L_a": L_a.tolist(), "L_m": L_m.tolist(), "L_s": L_s.tolist(),
    }
    json.dump(res, open(os.path.join(TMP, "_q52.json"), "w", encoding="utf-8"))
    print("\n结果已写出:", os.path.join(TMP, "_q52.json"))


if __name__ == "__main__":
    main()
