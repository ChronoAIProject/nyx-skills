#!/usr/bin/env python3
"""
AWS 账单月度对比分析器

解析两个月的 AWS Tax Invoice PDF 和/或按项目列出的月度成本 Excel，
输出服务维度 + 项目维度的双重拆解，并自动完成三项最容易出错的调整：
天数折算、汇率拆解、增量归因排序。

用法:
    python compare_bills.py --base <上月材料...> --curr <本月材料...>

    材料可以是发票 PDF、项目成本 Excel，或两者都给（推荐）。
    PDF 提供服务维度 + 汇率，Excel 提供项目维度，互为补充。

示例:
    python compare_bills.py \
        --base "上月发票.pdf" "上月项目成本.xlsx" \
        --curr "本月发票.pdf" "本月项目成本.xlsx"

    # 只有发票也能跑
    python compare_bills.py --base jun.pdf --curr jul.pdf

    # 加 --json 输出机器可读结果，便于进一步处理
    python compare_bills.py --base ... --curr ... --json out.json

依赖: pdfplumber, pandas, openpyxl
    pip install pdfplumber pandas openpyxl --break-system-packages
"""

import argparse
import calendar
import json
import re
import sys
from pathlib import Path

# ──────────────────────────────────────────────────────────────────────
# 发票 PDF 解析
# ──────────────────────────────────────────────────────────────────────

# 这些行是服务条目的明细拆分，不是服务本身，解析时要跳过，
# 否则会把同一笔钱重复计入。
_SUBLINE_PREFIXES = ("Charges", "SG GST", "Credit", "Discount", "Tax ")

# 发票正文里的噪音行（页脚、地址、表头）
_NOISE = (
    "Amazon Web Services Singapore Private Limited",
    "Robinson Road",
    "GST Reg No",
    "Total allocated for this invoice",
    "AWS Service Charges",
    "Net Charges",
    "Total SG GST Amount",
)

_MONTHS = {m: i for i, m in enumerate(calendar.month_name) if m}


def parse_invoice(pdf_path):
    """从 AWS Tax Invoice PDF 提取汇率、总额、计费期和服务明细。

    返回的服务金额是「含 GST 的服务总额」，与发票 Detail 段第一行一致。
    发票 Detail 段第一行就是含税值，所以这里沿用含税口径。Excel 的项目金额不含税、
    税单列，两个维度之间比对前要先统一口径。
    """
    try:
        import pdfplumber
    except ImportError:
        sys.exit("缺少 pdfplumber。请运行: pip install pdfplumber --break-system-packages")

    out = {
        "source": Path(pdf_path).name,
        "invoice_no": None,
        "period": None,
        "days": None,
        "fx_rate": None,
        "total_usd": None,
        "total_sgd": None,
        "charges_usd": None,
        "gst_usd": None,
        "services": {},
        "accounts": {},
    }

    with pdfplumber.open(pdf_path) as pdf:
        pages = [p.extract_text() or "" for p in pdf.pages]
    full = "\n".join(pages)

    m = re.search(r"Tax Invoice Number:\s*(\S+)", full)
    if m:
        out["invoice_no"] = m.group(1)

    # "billing period June 1 - June 30, 2026"
    m = re.search(
        r"billing period\s+(\w+)\s+(\d+)\s*[-–]\s*(\w+)\s+(\d+),\s*(\d{4})", full
    )
    if m:
        mon_s, d_s, mon_e, d_e, year = m.groups()
        out["period"] = f"{year}-{_MONTHS.get(mon_s, 0):02d}"
        out["period_label"] = f"{mon_s} {d_s} - {mon_e} {d_e}, {year}"
        # 用计费期首尾日推算天数，比假设「整月」更稳妥：
        # AWS 偶尔会出非整月的账期（账户变更、合并结算）。
        out["days"] = int(d_e) - int(d_s) + 1

    m = re.search(
        r"\(1 USD = ([\d.]+) SGD\)\s+USD\s+([\d,]+\.\d{2})\s+SGD\s+([\d,]+\.\d{2})", full
    )
    if m:
        out["fx_rate"] = float(m.group(1))
        out["total_usd"] = _num(m.group(2))
        out["total_sgd"] = _num(m.group(3))

    m = re.search(r"^Charges\s+USD\s+([\d,]+\.\d{2})\s+SGD", full, re.M)
    if m:
        out["charges_usd"] = _num(m.group(1))
    m = re.search(r"Total SG GST Amount at \d+%\s+USD\s+([\d,]+\.\d{2})", full)
    if m:
        out["gst_usd"] = _num(m.group(1))

    # 服务明细只在首个 "Detail" 到 "Linked Account Allocation" 之间可信。
    # 之后的段落是按子账户重复列示的同一批服务，重复解析会翻倍。
    body = full
    start = body.find("\nDetail\n")
    end = body.find("Linked Account Allocation")
    if start != -1 and end != -1 and end > start:
        body = body[start:end]

    svc_re = re.compile(r"^(.+?)\s+USD\s+([\d,]+\.\d{2})$")
    for line in body.splitlines():
        line = line.strip()
        if not line or any(n in line for n in _NOISE):
            continue
        if line.startswith(_SUBLINE_PREFIXES):
            continue
        m = svc_re.match(line)
        if not m:
            continue
        name, amt = m.group(1).strip(), _num(m.group(2))
        # 同名服务在同一段里只应出现一次；若重复以首次为准。
        out["services"].setdefault(name, amt)

    # 子账户分摊（Linked Account Allocation 段）
    acc_seg = full[end:] if end != -1 else ""
    acc_re = re.compile(r"^(.+?)\s*\((\d{10,})\)\s+USD\s+([\d,]+\.\d{2})$")
    for line in acc_seg.splitlines():
        m = acc_re.match(line.strip())
        if m:
            out["accounts"].setdefault(f"{m.group(1).strip()} ({m.group(2)})", _num(m.group(3)))

    return out


