# -*- coding: utf-8 -*-
"""
从猎聘页面复制的文字里，提取出结构化的职位数据。

输入：liepin_text.txt（浏览器里 Ctrl+A / Ctrl+C 复制出来的纯文字）
输出：jobs.csv

解析思路：
    页面里每条职位的格式是固定的 ——
        职位名
        【
        城市-区域
        】
        薪资
        经验
        学历
        公司
        行业+规模
    所以用「【 ... 】」当分隔符，往后数几行就能拿到各个字段。
"""

import re
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent
源文件模式 = "liepin_text*.txt"       # 自动读取 liepin_text.txt、liepin_text_2.txt ……
输出文件 = HERE / "jobs.csv"


def 解析薪资(文本):
    """把 '25-50k·15薪' / '30-55k' 解析成 (最低K, 最高K, 几薪)。解析不了返回 (None, None, None)。"""
    m = re.search(r"(\d+)\s*-\s*(\d+)\s*k", 文本)
    if m:
        低, 高 = int(m.group(1)), int(m.group(2))
        薪 = re.search(r"·\s*(\d+)\s*薪", 文本)
        return 低, 高, (int(薪.group(1)) if 薪 else 12)
    m = re.search(r"(\d+)\s*k", 文本)
    if m:
        v = int(m.group(1))
        return v, v, 12
    return None, None, None


def 解析():
    文件们 = sorted(HERE.glob(源文件模式))
    if not 文件们:
        raise SystemExit(f"没找到 {源文件模式}，先把网页文字保存到 {HERE}")

    print(f"读取 {len(文件们)} 个文本文件：")
    for f in 文件们:
        print(f"  - {f.name}（{f.stat().st_size / 1024:.1f} KB）")
    print()

    文本 = "\n".join(f.read_text(encoding="utf-8", errors="ignore") for f in 文件们)
    行 = [l.strip() for l in 文本.splitlines() if l.strip()]

    职位们 = []
    for i, 行内容 in enumerate(行):
        if 行内容 != "【":
            continue
        # 结构检查：必须有 】，且前后字段齐全
        try:
            if 行[i + 2] != "】":
                continue
            地点 = 行[i + 1]
            薪资原文 = 行[i + 3]
            经验 = 行[i + 4]
            学历 = 行[i + 5]
            公司 = 行[i + 6]
            行业 = 行[i + 7]
            职位名 = 行[i - 1]
        except IndexError:
            continue

        低, 高, 薪数 = 解析薪资(薪资原文)
        if 低 is None:
            continue

        # 有些公司字段其实是招聘人（"某某·猎头顾问"），过滤掉
        if "·" in 公司 and ("顾问" in 公司 or "经理" in 公司 or "总监" in 公司):
            continue

        职位们.append({
            "职位": 职位名,
            "城市": 地点,
            "薪资原文": 薪资原文,
            "薪资下限K": 低,
            "薪资上限K": 高,
            "月薪中位K": round((低 + 高) / 2, 1),
            "年薪万": round((低 + 高) / 2 * 薪数 / 10, 1),
            "经验": 经验,
            "学历": 学历,
            "公司": 公司,
            "行业": 行业,
        })

    # 去重（同公司同职位只留一条）
    df = pd.DataFrame(职位们).drop_duplicates(subset=["公司", "职位"])
    return df


def main():
    df = 解析()
    if df.empty:
        raise SystemExit("没解析出职位，检查 liepin_text.txt 的内容")

    df.to_csv(输出文件, index=False, encoding="utf-8-sig")

    print("=" * 60)
    print("解析完成")
    print("=" * 60)
    print(f"提取到 {len(df)} 条职位  →  已保存 {输出文件.name}")
    print()
    print("=== 前 8 条 ===")
    列 = ["职位", "城市", "月薪中位K", "经验", "学历", "公司"]
    print(df[列].head(8).to_string(index=False, max_colwidth=22))
    print()
    print("=== 薪资概览（月薪，单位 K）===")
    print(f"  中位数 {df['月薪中位K'].median():.1f}K")
    print(f"  平均   {df['月薪中位K'].mean():.1f}K")
    print(f"  最低   {df['月薪中位K'].min():.1f}K")
    print(f"  最高   {df['月薪中位K'].max():.1f}K")
    print()
    print("=== 学历要求 ===")
    for k, v in df["学历"].value_counts().items():
        print(f"  {k:<10} {v:>2} 条")
    print()
    print("=== 经验要求 ===")
    for k, v in df["经验"].value_counts().items():
        print(f"  {k:<10} {v:>2} 条")


if __name__ == "__main__":
    main()
