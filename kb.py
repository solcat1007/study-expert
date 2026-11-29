# -*- coding: UTF-8 -*-
"""
学习方法诊断专家系统 —— 领域知识库
==================================
复用 /workspace/newrepos/expert-system/engine/core.py 的推理内核。
事实：学习阶段 + 科目类型 + 主要困难(多选) + 每天时长 + 目标。
结论：问题诊断 + 置信度 + 方法推荐 + 具体执行计划。
27 条产生式规则（25 常规 + 2 隐藏），仅供参考。
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "expert-system", "engine"))
from core import KnowledgeBase, Rule, Condition, Action, Operator, Fact, InferenceEngine  # noqa: E402


EGG_SECRET = "solcat学霸笔记"
EGG_DEV = "开发者模式"
DISCLAIMER = (
    "本系统仅供学习方法科普与自我反思参考，不构成个性化教学、心理评估或学业承诺。"
    "请结合自身情况，并咨询老师、家长或专业人士后调整。"
)


def build_study_kb() -> KnowledgeBase:
    kb = KnowledgeBase(
        "学习方法诊断专家系统",
        "基于学习阶段、科目类型、主要困难、每天时长与目标，用 CF 不确定性推理诊断学习问题并给出执行计划 —— 仅供参考",
    )
    kb.version = "2.1"
    kb.author = "SOLCAT Expert Systems Lab"
    kb.meta = {"disclaimer": DISCLAIMER, "egg": EGG_SECRET}

    C = KnowledgeBase.condition
    A = KnowledgeBase.action
    O = Operator

    def r(rule_id, name, conds, acts, cf=0.9, priority=0, desc=""):
        kb.add(Rule(rule_id, name, conds, acts, cf=cf, priority=priority,
                    description=desc, tags={"学习方法", "诊断"}))

    def diff(name):
        return C("主要困难", O.CONTAINS, name)

    def stage(*names):
        return C("学习阶段", O.IN, list(names))

    def subj(*names):
        return C("科目类型", O.IN, list(names))

    def goal(name):
        return C("目标", O.EQ, name)

    def diag(name):
        return A("诊断:" + name, name, 1.0, "assert")

    def advice(rule_id, text):
        return A("建议·" + rule_id, text, 1.0, "recommend")

    # ========== 记忆与复习 ==========
    r("ST-01", "理科记忆编码不足", [
        diff("记不住"), subj("理科", "专业技能"),
    ], [
        diag("记忆编码不足"),
        advice("ST-01", "理科靠理解而非硬背。执行计划：每个公式/定理先用自己的话讲一遍（费曼技巧）；当天做 3 道变式题；睡前用 5 分钟主动回忆要点，第 2/4/7 天各复习一次。"),
    ], cf=0.88, priority=11)

    r("ST-02", "文科语言记忆编码不足", [
        diff("记不住"), subj("文科", "语言", "综合"),
    ], [
        diag("记忆编码不足"),
        advice("ST-02", "执行计划：把零散知识点编成思维导图或故事链（联想记忆）；用「主动回忆」代替反复看；按艾宾浩斯节奏在 1 天后、3 天后、7 天后回顾，每次只看关键词。"),
    ], cf=0.86, priority=10)

    r("ST-03", "复习计划缺失", [
        diff("记不住"), stage("高中", "考研"),
        C("每天时长", O.IN, ["2-4小时", "4小时以上"]),
    ], [
        diag("复习计划缺失"),
        advice("ST-03", "问题在于只学不复习。执行计划：建立一张艾宾浩斯复习表，新内容当天、1 天、3 天、7 天、15 天各回顾一次；每天固定 20 分钟专门复习旧内容，用错题本标记反复遗忘点。"),
    ], cf=0.90, priority=13)

    # ========== 专注力 ==========
    r("ST-04", "注意力涣散", [
        diff("走神分心"), C("每天时长", O.EQ, "1-2小时"),
    ], [
        diag("注意力涣散"),
        advice("ST-04", "执行计划：采用 25 分钟番茄钟（专注 25 分钟 + 休息 5 分钟）；学习时手机放到另一个房间或开启专注模式；桌面只留当前任务所需材料。"),
    ], cf=0.87, priority=11)

    r("ST-05", "任务切换导致专注不足", [
        diff("走神分心"), subj("语言", "理科"),
    ], [
        diag("专注力被任务切换消耗"),
        advice("ST-05", "执行计划：一次只做一件事，规定单一任务的时间盒；把「查资料」「回消息」集中到固定时段；每次走神后用一个手势提醒自己回到当前题。"),
    ], cf=0.84, priority=9)

    r("ST-06", "深度工作能力弱", [
        diff("走神分心"), stage("大学", "职场进阶"),
    ], [
        diag("深度工作能力不足"),
        advice("ST-06", "执行计划：每天安排一个 90 分钟不受打扰的深度工作块（关通知、退房静音）；先写「本次要产出的结果」再开始；用计时器记录专注时长并每周复盘。"),
    ], cf=0.85, priority=10)

    # ========== 拖延 ==========
    r("ST-07", "启动困难", [
        diff("拖延"), C("每天时长", O.EQ, "少于1小时"),
    ], [
        diag("启动困难"),
        advice("ST-07", "执行计划：使用「5 分钟启动法」——只承诺做 5 分钟，通常开始后就能继续；把任务缩小到「打开书/写下第一题」这种 2 分钟可完成的动作；完成后给自己一个小奖励。"),
    ], cf=0.89, priority=12)

    r("ST-08", "习惯未建立", [
        diff("拖延"), goal("培养习惯"),
    ], [
        diag("学习习惯未建立"),
        advice("ST-08", "执行计划：用「习惯叠加」把学习绑在固定动作后（如晚饭后立刻学 20 分钟）；连续打卡 21 天；每天只要求最低量，保住连续性比强度更重要。"),
    ], cf=0.86, priority=10)

    r("ST-09", "任务过大导致逃避", [
        diff("拖延"), stage("考研", "职场进阶"),
    ], [
        diag("任务过大导致逃避"),
        advice("ST-09", "执行计划：把大目标拆成周计划→日清单→25 分钟可完成的小步骤；用「两分钟法则」——两分钟能做的立刻做；每晚写下明天最重要的三件事。"),
    ], cf=0.88, priority=11)

    # ========== 考试焦虑 ==========
    r("ST-10", "考试焦虑", [
        diff("考试紧张"), stage("高中", "考研"),
    ], [
        diag("考试焦虑"),
        advice("ST-10", "执行计划：考前做 3 次限时模拟考做脱敏训练；上场前用 4-7-8 呼吸法（吸气 4 秒、屏息 7 秒、呼气 8 秒）三轮；把「我必须考好」换成「我按步骤把会的题做完」。"),
    ], cf=0.92, priority=14)

    r("ST-11", "结果导向焦虑", [
        diff("考试紧张"), goal("提分冲刺"),
    ], [
        diag("结果导向焦虑"),
        advice("ST-11", "执行计划：把目标从分数改成过程指标（如「每天弄懂 5 道错题」）；建立错题复盘表，只追踪可控行为；考前一周减少新题，专注已知薄弱点。"),
    ], cf=0.87, priority=11)

    r("ST-12", "焦虑损耗工作记忆", [
        diff("考试紧张"), subj("理科"),
    ], [
        diag("焦虑导致工作记忆下降"),
        advice("ST-12", "执行计划：考前把公式、易错点写成一张「一页纸清单」，上场先默一遍把负担外置；遇到卡壳先跳题，避免思维反刍；用表达性书写（考前 10 分钟写下担忧）释放焦虑。"),
    ], cf=0.85, priority=10)

    # ========== 阅读效率 ==========
    r("ST-13", "阅读方法低效", [
        diff("阅读慢"), subj("文科", "综合"),
    ], [
        diag("阅读方法低效"),
        advice("ST-13", "执行计划：用 SQ3R（浏览→提问→阅读→复述→复习）；先看目录和小标题建立框架；每段读完用一句话概括，训练略读与精读切换。"),
    ], cf=0.86, priority=10)

    r("ST-14", "信息提取速度不足", [
        diff("阅读慢"), goal("考证过级"),
    ], [
        diag("信息提取速度不足"),
        advice("ST-14", "执行计划：先读题干再读材料，带着问题定位关键词；每天做 2 篇限时阅读并记录用时；整理高频考点词表，提升识别速度。"),
    ], cf=0.83, priority=9)

    r("ST-25", "语言输入输出失衡", [
        diff("阅读慢"), subj("语言"),
    ], [
        diag("语言输入输出失衡"),
        advice("ST-25", "执行计划：建立「听说读写」闭环——每天 15 分钟听力、10 分钟朗读、5 分钟写日记；阅读时摘抄好句并立刻仿写一句，把输入转为输出。"),
    ], cf=0.83, priority=9)

    # ========== 笔记系统 ==========
    r("ST-15", "笔记系统缺失", [
        diff("笔记乱"), subj("文科", "综合", "语言"),
    ], [
        diag("笔记系统缺失"),
        advice("ST-15", "执行计划：改用康奈尔笔记法（线索栏 + 笔记栏 + 总结栏）；每页底部用 2 句话总结；每周日用 20 分钟整理并只回顾线索栏。"),
    ], cf=0.87, priority=11)

    r("ST-16", "笔记缺乏结构", [
        diff("笔记乱"), subj("理科", "专业技能"),
    ], [
        diag("笔记缺乏结构"),
        advice("ST-16", "执行计划：用「概念—公式—典型题—易错点」四段式记笔记；错题单独建本并标注错因；每章画一张知识结构图，把孤立笔记连成网络。"),
    ], cf=0.85, priority=10)

    # ========== 时间管理 ==========
    r("ST-17", "时间分配不当", [
        diff("时间不够"), C("每天时长", O.EQ, "1-2小时"),
    ], [
        diag("时间分配不当"),
        advice("ST-17", "执行计划：用时间块规划法，把 1-2 小时切成 2 个专注块并写明产出；用「重要-紧急」四象限先做重要不紧急的事；每天留 10 分钟缓冲应对意外。"),
    ], cf=0.88, priority=11)

    r("ST-18", "精力投入错配", [
        diff("时间不够"), goal("提分冲刺"),
    ], [
        diag("精力投入错配"),
        advice("ST-18", "执行计划：用二八法则，把 80% 时间投到高频考点和薄弱题型；统计最近 3 次试卷失分分布，按失分多少排序复习；放弃低收益的机械抄写。"),
    ], cf=0.84, priority=9)

    r("ST-19", "多任务冲突", [
        diff("时间不够"), stage("大学", "职场进阶"),
    ], [
        diag("多任务冲突"),
        advice("ST-19", "执行计划：做一张周计划，把课程、工作、复习放进同一时间轴；按精力高峰安排最难任务；每周复盘一次哪些任务可以合并、Delegation 或取消。"),
    ], cf=0.86, priority=10)

    # ========== 输出与迁移 ==========
    r("ST-20", "练习迁移不足", [
        diff("只输入不输出"), subj("理科", "专业技能"),
    ], [
        diag("练习迁移不足"),
        advice("ST-20", "执行计划：看完一个知识点立刻合上书做 3 道题；建立「做题—对答案—归因—重做」闭环；每周挑 1 道综合题独立完整求解，训练知识迁移。"),
    ], cf=0.90, priority=13)

    r("ST-21", "输出环节缺失", [
        diff("只输入不输出"), goal("掌握技能"),
    ], [
        diag("输出环节缺失"),
        advice("ST-21", "执行计划：以项目驱动学习——每学完一个模块做一个可展示的小作品；用费曼技巧讲给别人听；在社区或博客输出 1 篇总结，接受反馈。"),
    ], cf=0.88, priority=11)

    # ========== 综合画像 ==========
    r("ST-22", "高强度低效", [
        stage("高中", "考研"), goal("提分冲刺"),
        C("每天时长", O.EQ, "4小时以上"),
    ], [
        diag("高强度低效"),
        advice("ST-22", "执行计划：保证 7 小时睡眠与每日 30 分钟运动；每学 50 分钟休息 10 分钟；每周做一次学习复盘，删掉无效时长，把精力留给高回报任务。"),
    ], cf=0.82, priority=8)

    r("ST-23", "低龄学习习惯未建立", [
        stage("小学", "初中"), diff("拖延"),
    ], [
        diag("学习习惯未建立"),
        advice("ST-23", "执行计划：建立固定作息与固定学习角；家长用陪伴而非催促，采用「任务清单 + 完成后自主安排」的正向激励；每次专注不超过 20 分钟。"),
    ], cf=0.84, priority=9)

    r("ST-24", "投入不足", [
        C("每天时长", O.EQ, "少于1小时"), goal("夯实基础"),
    ], [
        diag("有效投入不足"),
        advice("ST-24", "执行计划：先从每天 15 分钟起步，固定时段雷打不动；用微习惯降低启动阻力；两周后视状态逐步延长到 30 分钟，优先补最薄弱的基础环节。"),
    ], cf=0.80, priority=7)

    # ========== 彩蛋（隐藏规则）==========
    r("ST-EGG-01", "【隐藏】SOLCAT 学霸模式 · 过目不忘", [
        C("彩蛋关键词", O.EQ, EGG_SECRET),
    ], [
        diag("SOLCAT 学霸模式 · 过目不忘"),
        advice("ST-EGG-01", "隐藏诊断解锁：你已触及学习方法的龙之领域。秘籍：把知识教给一个假想的学生、给每个概念配一个画面、睡前在脑海里过一遍今日清单。推理，是一件很酷的事。"),
    ], cf=0.98, priority=99, desc="输入暗号 solcat学霸笔记 解锁")

    r("ST-EGG-02", "【隐藏】开发者模式", [
        C(EGG_DEV, O.TRUE, True),
    ], [
        diag("SOLCAT 实验室首席学习官"),
        advice("ST-EGG-02", "Konami 秘籍生效：全部规则已展开，你的学习方法由你自己书写。保持好奇，保持复盘。"),
    ], cf=0.98, priority=98, desc="Konami ↑↑↓↓←→←→BA 解锁")

    return kb


def plan(profile: dict, verbose: bool = True) -> dict:
    """给定画像事实字典，运行学习方法诊断推理。"""
    kb = build_study_kb()
    eng = InferenceEngine(kb)
    facts = [Fact(k, v) for k, v in profile.items()]
    wm = eng.forward(facts)

    diagnoses = [
        {"name": f.value, "cf": round(f.cf, 3), "source": f.source}
        for k, f in wm.items() if k.startswith("诊断:") and f.cf > 0
    ]
    diagnoses.sort(key=lambda x: -x["cf"])
    advices = [
        {"text": f.value, "cf": round(f.cf, 3)}
        for k, f in wm.items() if k.startswith("建议·") and f.cf > 0
    ]
    advices.sort(key=lambda x: -x["cf"])

    if verbose:
        print("=" * 62)
        print("📚  学习方法诊断专家系统  v2.1")
        print("=" * 62)
        print("输入画像:", profile)
        print("\n【问题诊断】")
        for d in diagnoses:
            print(f"  • {d['name']}  置信度 {d['cf']:.1%}  ({d['source']})")
        print("\n【方法推荐与执行计划】")
        for a in advices:
            print(f"  → {a['text']}  ({a['cf']:.0%})")
        print("\n【推理轨迹】")
        for line in eng.get_explanation().timeline():
            print("  " + line)
        print("\n" + DISCLAIMER)

    return {
        "diagnoses": diagnoses,
        "advice": advices,
        "trace": eng.get_explanation().to_dict(),
        "kb_size": len(kb),
    }


def export_kb(path=None):
    kb = build_study_kb()
    path = path or os.path.join(os.path.dirname(os.path.abspath(__file__)), "kb.json")
    kb.save(path)
    return path


if __name__ == "__main__":
    export_kb()
    print("已导出 kb.json，规则数:", len(build_study_kb()))
    plan({
        "学习阶段": "高中",
        "科目类型": "理科",
        "主要困难": ["记不住", "考试紧张", "只输入不输出"],
        "每天时长": "2-4小时",
        "目标": "提分冲刺",
    })