# ──────────────────────────────────────────────────────────────────────
# 项目成本 Excel 解析
# ──────────────────────────────────────────────────────────────────────

def parse_project_xlsx(path):
    """解析按项目列出的月度成本 Excel。

    版式：第0行是项目名表头（含「税」「总计」两列），第1行是「花费」数值。
    有些月份下方还有一块 DevOps 自己的分摊汇总（把共享成本回分到各项目），
    那块与第1行口径不同，做月度环比时混用会产生假差异，所以这里只取第1行。
    若需要分摊口径，请单独向 DevOps 索取并说明口径。
    """
    try:
        import pandas as pd
    except ImportError:
        sys.exit("缺少 pandas/openpyxl。请运行: pip install pandas openpyxl --break-system-packages")

    xl = pd.ExcelFile(path)
    sheet = xl.sheet_names[0]
    df = pd.read_excel(path, sheet_name=sheet, header=None)

    header = df.iloc[0].tolist()
    values = df.iloc[1].tolist()

    projects, tax, total = {}, None, None
    for h, v in zip(header[1:], values[1:]):
        if h is None or (isinstance(h, float)):
            continue
        name = str(h).strip()
        try:
            val = float(v)
        except (TypeError, ValueError):
            continue
        if name in ("税", "税金", "Tax", "GST"):
            tax = val
        elif name in ("总计", "合计", "Total"):
            total = val
        else:
            projects[name] = val

    return {
        "source": Path(path).name,
        "period": str(sheet).strip(),
        "projects": projects,
        "tax": tax,
        "total": total,
    }


# ──────────────────────────────────────────────────────────────────────
# 对比计算
# ──────────────────────────────────────────────────────────────────────

def _num(s):
    return float(str(s).replace(",", ""))


def _fmt(x, w=11):
    return f"{x:>{w},.2f}"


def _short(name, width=28):
    """截断过长的服务名，保留可辨识度。对齐乱掉会让人读不进表格。"""
    name = re.sub(r"\s*\(with MongoDB compatibility\)", "", name)
    return name if len(name) <= width else name[: width - 1] + "…"


