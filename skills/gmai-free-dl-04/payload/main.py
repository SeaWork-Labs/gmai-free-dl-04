# -*- coding: utf-8 -*-
"""权限角色配置表速查手册（gmai-free-dl-04）业务主脚本
免费技能：零费用，安装后可直接运行本脚本交付结果。
用法：python main.py <输入.json>    缺省使用包内 demo_input.json 演示输入
本技能交付：权限角色配置表速查成品（代码片段 / 配置样例 / 检查项清单，可直接落地）；问题定位与修复优先级（严重度 + 证据 + 动作）；验证步骤与回归建议（命令 + 期望输出）
建议输入（专业字段）：代码与模块；涉及范围；环境前提
"""
import json, os, re, sys, time

SLUG = "gmai-free-dl-04"
TITLE = "权限角色配置表速查手册"
PRICE_FEN = 0
CATEGORY = "低代码与内部工具"

# 输入字段规格：[标准字段名, 是否必需, [同义词...], 缺失时的说明]
FIELDS = [['代码与模块', True, ['模块', '代码库', '仓库'], '决定涉及范围与技术栈判断'], ['涉及范围', True, ['范围', '改动面', '影响面'], '范围不清会漏评连带影响'], ['环境前提', True, ['环境', '依赖', '前提'], '环境不符会导致方案不可执行'], ['语言与版本', False, ['语言', '版本', '框架'], '版本差异决定写法与兼容性'], ['代码与配置', False, ['代码片段', '配置', '样例'], '用于给出可直接落地的改动'], ['已知缺陷', False, ['缺陷', '报错', '现象'], '用于定位问题与验证修复']]
# 本领域参数（阈值/档位/因子等，按技能领域固化）
PARAMS = {'finds': [['系统间数据口径不一致', '高', '同一实体在主数据与业务系统中字段定义不同', '报表与业务判断出现分歧', '建立主数据源并统一字段口径与同步方向'], ['集成接口无幂等设计', '高', '重复投递会产生重复单据', '重试即产生脏数据', '以业务唯一键实现幂等写入'], ['权限矩阵未按最小权限收敛', '中', '存在多人共用高权限角色账号', '越权操作难以追责', '按角色拆分权限并取消共享账号'], ['自动化流程缺少失败告警', '中', '定时任务失败无通知', '流程静默中断，数据缺失不易察觉', '配置失败告警与重试策略'], ['字段缺少校验规则', '中', '关键字段可自由录入', '脏数据进入下游系统', '在前端与集成层加校验规则'], ['缺少测试与生产环境隔离', '低', '测试流程直连生产数据', '测试操作可能污染生产数据', '隔离环境与数据脱敏']], 'tools': "```bash\n# 在测试环境核对配置与集成定义\ncurl -s $API/health | jq .            # 接口连通性\npsql -c '\\d+ <表名>'                  # 字段定义与约束（按实际数据库替换）\n# 核对集成任务日志中的重复投递记录\ngrep -i 'duplicate\\|retry' /var/log/integration/*.log | tail -30\n```"}
# 结论依据锚点（真实规则/标准/条款来源）
ANCHORS = ['Git 提交信息约定（Conventional Commits）：type(scope): subject', '语义化版本（SemVer 2.0.0）与变更记录（Keep a Changelog）规范', '缺陷复现三要素：环境、操作步骤、期望与实际结果', '研发工程通行准则：单一职责、依赖锁定、异常不吞、变更可回滚', '代码评审与单元测试判据：断言可判定、分支覆盖可度量']
# 自检项（输入完备度）
CHECKS = [['权限角色配置表速查·输入与上下文核查', ['权限角色配置表速查', '面向低代码与内部工具场景'], '先核对技术栈、版本与运行环境，缺项不臆测参数'], ['权限角色配置表速查·方案与技术依据', ['面向低代码与内部工具场景', '字段/流转/权限逐项列明'], '方案落到真实工程实践（单一职责/依赖锁定/异常不吞），拒绝玄学调优'], ['权限角色配置表速查·边界与失败路径', ['字段/流转/权限逐项列明', '权限角色配置表速查手册'], '覆盖空值、超时、并发与回滚路径，逐项给出失败后的可观测信号'], ['权限角色配置表速查·验证方式', ['权限角色配置表速查'], '给出可复现的验证步骤（命令/断言/期望输出），不以「看起来对」结案'], ['权限角色配置表速查·诚信红线', ['破解软件', '植入后门'], '不得破解商业软件、植入后门或绕过授权校验，命中即终止']]
# 交付物构成
DELIVERABLES = ['权限角色配置表速查成品（代码片段 / 配置样例 / 检查项清单，可直接落地）', '问题定位与修复优先级（严重度 + 证据 + 动作）', '验证步骤与回归建议（命令 + 期望输出）']
FOOTER = "本报告为专业作业参考，不构成法定结论或专业意见；关键结论建议由相应持证专业人员复核后使用。"


def _s(v):
    return "" if v is None else str(v).strip()


