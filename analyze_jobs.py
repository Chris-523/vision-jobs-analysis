# -*- coding: utf-8 -*-
"""
深圳「工业视觉」岗位画像 —— 分析脚本

输入：jobs.csv（parse_jobs.py 的产出）
输出：岗位画像.xlsx（5 个工作表 + 3 张图表）

分析维度：
    1. 薪资分布
    2. 学历要求
    3. 经验要求
    4. 技能关键词
    5. 结论
"""

import re
from collections import Counter
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.chart import BarChart, Reference

HERE = Path(__file__).parent
输入 = HERE / "jobs.csv"
输出 = HERE / "report.xlsx"

# 用来从职位名里统计的关键词
技能词 = [
    "视觉", "算法", "3D", "图像", "深度学习", "机器学习", "模型", "AI",
    "C++", "Python", "嵌入式", "硬件", "机器人", "自动化",
    "销售", "售前", "技术支持", "实施", "调试", "售后",
    "产品", "项目", "管理", "测试",
]

细线 = Side(style="thin", color="D7DFEA")
边框 = Border(left=细线, right=细线, top=细线, bottom=细线)
头填充 = PatternFill("solid", fgColor="16305A")
头字体 = Font(bold=True, color="FFFFFF", size=11)


def 写表(ws, 表头, 行们, 列宽=None):
    ws.append(表头)
    for 格 in ws[1]:
        格.fill = 头填充
        格.font = 头字体
        格.alignment = Alignment(horizontal="center", vertical="center")
        格.border = 边框
    for r in 行们:
        ws.append(list(r))
    for 行 in ws.iter_rows(min_row=2):
        for 格 in 行:
            格.border = 边框
    if 列宽:
        for i, w in enumerate(列宽):
            ws.column_dimensions[chr(ord("A") + i)].width = w


def 加柱状图(ws, 标题, 数据行数, 横向=False, 位置="E2"):
    chart = BarChart()
    chart.type = "bar" if 横向 else "col"
    chart.title = 标题
    chart.x_axis.title = "类别"
    chart.y_axis.title = "数量"
    数据 = Reference(ws, min_col=2, min_row=1, max_row=数据行数 + 1)
    标签 = Reference(ws, min_col=1, min_row=2, max_row=数据行数 + 1)
    chart.add_data(数据, titles_from_data=True)
    chart.set_categories(标签)
    chart.height = 8
    chart.width = 14
    ws.add_chart(chart, 位置)