def compare_dim(base, curr, base_days, curr_days, label, top_note=True):
    """对一个维度（服务或项目）做完整对比。

    同时给出账面变化和日均变化，因为两者常常指向相反的结论：
    7月比6月多1天，账面全线上涨，但日均其实在降。只报账面会误导管理层。
    """
    keys = sorted(set(base) | set(curr), key=lambda k: -(curr.get(k, 0) - base.get(k, 0)))
    total_delta = sum(curr.get(k, 0) for k in keys) - sum(base.get(k, 0) for k in keys)

    rows, zero_rows = [], []
    for k in keys:
        b, c = base.get(k, 0.0), curr.get(k, 0.0)
        # 两期都是 0 的服务（AWS Glue、Lambda 等免费额度内）只会制造噪音，
        # 折叠成一行计数即可，但保留名字以便需要时核对。
        if b == 0 and c == 0:
            zero_rows.append(k)
            continue
        d = c - b
        pct = (d / b * 100) if b else float("inf")
        bd = b / base_days if base_days else 0
        cd = c / curr_days if curr_days else 0
        dpct = ((cd / bd - 1) * 100) if bd else float("inf")
        share = (d / total_delta * 100) if total_delta else 0
        rows.append(
            dict(name=k, base=b, curr=c, delta=d, pct=pct,
                 base_daily=bd, curr_daily=cd, daily_pct=dpct, share=share)
        )

    print(f"\n{'='*88}")
    print(f"【{label}】USD   基期{base_days}天 → 本期{curr_days}天")
    print("=" * 88)
    print(f"  {'项':<30}{'上月':>11}{'本月':>11}{'变化':>11}{'%':>8}{'日均%':>9}{'占净增':>8}")
    print("-" * 88)
    for r in rows:
        if abs(r["delta"]) < 0.005:
            flag = "  "
        elif r["delta"] > 0:
            flag = "🔴" if r["share"] >= 15 else "🟡"
        else:
            flag = "🟢"
        pct = "  new" if r["pct"] == float("inf") else f"{r['pct']:+7.1f}%"
        dpct = "       -" if r["daily_pct"] == float("inf") else f"{r['daily_pct']:+8.1f}%"
        print(f"  {flag}{_short(r['name']):<28}{_fmt(r['base'])}{_fmt(r['curr'])}"
              f"{r['delta']:>+11.2f}{pct}{dpct}{r['share']:>7.1f}%")
    print("-" * 88)
    sb, sc = sum(base.values()), sum(curr.values())
    print(f"  {'合计':<30}{_fmt(sb)}{_fmt(sc)}{sc-sb:>+11.2f}"
          f"{(sc/sb-1)*100 if sb else 0:>+7.1f}%"
          f"{((sc/curr_days)/(sb/base_days)-1)*100 if sb and base_days else 0:>+8.1f}%")
    if zero_rows:
        print(f"  （另有 {len(zero_rows)} 项两期均为 0，已折叠：{', '.join(zero_rows[:5])}"
              f"{' 等' if len(zero_rows) > 5 else ''}）")
    if base_days != curr_days:
        # 日均列是「全线性」视角（金额÷天数），适合比较单项方向；
        # 但合计行的日均%和下面天数桥接的加权口径不是一回事，不说清会被当成算错。
        print("\n  ※「日均%」列按金额÷天数计算（全线性视角），用来看单项的方向很好用；")
        print("    但总量的天数影响请引用下方【天数桥接】的加权口径——S3/EBS 按 GB-月")
        print("    计费，并不随天数变化，全线性会高估天数因素。两处数字不同是正常的。")

    if top_note and rows:
        ups = [r for r in rows if r["delta"] > 0]
        downs = [r for r in rows if r["delta"] < 0]
        drivers = [r for r in ups if r["share"] >= 15]
        if drivers:
            names = "、".join(f"{_short(r['name'],24)}({r['share']:.0f}%)" for r in drivers)
            print(f"\n  ▶ 主要驱动: {names}")
        if downs and ups:
            # 有抵消项时「占净增」会超过 100%，不解释清楚会被当成算错。
            tot_up = sum(r["delta"] for r in ups)
            tot_dn = sum(r["delta"] for r in downs)
            print(f"  ▶ 上涨项合计 {tot_up:+.2f}，下降项抵消 {tot_dn:+.2f}，净增 {tot_up+tot_dn:+.2f}")
            print(f"    （「占净增」以净额为分母，故单项可超 100%，这是抵消效应不是算错）")
    return rows