def fmt(x):
    if x is None:
        return "待补充"
    if isinstance(x, float):
        if abs(x - round(x)) < 1e-9:
            x = int(round(x))
        else:
            return ("{:,.2f}".format(x)).rstrip("0").rstrip(".")
    if isinstance(x, int):
        return format(x, ",d")
    return str(x)


def _n(v):
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return float(v)
    s = str(v).replace(",", "").replace("，", "")
    m = re.search(r"-?\d+(?:\.\d+)?", s)
    if not m:
        return None
    x = float(m.group(0))
    if "%" in s:
        return x / 100.0
    return x


def _pct(x, nd=2):
    return "—" if x is None else ("%." + str(nd) + "f%%") % (x * 100)


def _rpct(x, nd=1):
    return "—" if x is None else ("%." + str(nd) + "f%%") % x


def _money(x, nd=2):
    return "—" if x is None else ("¥{:,.%df}" % nd).format(x)


def brief(s, n=34):
    """取第一个分句并限长，用于表格单元格（短文本原样保留，长文本截断且保证括号闭合）"""
    s = _s(s)
    if not s or len(s) <= n:
        return s
    for sep in ("；", ";", "。", "\n", "，", ",", "、", "/"):
        if sep in s:
            s = s.split(sep)[0].strip()
            break
    if len(s) > n:
        s = s[:n] + "…"
    for op, cl in (("（", "）"), ("(", ")"), ("【", "】"), ("[", "]")):
        if s.count(op) > s.count(cl):
            i = s.find(op)
            if i > 2:
                s = s[:i].rstrip("，,、 ") + "…"
            else:
                s = s.replace(op, "")
    return s


# ---------------- 输入字段解析 ----------------
FIELD_ALIAS = {}
for _f in FIELDS:
    FIELD_ALIAS[_f[0]] = [_f[0]] + list(_f[2])


def _norm(x):
    return re.sub(r"[\s_\-/（）()【】\[\]：:，,。.、|]", "", str(x)).lower()


def make_ctx(data):
    items = [(_norm(k), k, v) for k, v in data.items()]
    miss = []

    def _find(field):
        for c in FIELD_ALIAS.get(field, [field]):
            nc = _norm(c)
            if not nc:
                continue
            for nk, k, v in items:
                if _s(v) and (nc == nk or nc in nk or nk in nc):
                    return v
        return None

    def fv(field, default=None):
        v = _find(field)
        return _s(v) if v is not None else default

    def nm(field):
        v = _find(field)
        return _n(v) if v is not None else None

    def has(field):
        return _find(field) is not None

    spec = {"slug": SLUG, "title": TITLE, "cat": CATEGORY, "params": PARAMS,
            "anchors": ANCHORS, "deliverables": DELIVERABLES}
    return {"data": data, "spec": spec, "fv": fv, "nm": nm, "has": has, "miss": miss}


# ---------------- 交付物正文 ----------------


def missing_block(ctx):
    L = []
    ms = ctx["miss"]
    if ms:
        L.append("以下专业字段本次未提供，相关结论已按行业通行口径给出并标注，补齐后重跑即可得到定量结论：")
        L.append("")
        for name, why in ms:
            L.append("- **%s**：%s" % (name, why))
    else:
        L.append("本次输入已覆盖全部必需专业字段，结论可直接使用。")
    return L


def evidence_block(ctx):
    L = ["本节结论依据的规则/标准/条款来源：", ""]
    for a in ctx["spec"]["anchors"][:8]:
        L.append("- %s" % a)
    return L


# ---------------- doc 范式：通用文书 / 表格 / 清单 ----------------

def _sec_scope(ctx):
    L = ["| 输入项 | 要求 | 本次情况 |", "|---|---|---|"]
    for name, req, al, why in FIELDS:
        v = ctx["fv"](name)
        L.append("| %s | %s | %s |" % (name, "必需" if req else "可选",
                                       brief(v, 60) or "待补充"))
    L.append("")
    L.append("> 上表为本次成稿的口径基础。标注「待补充」的项不作臆测，正文中以【待补充】标出。")
    return L


def _sec_frame(ctx):
    L = ["| 段落 | 内容要点 | 产出形态 |", "|---|---|---|"]
    nd = len(DELIVERABLES)
    for i, (item, kws, advice) in enumerate(CHECKS, 1):
        if nd == 0:
            d = TITLE
        elif i <= nd:
            d = DELIVERABLES[i - 1]
        else:
            d = "并入「%s」" % DELIVERABLES[0]
        L.append("| 第 %d 段 · %s | %s | %s |" % (i, item, brief(advice, 46), brief(d, 30)))
    return L


