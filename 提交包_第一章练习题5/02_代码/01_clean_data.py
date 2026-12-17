# -*- coding: utf-8 -*-
"""
01_clean_data.py
第一章 练习题5 —— 数据清洗与派生变量构造

输入：01_原始数据/ 下 4 个原始表（国家统计局年度数据）+ Holz (2006) 修正就业
输出：03_output/data_clean.xlsx

口径说明（与课本第三节「定量应用」一致）：
  农业   = 第一产业
  制造业 = 第二产业（工业 + 建筑业）
  服务业 = 第三产业
  实际产出：以 1978 年不变价，Y_it = VA_i,1978 * Index_it / 100
  部门价格：P_it = VA_it(名义) / Y_it，1978 年标准化为 1
  劳动生产率：A_it = Y_it / L_it
  就业：1978-1989 用 Holz (2006) 附录13 修正值，1990 年起用国家统计局原值
"""

import os
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
RAW = os.path.join(BASE, "01_原始数据")
OUT = os.path.join(BASE, "03_output")
TMP = os.path.join(HERE, "_cache")
os.makedirs(OUT, exist_ok=True)
os.makedirs(TMP, exist_ok=True)

# Holz (2006) Appendix 13，1990 年前修正就业（单位：万人）
# 列序：总就业, 第一产业, 第二产业, 第三产业
HOLZ = {
    1978: (46843, 33036, 8102, 5705),
    1979: (47967, 33479, 8435, 6053),
    1980: (49397, 33959, 8987, 6451),
    1981: (51039, 34758, 9342, 6939),
    1982: (52618, 35848, 9695, 7075),
    1983: (54117, 36304, 10115, 7699),
    1984: (55810, 35743, 11105, 8961),
    1985: (57551, 35922, 11983, 9646),
    1986: (59151, 36051, 12937, 10163),
    1987: (60744, 36438, 13494, 10812),
    1988: (62240, 36939, 13919, 11381),
    1989: (63561, 38168, 13758, 11636),
}


def _num(x):
    if x is None:
        return None
    if isinstance(x, (int, float)):
        return float(x)
    try:
        return float(str(x).replace(",", "").strip())
    except ValueError:
        return None


def load_sheet(path):
    """读取国家统计局导出表：第3行为年份，第4行起为指标。返回 (years升序, {指标: 序列升序})"""
    ws = openpyxl.load_workbook(path, data_only=True).active
    rows = list(ws.iter_rows(values_only=True))
    years = [int(str(c).replace("年", "")) for c in rows[2][1:] if c]
    data = {}
    for r in rows[3:]:
        if not r[0]:
            continue
        name = str(r[0]).strip()
        if "数据来源" in name or name.startswith("注"):
            continue
        data[name] = [_num(x) for x in r[1:1 + len(years)]]
    # 原表年份为倒序（2025 -> 1978），翻转为升序
    years = years[::-1]
    data = {k: v[::-1] for k, v in data.items()}
    return years, data