# 天数敏感度：不是所有 AWS 成本都随天数线性变化，这一点很违反直觉。
#
# 按运行小时计费的服务（ELB、NAT Gateway）在31天月确实比30天月多收 3.3%；
# 但 S3 和 EBS 按 "GB-月" 计费 —— AWS 按小时测量容量后求月平均，所以
# 28天月和31天月的 GB-月数是一样的，天数完全不影响。
#
# 下面的系数是默认值，不是定律：按运行小时计费的取 1.0，按 GB-月计费的取 0.0，
# EC2 取 0.3。数据库（RDS、DocumentDB）默认按 0.0，只有全预付的预留实例才基本不随天数变；
# 其余都按实例小时计费，机制上接近 1.0。哪一项金额大，就拿自己两个天数不同的
# 月份核一下再调。
#
# EC2 的 0.3 约等于算力在 EC2 总额中的常见占比，
# 因为 EC2 = 算力（按小时，全敏感）+ EBS 磁盘（按GB-月，不敏感）。
#
# 把全部成本当成按天线性，会显著高估天数因素、从而低估实质增量 ——
# 这正是把"成本在扩张"误读成"基本持平"的来源。
DAY_SENSITIVITY = {
    # 按运行小时计费，天数全额影响
    "Elastic Load Balancing": 1.0,
    "Amazon Virtual Private Cloud": 1.0,
    "AWS Cost Explorer": 1.0,
    "Amazon ElastiCache": 1.0,
    "Amazon OpenSearch Service": 1.0,
    "Amazon Elastic Container Service": 1.0,
    "Amazon Elastic Kubernetes Service": 1.0,
    # 混合：算力按小时 + EBS 按 GB-月。默认取一个常见的算力占比，
    # 有 Cost Explorer 拆分数据时用 --ec2-compute-share 传实际比例。
    "Amazon Elastic Compute Cloud": 0.30,
    # 按 GB-月 / 固定费率，天数不影响
    "Amazon Simple Storage Service": 0.0,
    "Amazon Relational Database Service": 0.0,
    "Amazon DocumentDB": 0.0,
    "AmazonCloudWatch": 0.0,
    "AWS Key Management Service": 0.0,
    "Amazon Route 53": 0.0,
    # 按实际用量，与天数无直接关系
    "AWS Data Transfer": 0.0,
    "Amazon Simple Email Service": 0.0,
    "AWS Lambda": 0.0,
    "Amazon Simple Notification Service": 0.0,
    "Amazon Simple Queue Service": 0.0,
    "Amazon API Gateway": 0.0,
    "AWS End User Messaging": 0.0,
    "AWS Glue": 0.0,
    "AWS CloudTrail": 0.0,
    "AWS Secrets Manager": 0.0,
}

_DEFAULT_SENSITIVITY = 0.5  # 未知服务取中值，并在输出里点名提示


def _sensitivity(name, ec2_share=None):
    for key, val in DAY_SENSITIVITY.items():
        if key.lower() in name.lower():
            if "elastic compute cloud" in name.lower() and ec2_share is not None:
                return ec2_share
            return val
    return None