def main():
    df = pd.read_csv(输入)
    样本量 = len(df)

    # ---------- 薪资分箱
    区间 = [(0, 15), (15, 20), (20, 25), (25, 30), (30, 40), (40, 50), (50, 999)]
    标签们 = []
    计数 = []
    for 低, 高 in 区间:
        名 = f"{低}-{高}K" if 高 < 999 else f"{低}K 以上"
        标签们.append(名)
        计数.append(int(((df["月薪中位K"] >= 低) & (df["月薪中位K"] < 高)).sum()))

    # ---------- 学历 / 经验
    学历统计 = df["学历"].value_counts()
    经验统计 = df["经验"].value_counts()

    # ---------- 技能词频
    词频 = Counter()
    for 名 in df["职位"]:
        for 词 in 技能词:
            if 词.lower() in str(名).lower():
                词频[词] += 1
    Top词 = 词频.most_common(10)

    # ---------- 区域
    def 取区域(s):
        s = str(s)
        return s.split("-")[1] if "-" in s else "深圳（未细分）"
    区域统计 = df["城市"].map(取区域).value_counts()

    # ================= 写 Excel =================
    wb = Workbook()

    # Sheet 1 明细
    ws = wb.active
    ws.title = "岗位明细"
    行们 = [
        [r["职位"], r["公司"], 取区域(r["城市"]), r["薪资原文"],
         r["月薪中位K"], r["年薪万"], r["经验"], r["学历"]]
        for _, r in df.sort_values("月薪中位K", ascending=False).iterrows()
    ]
    写表(ws, ["职位", "公司", "区域", "薪资", "月薪中位K", "年薪万", "经验", "学历"],
         行们, [26, 30, 14, 14, 12, 10, 10, 10])
    ws.freeze_panes = "A2"

    # Sheet 2 薪资分布
    ws2 = wb.create_sheet("薪资分布")
    写表(ws2, ["薪资区间", "岗位数"], list(zip(标签们, 计数)), [14, 10])
    加柱状图(ws2, "薪资分布（月薪）", len(标签们))

    # Sheet 3 学历
    ws3 = wb.create_sheet("学历要求")
    写表(ws3, ["学历", "岗位数"], list(学历统计.items()), [14, 10])
    加柱状图(ws3, "学历要求", len(学历统计), 横向=True)

    # Sheet 4 经验
    ws4 = wb.create_sheet("经验要求")
    写表(ws4, ["经验", "岗位数"], list(经验统计.items()), [14, 10])
    加柱状图(ws4, "经验要求", len(经验统计), 横向=True)

    # Sheet 5 技能
    ws5 = wb.create_sheet("技能关键词")
    写表(ws5, ["关键词", "出现次数"], Top词, [16, 12])
    加柱状图(ws5, "技能关键词 Top 10", len(Top词), 横向=True)

    # Sheet 6 大专可投（本报告的核心洞察）
    ws7 = wb.create_sheet("大专可投")
    可投 = df[df["学历"].isin(["大专", "学历不限"])].sort_values("月薪中位K", ascending=False)
    写表(ws7, ["职位", "公司", "区域", "薪资", "月薪中位K", "经验", "学历"],
         [[r["职位"], r["公司"], 取区域(r["城市"]), r["薪资原文"],
           r["月薪中位K"], r["经验"], r["学历"]] for _, r in 可投.iterrows()],
         [30, 28, 14, 14, 12, 10, 10])
    ws7.freeze_panes = "A2"

    # Sheet 7 结论
    ws6 = wb.create_sheet("结论")
    ws6.append(["指标", "数值"])
    ws6["A1"].font = Font(bold=True, size=12)
    ws6["B1"].font = Font(bold=True, size=12)
    本科以上 = int(df["学历"].isin(["本科", "统招本科", "硕士"]).sum())
    可投数 = len(可投)
    销售数 = int(可投["职位"].str.contains("销售|业务|客户|BD", na=False).sum())
    数据行 = [
        ["样本量", f"{样本量} 条职位（猎聘 4 页搜索结果）"],
        ["月薪中位数", f"{df['月薪中位K'].median():.1f}K"],
        ["月薪平均值", f"{df['月薪中位K'].mean():.1f}K"],
        ["薪资范围", f"{df['月薪中位K'].min():.1f}K ~ {df['月薪中位K'].max():.1f}K"],
        ["要求本科及以上", f"{本科以上} 条（{本科以上/样本量*100:.0f}%）"],
        ["大专 / 学历不限", f"{可投数} 条（{可投数/样本量*100:.0f}%）"],
        ["其中销售类岗位", f"{销售数} 条（占大专可投的 {销售数/可投数*100:.0f}%）"],
        ["最多区域", f"{区域统计.index[0]}（{区域统计.iloc[0]} 条）"],
        ["最热技能", "、".join(f"{w}({n})" for w, n in Top词[:5])],
        ["", ""],
        ["⚠️ 方法说明", "猎聘以社招为主，样本偏向有经验者；应届生应参考校招渠道"],
    ]
    for r in 数据行:
        ws6.append(r)
    ws6.column_dimensions["A"].width = 20
    ws6.column_dimensions["B"].width = 62

    # 保存
    try:
        wb.save(输出)
    except PermissionError:
        print(f"⚠️  保存失败：{输出.name} 正被打开，请先关闭它")
        raise SystemExit(1)

    # ================= 终端摘要 =================
    print("=" * 60)
    print("深圳工业视觉岗位画像 —— 已生成")
    print("=" * 60)
    print(f"样本量：{样本量} 条")
    print(f"输出：{输出.name}")
    print()
    print("=== 薪资分布 ===")
    for 名, n in zip(标签们, 计数):
        print(f"  {名:<10} {'█' * n} {n}")
    print()
    print("=== 学历要求 ===")
    for k, v in 学历统计.items():
        print(f"  {k:<8} {v:>2}")
    print()
    print("=== 技能关键词 Top 10 ===")
    for w, n in Top词:
        print(f"  {w:<10} {'█' * n} {n}")
    print()
    print("=== 区域 ===")
    for k, v in 区域统计.items():
        print(f"  {k:<14} {v:>2}")


if __name__ == "__main__":
    main()