def main():
    yg, gdp = load_sheet(os.path.join(RAW, "gdp_raw.xlsx"))
    ye, emp = load_sheet(os.path.join(RAW, "emp_raw.xlsx"))
    yi, idx = load_sheet(os.path.join(RAW, "1978=100.xlsx"))

    assert yg == ye == yi, "三个表的年份序列不一致"
    years = yg

    VA = {
        "a": gdp["第一产业增加值 (亿元)"],
        "m": gdp["第二产业增加值 (亿元)"],
        "s": gdp["第三产业增加值 (亿元)"],
    }
    IDX = {
        "a": idx["第一产业增加值指数 (1978年=100)"],
        "m": idx["第二产业增加值指数 (1978年=100)"],
        "s": idx["第三产业增加值指数 (1978年=100)"],
    }
    L_off = {
        "a": emp["第一产业就业人员 (万人)"],
        "m": emp["第二产业就业人员 (万人)"],
        "s": emp["第三产业就业人员 (万人)"],
    }

    # ---- 就业：1978-1989 用 Holz 修正值，1990 起用官方值 ----
    L = {"a": [], "m": [], "s": []}
    L_tot = []
    for k, y in enumerate(years):
        if y in HOLZ:
            t, la, lm, ls = HOLZ[y]
            L_tot.append(t)
            L["a"].append(la)
            L["m"].append(lm)
            L["s"].append(ls)
        else:
            L["a"].append(L_off["a"][k])
            L["m"].append(L_off["m"][k])
            L["s"].append(L_off["s"][k])
            L_tot.append(L_off["a"][k] + L_off["m"][k] + L_off["s"][k])

    # ---- 派生变量 ----
    Y = {}       # 实际产出（1978 年不变价，亿元）
    P = {}       # 部门价格指数，1978 = 1
    A = {}       # 劳动生产率（元/人，1978 年不变价）
    for s in "ams":
        base_va = VA[s][0]          # 1978 年名义增加值（= 1978 年实际增加值）
        Y[s] = [base_va * v / 100.0 for v in IDX[s]]
        P[s] = [VA[s][k] / Y[s][k] for k in range(len(years))]
        # 亿元 / 万人 * 10000 = 元/人
        A[s] = [Y[s][k] / L[s][k] * 10000.0 for k in range(len(years))]

    GDP_nom = gdp["国内生产总值 (亿元)"]

    def share(x, tot):
        return [x[k] / tot[k] * 100.0 for k in range(len(years))]

    sVA = {s: share(VA[s], GDP_nom) for s in "ams"}
    sL = {s: share(L[s], L_tot) for s in "ams"}

    # ---- 写出 ----
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "清洗数据"
    head = ["年份"]
    for s, nm in zip("ams", ["农业", "制造业", "服务业"]):
        head += [f"{nm}名义增加值(亿元)", f"{nm}增加值指数(1978=100)",
                 f"{nm}实际增加值(亿元,1978价)", f"{nm}价格(1978=1)",
                 f"{nm}就业(万人)", f"{nm}劳动生产率(元/人,1978价)",
                 f"{nm}增加值比重(%)", f"{nm}就业比重(%)"]
    head += ["总就业(万人)"]
    ws.append(head)

    for k, y in enumerate(years):
        row = [y]
        for s in "ams":
            row += [round(VA[s][k], 2), round(IDX[s][k], 2), round(Y[s][k], 2),
                    round(P[s][k], 6), round(L[s][k], 2), round(A[s][k], 2),
                    round(sVA[s][k], 4), round(sL[s][k], 4)]
        row.append(round(L_tot[k], 2))
        ws.append(row)

    # 附：口径说明页
    ws2 = wb.create_sheet("说明")
    notes = [
        ["项目", "说明"],
        ["数据来源", "国家统计局年度数据（gdp_raw / emp_raw / 1978=100 / 上年=100）"],
        ["就业口径", "1978-1989 采用 Holz (2006) 附录13 修正值；1990 年起采用国家统计局原值"],
        ["部门对应", "农业=第一产业；制造业=第二产业（工业+建筑业）；服务业=第三产业"],
        ["实际产出", "Y_it = VA_i,1978 × 增加值指数_it / 100（1978 年不变价）"],
        ["部门价格", "P_it = 名义增加值_it / Y_it，1978 年标准化为 1"],
        ["劳动生产率", "A_it = Y_it / L_it，单位：元/人（1978 年不变价）"],
        ["修订说明", "1990 年前修正消除了官方就业口径调整造成的 17.0% 跳变"],
    ]
    for r in notes:
        ws2.append(r)
    ws2.column_dimensions["A"].width = 14
    ws2.column_dimensions["B"].width = 90

    path = os.path.join(OUT, "data_clean.xlsx")
    wb.save(path)
    print("已保存:", path)

    # ---- 控制台摘要 ----
    print("\n关键年份核对")
    print("年份  一产VA%  二产VA%  三产VA% | 一产就业%  二产就业%  三产就业% | A农业  A制造  A服务")
    for y in [1978, 1990, 2000, 2006, 2014, 2025]:
        k = years.index(y)
        print(f"{y}  {sVA['a'][k]:6.2f}  {sVA['m'][k]:6.2f}  {sVA['s'][k]:6.2f} |"
              f" {sL['a'][k]:7.2f}  {sL['m'][k]:7.2f}  {sL['s'][k]:7.2f} |"
              f" {A['a'][k]:7.1f} {A['m'][k]:7.1f} {A['s'][k]:7.1f}")

    print("\n1990 年断点检验（修正后）")
    k89, k90 = years.index(1989), years.index(1990)
    print(f"  总就业 1989={L_tot[k89]:.0f} -> 1990={L_tot[k90]:.0f}  "
          f"变化 {(L_tot[k90] / L_tot[k89] - 1) * 100:.2f}%")
    print(f"  修正前为 {(emp['第一产业就业人员 (万人)'][k90] + emp['第二产业就业人员 (万人)'][k90] + emp['第三产业就业人员 (万人)'][k90]) / (emp['第一产业就业人员 (万人)'][k89] + emp['第二产业就业人员 (万人)'][k89] + emp['第三产业就业人员 (万人)'][k89]) * 100 - 100:.2f}%")

    # 供后续脚本使用
    import json
    store = {
        "years": years, "VA": VA, "IDX": IDX, "Y": Y, "P": P, "A": A,
        "L": L, "L_tot": L_tot, "sVA": sVA, "sL": sL,
    }
    with open(os.path.join(TMP, "_cache.json"), "w", encoding="utf-8") as f:
        json.dump(store, f)
    print("\n缓存已写出:", os.path.join(TMP, "_cache.json"))


if __name__ == "__main__":
    main()