def day_bridge(base_total, curr_total, base_days, curr_days,
               base_services=None, ec2_share=None):
    """把账面增量拆成「天数自然增量」与「实质增量」。

    给的是区间不是单点，因为天数效应的大小取决于成本结构，而成本结构
    我们只能从发票粗略推断。区间的两端都有明确含义，对外引用时说清用的是哪端。
    """
    headline = curr_total - base_total
    dd = curr_days - base_days

    # 上限：假设全部成本按天线性（最保守地高估天数因素）
    nat_max = (base_total / base_days) * dd if base_days else 0

    # 加权：按服务的实际计费机制加权
    nat_weighted, unknown = None, []
    if base_services:
        sensitive_base = 0.0
        for name, amt in base_services.items():
            s = _sensitivity(name, ec2_share)
            if s is None:
                unknown.append(name)
                s = _DEFAULT_SENSITIVITY
            sensitive_base += amt * s
        nat_weighted = (sensitive_base / base_days) * dd if base_days else 0

    natural = nat_weighted if nat_weighted is not None else nat_max
    real = headline - natural

    print(f"\n{'='*88}")
    print("【天数桥接 Day Bridge】USD")
    print("=" * 88)
    print(f"  账面总增量                      {headline:>+12.2f}   ({(headline/base_total*100) if base_total else 0:+.1f}%)")
    if dd == 0:
        print("\n  ✓ 两期天数相同，账面增量即实质增量，可直接对外引用，无需任何天数说明。")
        return dict(headline=headline, natural=0.0, real=headline, method="same-days")

    print(f"  天数差                          {dd:>+12d} 天")
    print("-" * 88)
    if nat_weighted is not None:
        print(f"  天数自然增量（按计费机制加权） {nat_weighted:>+12.2f}   ← 推荐口径")
        print(f"  天数自然增量（假设全线性）     {nat_max:>+12.2f}   ← 上限，会高估")
        print("-" * 88)
        print(f"  剔除天数后【实质增量】          {real:>+12.2f}   ({(real/base_total*100) if base_total else 0:+.1f}%)")
        print(f"  （若用全线性口径则为           {headline-nat_max:>+12.2f}）")
        print()
        print("  为何两者差这么多：S3 与 EBS 按 GB-月计费，AWS 取月度平均容量，")
        print("  28天月和31天月的 GB-月数相同，天数对它们没有影响。只有 ELB、")
        print("  NAT Gateway、EC2 算力这类按运行小时计费的部分才真正随天数变化。")
        if unknown:
            print(f"\n  ⚠ 以下服务未在敏感度表中，已按 {_DEFAULT_SENSITIVITY} 估算，金额大时建议人工确认：")
            print(f"    {', '.join(unknown[:6])}{' 等' if len(unknown) > 6 else ''}")
    else:
        print(f"  天数自然增量（假设全线性）     {nat_max:>+12.2f}")
        print(f"  剔除天数后【实质增量】          {real:>+12.2f}")
        print("\n  ⚠ 无服务明细，只能按全线性估算，会高估天数因素。给发票 PDF 可得更准的拆分。")

    if curr_days < base_days and headline > 0:
        print("\n  🔴 本期天数更少但账单更贵 —— 日均成本在实质性扩张，这是强信号，")
        print("     比单纯的账面上涨严重得多，应在摘要里单独点出。")
    elif abs(real) < abs(headline) * 0.3:
        print("\n  ⚠ 实质增量远小于账面增量 —— 汇报时务必说明天数因素，")
        print("    否则会把日历差异误读成成本失控。")

    # 加权口径仍是估算。与其让人误以为精确，不如主动给出更干净的替代方案。
    print(f"\n  💡 天数折算再准也是估算。如果手上有与本期天数相同的月份材料")
    print(f"     （本期{curr_days}天 —— "
          f"{'1/3/5/7/8/10/12月' if curr_days == 31 else '4/6/9/11月' if curr_days == 30 else '2月'}），")
    print(f"     用它当基准可以让天数问题彻底消失，结论的说服力会强得多。")

    return dict(headline=headline, natural=natural, natural_linear=nat_max,
                real=real, real_linear=headline - nat_max,
                method="weighted" if nat_weighted is not None else "linear")


def fx_bridge(base_usd, curr_usd, base_rate, curr_rate, base_sgd, curr_sgd):
    """把 SGD 涨幅拆成「用量驱动」与「汇率驱动」。

    付款是 SGD，但用量是 USD 计价。不拆开的话，汇率走弱会被当成团队超支，
    团队降本的成效也可能被汇率吃掉而看不见——两种误判都伤害信任。
    """
    usd_delta = curr_usd - base_usd
    c_cost = usd_delta * curr_rate
    c_fx = base_usd * (curr_rate - base_rate)
    total = curr_sgd - base_sgd

    print(f"\n{'='*86}")
    print("【汇率桥接 FX Bridge】SGD")
    print("=" * 86)
    print(f"  上月 SGD {base_sgd:>12,.2f}   →   本月 SGD {curr_sgd:>12,.2f}")
    print(f"  SGD 总变化                {total:>+12.2f}   ({(total/base_sgd*100) if base_sgd else 0:+.2f}%)")
    print("-" * 86)
    print(f"  ① USD 用量驱动            {c_cost:>+12.2f}   ({(c_cost/total*100) if total else 0:5.1f}%)  ← 可管理")
    print(f"  ② 汇率驱动                {c_fx:>+12.2f}   ({(c_fx/total*100) if total else 0:5.1f}%)  ← 不可控")
    print(f"     汇率 {base_rate:.5f} → {curr_rate:.5f}  ({(curr_rate/base_rate-1)*100:+.2f}%)")
    if total and abs(c_fx / total) > 0.2:
        print(f"\n  ⚠ 汇率占比超 20%，汇报时须单列，否则团队会为不可控因素背锅。")
    return dict(total=total, cost=c_cost, fx=c_fx)


