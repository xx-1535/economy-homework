# -*- coding: utf-8 -*-
"""
run_all.py
第一章 练习题5 —— 一键复现全部结果

按 01 → 02 → 03 → 04 → 05 的顺序依次运行：
    01_clean_data.py   读 01_原始数据，生成 03_output/data_clean.xlsx
    02_q5_1.py         题5(1) 两部门模型
    03_q5_2.py         题5(2) 三部门一般均衡
    04_results.py      生成 03_output/results.xlsx
    05_figures.py      生成 03_output/figures/*.png

用法（在本目录下）：
    python run_all.py

依赖：openpyxl、numpy、matplotlib
"""

import os
import sys
import time
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = [
    "01_clean_data.py",
    "02_q5_1.py",
    "03_q5_2.py",
    "04_results.py",
    "05_figures.py",
]


def main():
    # 让本脚本的输出与子进程输出按时间顺序交错显示
    try:
        sys.stdout.reconfigure(line_buffering=True)
    except Exception:
        pass

    # 用当前解释器，避免 PATH 里的 python 与当前环境不一致
    py = sys.executable
    # 防止子进程在非 UTF-8 控制台打印希腊字母时崩溃
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8:replace"

    t0 = time.time()
    for i, name in enumerate(SCRIPTS, 1):
        path = os.path.join(HERE, name)
        if not os.path.exists(path):
            print("[错误] 找不到脚本：%s" % name)
            return 2
        print("\n" + "=" * 62)
        print("[%d/%d] %s" % (i, len(SCRIPTS), name))
        print("=" * 62)
        r = subprocess.run([py, path], cwd=HERE, env=env)
        if r.returncode != 0:
            print("\n[中止] %s 运行失败（返回码 %d），后续脚本未执行。" % (name, r.returncode))
            return r.returncode

    print("\n" + "=" * 62)
    print("全部完成，用时 %.1f 秒。" % (time.time() - t0))
    print("结果目录：%s" % os.path.join(os.path.dirname(HERE), "03_output"))
    print("=" * 62)
    return 0


if __name__ == "__main__":
    sys.exit(main())
