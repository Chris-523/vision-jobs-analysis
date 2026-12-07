# -*- coding: utf-8 -*-
"""
生成岗位画像的概览图（2×2 组合图），用于 README 和汇报。

输入：jobs.csv
输出：岗位概览.png
"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")                      # 不弹窗口，直接存文件
import matplotlib.pyplot as plt
import pandas as pd

# 中文字体：不设这个，图里的中文会变成方框
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "SimSun"]
plt.rcParams["axes.unicode_minus"] = False

HERE = Path(__file__).parent
df = pd.read_csv(HERE / "jobs.csv")

技能词 = ["视觉", "算法", "销售", "产品", "AI", "3D", "自动化", "机器人",
          "图像", "硬件", "调试", "实施"]

fig, axes = plt.subplots(2, 2, figsize=(13, 9))
fig.suptitle(f"深圳「工业视觉」岗位画像　样本 {len(df)} 条", fontsize=17, fontweight="bold")

# ---------- ① 薪资分布
ax = axes[0][0]
区间 = [(0, 15), (15, 20), (20, 25), (25, 30), (30, 40), (40, 50), (50, 999)]
标签, 数值 = [], []
for 低, 高 in 区间:
    标签.append(f"{低}-{高}" if 高 < 999 else f"{低}+")
    数值.append(int(((df["月薪中位K"] >= 低) & (df["月薪中位K"] < 高)).sum()))
ax.bar(标签, 数值, color="#1F6FEB")
ax.set_title("① 月薪分布（单位 K）", fontsize=13)
ax.set_ylabel("岗位数")
for i, v in enumerate(数值):
    ax.text(i, v + 0.5, str(v), ha="center", fontsize=9)
ax.grid(axis="y", alpha=0.3)

# ---------- ② 学历要求
ax = axes[0][1]
学历 = df["学历"].value_counts()
颜色 = ["#1F6FEB" if x in ("本科", "统招本科", "硕士") else "#E8930C" for x in 学历.index]
ax.barh(list(学历.index)[::-1], list(学历.values)[::-1], color=颜色[::-1])
ax.set_title("② 学历要求（橙色 = 大专可投）", fontsize=13)
ax.set_xlabel("岗位数")
for i, v in enumerate(list(学历.values)[::-1]):
    ax.text(v + 0.4, i, str(v), va="center", fontsize=9)
ax.grid(axis="x", alpha=0.3)

# ---------- ③ 经验要求
ax = axes[1][0]
经验 = df["经验"].value_counts().head(8)
ax.barh(list(经验.index)[::-1], list(经验.values)[::-1], color="#12A47A")
ax.set_title("③ 经验要求 Top 8", fontsize=13)
ax.set_xlabel("岗位数")
for i, v in enumerate(list(经验.values)[::-1]):
    ax.text(v + 0.4, i, str(v), va="center", fontsize=9)
ax.grid(axis="x", alpha=0.3)

# ---------- ④ 技能关键词
ax = axes[1][1]
词频 = []
for w in 技能词:
    n = int(df["职位"].str.contains(w, case=False, na=False).sum())
    if n:
        词频.append((w, n))
词频.sort(key=lambda x: x[1])
ax.barh([w for w, _ in 词频], [n for _, n in 词频], color="#6D46D9")
ax.set_title("④ 职位名里的技能关键词", fontsize=13)
ax.set_xlabel("出现次数")
for i, (_, n) in enumerate(词频):
    ax.text(n + 0.4, i, str(n), va="center", fontsize=9)
ax.grid(axis="x", alpha=0.3)

plt.tight_layout(rect=[0, 0, 1, 0.96])
输出 = HERE / "overview.png"
plt.savefig(输出, dpi=140, bbox_inches="tight", facecolor="white")
print("已生成：", 输出.name, f"（{输出.stat().st_size/1024:.0f} KB）")