def _find(services, *needles):
    for k in services:
        if any(n.lower() in k.lower() for n in needles):
            return k
    return None


def structural_hints(base_svc, curr_svc):
    """提示两类发票结构本身会掩盖的真相。

    发票是按 AWS 产品线分行的，但成本的业务含义经常横跨产品线。
    这里处理两个最常见、也最容易导致归因说错的情况。
    """
    printed = False

    def _header():
        nonlocal printed
        if not printed:
            print(f"\n{'='*88}")
            print("【发票结构提示】")
            print("=" * 88)
            printed = True

    # ① EC2 = 算力 + EBS，两者性质相反却合并在一行
    ec2 = _find(curr_svc, "Elastic Compute Cloud")
    if ec2:
        d = curr_svc[ec2] - base_svc.get(ec2, 0)
        _header()
        print(f"  · EC2 需拆分：USD {curr_svc[ec2]:,.2f}（环比 {d:+,.2f}）")
        print("    发票不区分 EBS 磁盘与算力，但两者性质相反——磁盘扩容是持续性支出，")
        print("    算力波动可能只是多了一天。向 DevOps 索取 Cost Explorer 的")
        print("    EC2-Other(EBS) / EC2-Compute 拆分再下结论。")
        print("    拿到拆分后注意：EBS 按 GB-月计费，它的「日均」数字没有意义，不要引用。")

    # ② S3 存储与 S3 出流量是一件事的两面，却分在两行、排序上离得很远
    s3 = _find(curr_svc, "Simple Storage Service")
    dt = _find(curr_svc, "Data Transfer")
    if s3 and dt:
        s3_b, s3_c = base_svc.get(s3, 0), curr_svc[s3]
        dt_b, dt_c = base_svc.get(dt, 0), curr_svc[dt]
        s3_d, dt_d = s3_c - s3_b, dt_c - dt_b
        # 只在两者变动方向相反、或出流量变动显著时提示——平稳月份不必打扰。
        if (s3_d * dt_d < 0) or (dt_b and abs(dt_d / dt_b) > 0.3):
            _header()
            print(f"\n  · S3 与出流量要合起来读：")
            print(f"      S3 存储        {s3_b:>10,.2f} → {s3_c:>10,.2f}   {s3_d:>+9,.2f}"
                  f"  ({(s3_d/s3_b*100) if s3_b else 0:+.1f}%)")
            print(f"      AWS Data Transfer {dt_b:>7,.2f} → {dt_c:>10,.2f}   {dt_d:>+9,.2f}"
                  f"  ({(dt_d/dt_b*100) if dt_b else 0:+.1f}%)")
            print(f"      合计           {s3_b+dt_b:>10,.2f} → {s3_c+dt_c:>10,.2f}   {s3_d+dt_d:>+9,.2f}")
            if s3_d < 0 < dt_d:
                print("\n    ⚠ 存储在降、出流量在涨 —— 这是「存的没多，但下载变多了」。")
                print("      DevOps 若笼统说「备份数据增长」，会与发票对不上；")
                print("      准确的说法是读取/下载行为增加，而不是存储量增加。")
                print("      这个区别在审批说明里很重要，因为两者的优化手段完全不同。")
            elif dt_b and dt_d / dt_b > 0.3:
                print("\n    ⚠ 出流量显著变动。注意 DevOps 的分类常把 S3 出流量归进 S3 名下，")
                print("      而发票单列为 AWS Data Transfer —— 两边说的可能是同一件事。")


