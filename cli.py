# -*- coding: UTF-8 -*-
"""
学习方法诊断专家系统 — Python 命令行交互入口
用法：python3 cli.py
📌 仅供参考：学习方法因人而异，请结合自身情况调整。
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kb import build_study_kb, export_kb, plan, DISCLAIMER  # noqa: E402


OPTION_SETS = {
    "学习阶段": ["小学", "初中", "高中", "大学", "考研", "职场进阶"],
    "科目类型": ["理科", "文科", "语言", "专业技能", "综合"],
    "主要困难": ["记不住", "走神分心", "拖延", "考试紧张", "阅读慢", "笔记乱", "时间不够", "只输入不输出"],
    "每天时长": ["少于1小时", "1-2小时", "2-4小时", "4小时以上"],
    "目标": ["夯实基础", "提分冲刺", "考证过级", "掌握技能", "培养习惯"],
}
MULTI = {"主要困难"}


def choose(title, options, multi=False):
    print(f"\n【{title}】")
    for i, opt in enumerate(options, 1):
        print(f"  {i:>2}. {opt}")
    raw = input("请输入序号（多选以空格分隔，直接回车跳过）: ").strip()
    if not raw:
        return [] if multi else None
    picked = []
    for token in raw.split():
        if token.isdigit() and 1 <= int(token) <= len(options):
            picked.append(options[int(token) - 1])
    if multi:
        return picked
    return picked[0] if picked else None


def main():
    export_kb()
    kb = build_study_kb()
    print("=" * 62)
    print("📚  学习方法诊断专家系统  v2.1")
    print(f"    已加载 {len(kb)} 条规则 · MYCIN CF 不确定性推理")
    print("=" * 62)
    print(DISCLAIMER)

    facts = {}
    for key, options in OPTION_SETS.items():
        val = choose(key, options, multi=(key in MULTI))
        if val:
            facts[key] = val
        elif key in MULTI:
            facts[key] = []

    egg = input("\n神秘暗号（可选，输入后有惊喜）: ").strip()
    if egg:
        facts["彩蛋关键词"] = egg

    print("\n正在推理 ...")
    result = plan(facts, verbose=True)

    print("\n【汇总】")
    print("  问题诊断:", len(result["diagnoses"]), " 建议:", len(result["advice"]))
    print("  规则总数:", result["kb_size"])
    print("\n" + DISCLAIMER)


if __name__ == "__main__":
    main()