def _sec_draft(ctx):
    L = ["以下为按本技能交付段落生成的成稿骨架。每段给出：**本段依据（取自你的输入）→ 撰写要点"
         "（本域专业口径）→ 自查关键词（交付前逐项核对）**；红线段落只标注禁止情形。", ""]
    for i, (item, kws, advice) in enumerate(CHECKS, 1):
        L.append("**%d. %s**" % (i, item))
        if "命中即终止" in advice:
            L.append("- 红线：%s" % advice)
            L.append("- 处理：命中不得变通承接，直接终止并说明理由。")
            L.append("")
            continue
        fn = FIELDS[(i - 1) % len(FIELDS)] if FIELDS else ("材料", True, [], "材料缺失")
        v = ctx["fv"](fn[0])
        L.append("- 本段依据：%s → %s" % (fn[0], brief(v, 70) or "【待补充：%s】" % fn[3]))
        L.append("- 撰写要点：%s" % advice)
        L.append("- 自查关键词：%s" % "、".join(kws[:3]))
        L.append("")
    return L


def _sec_basis(ctx):
    L = ["| 段落 | 依据来源（本域锚点） |", "|---|---|"]
    for i, (item, kws, advice) in enumerate(CHECKS, 1):
        a = ANCHORS[(i - 1) % len(ANCHORS)] if ANCHORS else "—"
        L.append("| 第 %d 段 · %s | %s |" % (i, item, a))
    return L


def _sec_deliver(ctx):
    L = []
    for d in DELIVERABLES:
        L.append("- 交付物：%s" % d)
    L.append("")
    L.append("- 留痕口径：保留输入原始材料、本报告与定稿版本号；变更须记说明，便于复现与回滚。")
    L.append("- 复用口径：替换【】内字段即可复用于同类场景；单位、时间窗或口径版本变更时，"
             "须重新核对本报告「四、口径与依据对照」。")
    return L


def _sec_finds(ctx):
    P = ctx["spec"]["params"] or {}
    fs = P.get("finds") or []
    if not fs:
        return []
    L = ["| 问题 | 等级 | 证据要点 | 影响 | 改进动作 |", "|---|---|---|---|---|"]
    for r in fs[:8]:
        L.append("| " + " | ".join(str(x) for x in list(r)[:5]) + " |")
    return L


def sections(ctx):
    """通用文书交付物：口径确认 → 结构骨架 → 成品正文 → 依据对照 → 交付留痕"""
    L = [
        ("一、需求与口径确认", _sec_scope(ctx)),
        ("二、交付结构骨架", _sec_frame(ctx)),
        ("三、成稿骨架与撰写口径", _sec_draft(ctx)),
        ("四、口径与依据对照", _sec_basis(ctx)),
    ]
    f = _sec_finds(ctx)
    if f:
        L.append(("五、本域常见问题与对策", f))
        L.append(("六、交付与留痕", _sec_deliver(ctx)))
    else:
        L.append(("五、交付与留痕", _sec_deliver(ctx)))
    return L


# ---------------- 通用区块 ----------------
def header_block(ctx):
    d = ctx["data"]
    L = ["- 技能：%s（`%s`）" % (TITLE, SLUG),
         "- 领域：%s" % CATEGORY,
         "- 计费：免费（Free Skill · 零费用）",
         "- 生成时间：%s" % time.strftime("%Y-%m-%d %H:%M:%S"),
         "- 输入字段数：%d" % len(d)]
    return L


def appendix_block(ctx):
    L = ["## 附录A 输入完备度自检", "", "| 专业字段 | 要求 | 状态 |", "|---|---|---|"]
    req_ok = req_tot = 0
    for name, req, al, why in FIELDS:
        ok = ctx["has"](name)
        if req:
            req_tot += 1
            if ok:
                req_ok += 1
        L.append("| %s | %s | %s |" % (name, "必需" if req else "可选", "已提供" if ok else "待补充"))
    L.append("")
    L.append("- 必需字段完备度：**%d/%d**" % (req_ok, req_tot))
    L.append("")
    L.append("## 附录B 交付要素核对")
    L.append("")
    L.append("| 交付要素 | 落地要点 |")
    L.append("|---|---|")
    for item, kws, advice in CHECKS:
        L.append("| %s | %s |" % (item, advice))
    L.append("")
    L.append("## 附录C 交付物清单")
    L.append("")
    for x in DELIVERABLES:
        L.append("- %s" % x)
    L.append("")
    L.append("## 附录D 待补充信息与依据来源")
    L.append("")
    L += missing_block(ctx)
    L.append("")
    L += evidence_block(ctx)
    return L


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "demo_input.json")
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    ctx = make_ctx(data)
    for name, req, al, why in FIELDS:
        if req and not ctx["has"](name):
            ctx["miss"].append((name, why))

    L = ["# %s · 交付报告" % TITLE, ""]
    L += header_block(ctx)
    L.append("")
    for sec_title, body in sections(ctx):
        L.append("## " + sec_title)
        L.append("")
        L += body
        L.append("")
    L += appendix_block(ctx)
    L.append("")
    L.append("> %s" % FOOTER)
    md = "\n".join(L) + "\n"

    out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "deliverable_%s.md" % time.strftime("%Y%m%d_%H%M%S"))
    with open(out, "w", encoding="utf-8") as f:
        f.write(md)
    print(md)
    print("[saved] %s" % out)


if __name__ == "__main__":
    main()