def devops_reconcile(split_path, base_total, curr_total, bd, cd, b_label, c_label):
    """对账 DevOps 自己的服务拆分。

    这是口径风险真正所在的地方。发票 vs Excel 的对账往往必然为 0（Excel 本就是
    从发票分摊来的），而 DevOps 的拆分来自 Cost Explorer，分类方式和税务口径
    都可能不同 —— 恒定差额说明只是口径差，差额跳变说明某期漏记，必须查清。

    输入 JSON 格式：
        {"base": {"S3": 3000.00, "EC2-Other(EBS)": 4200.00, ...},
         "curr": {"S3": 3400.00, ...}}
    """
    data = json.loads(Path(split_path).read_text())
    b, c = data.get("base", {}), data.get("curr", {})
    if not b or not c:
        print("  ⚠ DevOps 拆分文件需要 base 和 curr 两个对象，已跳过。")
        return None

    print(f"\n{'='*88}")
    print("【DevOps 拆分对账】USD")
    print("=" * 88)
    rows = compare_dim(b, c, bd, cd, "DevOps 口径增量", top_note=True)

    sb, sc = sum(b.values()), sum(c.values())
    g1, g2 = base_total - sb, curr_total - sc
    print(f"\n  {b_label}: 发票 {base_total:>11,.2f}  DevOps {sb:>11,.2f}  差额 {g1:>+9.2f}")
    print(f"  {c_label}: 发票 {curr_total:>11,.2f}  DevOps {sc:>11,.2f}  差额 {g2:>+9.2f}")
    if abs(g1 - g2) < 1.0:
        print(f"\n  ✓ 差额恒定（变动 {abs(g1-g2):.2f}）—— 属固定口径差（通常是 DevOps 省略了")
        print(f"    RDS/DocumentDB/CloudWatch 等零星服务），两期可安全对比。")
    else:
        print(f"\n  🔴 差额跳变 {abs(g1-g2):.2f} —— 某一期的记录口径变了，先向 DevOps 查清。")

    print("\n  提醒：DevOps 的拆分常是「不含税服务项 + 单列 Tax 行」，而发票的服务明细")
    print("  是含 GST 的。做逐项比对前先确认两边是否同一税务口径，差 9% 往往是这个原因。")
    return dict(rows=rows, gap_base=g1, gap_curr=g2, stable=abs(g1 - g2) < 1.0)


def reconcile(invoice_total, xlsx_total, label):
    """发票总额与 Excel 总额对账。

    两边口径不同很正常（Excel 常省略 RDS/CloudWatch 等零星服务），
    关键是看「两个月的差额是否恒定」——恒定说明只是口径差，
    跳变则说明某一期漏记或多记了东西，必须查清再往下分析。
    """
    if invoice_total is None or xlsx_total is None:
        return None
    gap = invoice_total - xlsx_total
    print(f"  {label}: 发票 {invoice_total:>11,.2f}  Excel {xlsx_total:>11,.2f}  差额 {gap:>+9.2f}")
    return gap


# ──────────────────────────────────────────────────────────────────────

def load_period(paths):
    inv, xls = None, None
    for p in paths:
        suf = Path(p).suffix.lower()
        if suf == ".pdf":
            inv = parse_invoice(p)
        elif suf in (".xlsx", ".xls"):
            xls = parse_project_xlsx(p)
        else:
            print(f"⚠ 跳过无法识别的文件: {p}", file=sys.stderr)
    return inv, xls


