# -*- coding: utf-8 -*-
"""
02_q5_1.py
题5(1)：把课本第三节两部门静态模型对应为「制造业 / 服务业」

模型（课本 (1.79)-(1.82)，书页 060-061）：
    效用   C = [ω_M^{1/ε} C_M^{(ε-1)/ε} + ω_S^{1/ε} C_S^{(ε-1)/ε}]^{ε/(ε-1)}
    生产   Y_j = A_j L_j                       （线性技术）
    出清   L_M + L_S = L̄
    定价   P_j = W / A_j                       （完全竞争，摩擦因子 ξ = W_M/W_S = 1）

令 C̄_M = C̄_S = 0（制造业与服务业均为正常品，无生存消费），由课本 (1.81)(1.82)：

    P_M C_M / (P_S C_S) = (ω_M/ω_S) (P_M/P_S)^{1-ε}

代入 P_j = W/A_j 且 P_j C_j = W L_j，得

    L_M / L_S = (ω_M/ω_S) (A_M/A_S)^{ε-1}                       (★)

于是服务业就业（= 增加值）比重

    s_S = 1 / [1 + (ω_M/ω_S)(A_M/A_S)^{ε-1}]

取对数后 (★) 为线性方程，可用 OLS 估计：
    ln(L_M/L_S) = ln(ω_M/ω_S) + (ε-1) ln(A_M/A_S)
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

    A_M = np.array(A["m"])
    A_S = np.array(A["s"])
    L_M = np.array(L["m"])
    L_S = np.array(L["s"])

    # 非农经济内部的服务业就业比重
    s_S_act = L_S / (L_M + L_S)

    x = np.log(A_M / A_S)
    y = np.log(L_M / L_S)

    # OLS: y = a + b x,  b = ε - 1
    b, a = np.polyfit(x, y, 1)
    yhat = a + b * x
    ss_res = float(np.sum((y - yhat) ** 2))
    ss_tot = float(np.sum((y - y.mean()) ** 2))
    r2 = 1 - ss_res / ss_tot

    eps = 1 + b
    w_M_over_S = float(np.exp(a))
    w_M = w_M_over_S / (1 + w_M_over_S)
    w_S = 1 - w_M

    # 模型隐含的服务业比重
    s_S_mod = 1.0 / (1.0 + w_M_over_S * (A_M / A_S) ** (eps - 1))
    rmse = float(np.sqrt(np.mean((s_S_mod - s_S_act) ** 2)) * 100)

    print("=" * 66)
    print("题5(1)  制造业 / 服务业 两部门模型")
    print("=" * 66)
    print(f"样本区间      : {years[0]}-{years[-1]}（{len(years)} 年）")
    print(f"估计方程      : ln(L_M/L_S) = a + (ε-1)·ln(A_M/A_S)")
    print(f"替代弹性 ε    : {eps:.4f}")
    print(f"权重 ω_M      : {w_M:.4f}   ω_S = {w_S:.4f}")
    print(f"拟合优度 R²   : {r2:.4f}")
    print(f"服务业比重 RMSE: {rmse:.2f} 个百分点")
    print()
    print("年份   实际s_S%  模型s_S%   误差(pp)")
    for y0 in [1978, 1990, 2000, 2010, 2014, 2025]:
        k = years.index(y0)
        print(f"{y0}   {s_S_act[k]*100:7.2f}  {s_S_mod[k]*100:8.2f}  "
              f"{(s_S_mod[k]-s_S_act[k])*100:7.2f}")

    res = {
        "eps": float(eps), "w_M": float(w_M), "w_S": float(w_S), "r2": float(r2),
        "rmse": rmse, "s_S_act": s_S_act.tolist(), "s_S_mod": s_S_mod.tolist(),
        "slope": float(b), "intercept": float(a),
    }
    json.dump(res, open(os.path.join(TMP, "_q51.json"), "w", encoding="utf-8"))
    print("\n结果已写出:", os.path.join(TMP, "_q51.json"))


if __name__ == "__main__":
    main()