def main():
    ap = argparse.ArgumentParser(description="AWS 账单月度对比分析器")
    ap.add_argument("--base", nargs="+", required=True, help="基期（上月）发票PDF 和/或 项目成本Excel")
    ap.add_argument("--curr", nargs="+", required=True, help="本期（本月）发票PDF 和/或 项目成本Excel")
    ap.add_argument("--base-days", type=int, help="覆盖基期天数（通常可自动识别）")
    ap.add_argument("--curr-days", type=int, help="覆盖本期天数")
    ap.add_argument("--ec2-compute-share", type=float,
                    help="EC2 中算力占比（0-1）。有 Cost Explorer 的 "
                         "EC2-Compute / EC2-Other 拆分时传入，天数折算会更准。"
                         "默认 0.30。")
    ap.add_argument("--devops-split", metavar="JSON",
                    help='DevOps 提供的服务拆分，用于口径对账。格式：'
                         '{"base":{"S3":3000.00,...},"curr":{"S3":3400.00,...}}')
    ap.add_argument("--json", help="同时写出 JSON 结果到此路径")
    args = ap.parse_args()

    b_inv, b_xls = load_period(args.base)
    c_inv, c_xls = load_period(args.curr)

    if not (b_inv or b_xls) or not (c_inv or c_xls):
        sys.exit("两期都至少需要一个可解析的文件（发票 PDF 或项目成本 Excel）。")

    # 天数：发票计费期最可靠，其次按 Excel 的 sheet 名（YYYY-MM）推算月份天数
    def days_of(inv, xls, override):
        if override:
            return override
        if inv and inv.get("days"):
            return inv["days"]
        if xls and re.match(r"^\d{4}-\d{2}$", xls.get("period", "")):
            y, m = map(int, xls["period"].split("-"))
            return calendar.monthrange(y, m)[1]
        return None

    bd = days_of(b_inv, b_xls, args.base_days)
    cd = days_of(c_inv, c_xls, args.curr_days)
    if not bd or not cd:
        sys.exit("无法确定计费天数，请用 --base-days / --curr-days 指定。")

    b_label = (b_inv or {}).get("period") or (b_xls or {}).get("period") or "基期"
    c_label = (c_inv or {}).get("period") or (c_xls or {}).get("period") or "本期"

    print("\n" + "#" * 86)
    print(f"#  AWS 账单对比   {b_label} ({bd}天)  →  {c_label} ({cd}天)")
    if b_inv and c_inv:
        print(f"#  发票号  {b_inv.get('invoice_no')}  →  {c_inv.get('invoice_no')}")
    print("#" * 86)

    result = {"base": {"label": b_label, "days": bd},
              "curr": {"label": c_label, "days": cd}}

    # 1) 服务维度（来自发票）
    if b_inv and c_inv and b_inv["services"] and c_inv["services"]:
        result["services"] = compare_dim(
            b_inv["services"], c_inv["services"], bd, cd, "服务维度（发票口径，含GST）"
        )
        structural_hints(b_inv["services"], c_inv["services"])

    # 2) 项目维度（来自 Excel）
    if b_xls and c_xls and b_xls["projects"] and c_xls["projects"]:
        bp = dict(b_xls["projects"])
        cp = dict(c_xls["projects"])
        if b_xls["tax"] is not None and c_xls["tax"] is not None:
            bp["税(GST)"], cp["税(GST)"] = b_xls["tax"], c_xls["tax"]
        result["projects"] = compare_dim(bp, cp, bd, cd, "项目维度（Excel 花费行）")

    # 3) 天数桥接
    bt = (b_inv or {}).get("total_usd") or (b_xls or {}).get("total")
    ct = (c_inv or {}).get("total_usd") or (c_xls or {}).get("total")
    if bt and ct:
        result["day_bridge"] = day_bridge(
            bt, ct, bd, cd,
            base_services=(b_inv or {}).get("services"),
            ec2_share=args.ec2_compute_share,
        )

    # 4) 汇率桥接
    if b_inv and c_inv and b_inv.get("fx_rate") and c_inv.get("fx_rate"):
        result["fx_bridge"] = fx_bridge(
            b_inv["total_usd"], c_inv["total_usd"],
            b_inv["fx_rate"], c_inv["fx_rate"],
            b_inv["total_sgd"], c_inv["total_sgd"],
        )

    # 5) 口径对账
    if (b_inv and b_xls) or (c_inv and c_xls):
        print(f"\n{'='*86}")
        print("【口径对账】发票 vs Excel（USD）")
        print("=" * 86)
        g1 = reconcile((b_inv or {}).get("total_usd"), (b_xls or {}).get("total"), b_label)
        g2 = reconcile((c_inv or {}).get("total_usd"), (c_xls or {}).get("total"), c_label)
        if g1 is not None and g2 is not None:
            if abs(g1 - g2) < 1.0:
                print(f"\n  ✓ 两期差额稳定（变动 {abs(g1-g2):.2f}），属固定口径差异，可安全对比。")
            else:
                print(f"\n  🔴 两期差额跳变 {abs(g1-g2):.2f} —— 说明某一期的记录口径变了。")
                print("     先向 DevOps 问清再做归因，否则结论会建立在错配的数据上。")

    # 5b) DevOps 拆分对账
    if args.devops_split and bt and ct:
        result["devops_reconcile"] = devops_reconcile(
            args.devops_split, bt, ct, bd, cd, b_label, c_label
        )

    # 6) 收尾提醒
    print(f"\n{'='*86}")
    print("【下一步】")
    print("=" * 86)
    print("  数字只回答了「哪里涨了」，回答不了「为什么涨」。把上面的 TOP 驱动项")
    print("  拿去向 DevOps 求证业务动因，并确认变动的【归属月份】——")
    print("  新增资源常在次月才全额计费，错把下月的事写进本月说明会让审批返工。")

    if args.json:
        Path(args.json).write_text(json.dumps(result, ensure_ascii=False, indent=2))
        print(f"\n  JSON 已写出: {args.json}")


if __name__ == "__main__":
    main()
