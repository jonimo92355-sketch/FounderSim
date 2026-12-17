"""Bilingual views. The share card only uses bounded, non-identifying fields."""
from engine import SCENARIOS, overhead, COSTS, ALIASES

MESSAGES = {
    "active": ("Operating", "经营中"), "exited": ("Closed voluntarily", "主动退出"),
    "bankrupt": ("Insolvent", "资金链断裂"), "quiet": ("Quiet week", "市场平稳"),
    "repair": ("Emergency repair −160", "突发维修 −160"),
    "rival": ("A competitor launches", "竞品上线"),
    "inquiry": ("Two new inquiries", "新增两条询盘"),
    "interest": ("Interest only", "口头兴趣"), "no_budget": ("No buyer budget", "客户无预算"),
    "signal": ("Three leads", "实验带来三条线索"), "null": ("No new leads", "实验无新线索"),
    "terms": ("Buyer requests credit", "买方要求账期"),
    "discount": ("Supplier offers 15% off", "供应商本周让利 15%"),
    "refusal": ("Supplier holds price", "供应商拒绝让价"),
    "sold": ("Delivered", "成交并交付"), "rejected": ("No takers", "报价未成交"),
    "blocked": ("Check leads and working capital", "线索或备货资金不足"),
    "funded": ("3,000 for 20%", "融资 3,000，出让 20%"),
    "declined": ("Investor passes", "投资人拒绝"),
    "pivot": ("New buyer segment", "更换客群"),
}


def lesson(r, i):
    if r["funding"] or r["loan"]:
        return ("Financing buys time. Check operating cash separately.",
                "融资延长了生存时间。请单看经营现金流能否覆盖支出。")[i]
    if r["orders"] and r["revenue"] <= r["variable"]:
        return ("Each order contributes zero or less before overhead. Test a higher price.",
                "单笔收入已无法贡献正毛利，增加销量无法覆盖固定成本。可测试更高报价。")[i]
    if r["ar"] and r["profit"] > r["operating"]:
        return ("Credit delays collection. Compare a cash-only offer on a fork.",
                "账期推迟了回款。可在分支里比较现款报价。")[i]
    if r["collected"] and not r["orders"]:
        return ("Prior invoices brought in cash. No new orders landed this week.",
                "本周有旧账回款，但没有新增订单。下周还有多少确定会到账？")[i]
    if not r["orders"]:
        return ("No new paid orders. What would make you stop spending?",
                "没有新增付费订单。什么证据会让你停止投入？")[i]
    return ("Check margin after fulfillment before taking on payroll.",
            "先算交付后的毛利，再判断能否承担持续工资。")[i]


def goal(s):
    c = s["config"]
    i = int(c["lang"] == "zh")
    label, met = {
        "sustainable": (("3 consecutive profitable, cash-safe weeks", "连续三周有单、盈利且经营现金流非负"),
                        s["best"] >= 3),
        "validate": (("First paying order", "首笔付费订单"), s["paid"] > 0),
        "survive": (("20 weeks solvent", "生存 20 周"), s["week"] >= 20),
    }.get(c["goal"], ((c["goal"], c["goal"]), None))
    return label[i] + " · " + (("Review manually", "自评")[i] if met is None else
                              (("Met", "达成")[i] if met and s["status"] != "bankrupt"
                               else ("Unmet", "未达成")[i]))


def card(s):
    i = int(s["config"]["lang"] == "zh")
    return "\n".join([
        "FounderSim  /  " + ("Simulation only • no forecast", "仅模拟，不预测现实")[i],
        f"W{s['week']:02}  {MESSAGES[s['status']][i]}  ·  {s['config']['difficulty']}",
        f"{('Orders','订单')[i]} {s['paid']}   {('Revenue','收入')[i]} {s['revenue']:,}   "
        f"{('Profit','利润')[i]} {s['profit']:+,}",
        f"{('Cash¹','现金¹')[i]} {s['cash']:,}   {('AR','应收')[i]} {s['ar']:,}   "
        f"{('Debt','负债')[i]} {s['debt']:,}",
        f"{('Best streak','最长健康盈利')[i]} {s['best']}w   "
        f"{('Energy','精力')[i]} {s['energy']}/100   "
        f"{('Ownership','持股')[i]} {s['founder_bp']/100:g}%",
        ("¹ Whole units. Negative = unmet payments.", "¹ 整数货币单位，负数表示支付缺口。")[i],
        "Fail here before you fail out there."
    ])


def panel(s):
    c = s["config"]
    i = int(c["lang"] == "zh")
    def t(en, zh):
        return zh if i else en
    scenario = SCENARIOS[c["scenario"]]
    lines = [f"FounderSim   W{s['week']:02}  /  {scenario['title'][i]}  /  {MESSAGES[s['status']][i]}",
             t("Offline simulation · no forecast", "离线模拟 · 不预测现实") if not c["evidence"]
             else t("Simulation with imported sources · unverified by engine", "模拟含外部资料 · 引擎未核实")]
    lines += [f"{e['accessed']} {e['url']} — {e['claim']}" for e in c["evidence"]]
    if s["week"] == 0:
        lines.append(scenario["brief"][i])
    lines += [f"{c['country']} / {c['region']} · {c['industry']} · {c['mode']} · {c['difficulty']} · seed {c['seed']}",
              f"{t('Goal','目标')}  {goal(s)}",
              f"{c['currency']}  {t('Cash','现金')} {s['cash']:,}   {t('AR','应收')} {s['ar']:,}   "
              f"{t('Debt','负债')} {s['debt']:,} " + (f"→ W{s['due']}" if s["debt"] else ""),
              f"{t('Price / unit cost','单价 / 单位成本')} {s['price']} / {scenario['unit']}   "
              f"{t('Overhead/w','每周固定支出')} {overhead(s)}   {t('Team','员工')} {s['team']}",
              f"{t('Energy','精力')} {s['energy']}   {t('Hours/w','周工时')} {c['hours']}   "
              f"{t('Sales / Tech / Contacts','销售 / 技术 / 人脉')} {s['sales']} / {s['tech']} / {s['network']}",
              f"{t('Leads / Quality / Pressure','线索 / 品质 / 竞争压力')} {s['leads']} / {s['quality']} / {s['pressure']}   "
              f"{t('Orders','累计订单')} {s['paid']}   {t('Founder','持股')} {s['founder_bp']/100:g}%",
              t("Trust · buyer / supplier / investor  ", "信任 · 客户 / 供应商 / 投资人  ")
              + " / ".join(str(s["npcs"][k]["trust"]) for k in ("buyer","supplier","investor"))]
    if s["history"]:
        r = s["history"][-1]
        lines += ["— " + " · ".join(MESSAGES[k][i] for k in [r["event"], *r["notes"]]),
                  f"{r['hours']}h   {t('Orders / offers','成交 / 报价')} {r['orders']}/{r['trials']}   "
                  f"{t('Unit price','实际报价')} {r['offered']}   {t('Revenue','收入')} {r['revenue']}   {t('Profit','利润')} {r['profit']:+}",
                  f"{t('Fixed + actions + fulfillment + interest + incident','固定 + 行动 + 交付 + 利息 + 意外')}  "
                  f"{r['fixed']} + {r['spend']} + {r['variable']} + {r['interest']} + {r['shock']}",
                  f"{t('Operating','经营现金流')} {r['operating']:+}   {t('Financing','筹资现金流')} {r['financing']:+}   "
                  f"Δ {r['operating']+r['financing']:+}"]
        if s["status"] == "active":
            lines.append(lesson(r, i))
        else:
            lines.append(card(s))
    return "\n".join(lines)


def menu(s):
    i = int(s["config"]["lang"] == "zh")
    lines = [("Week plan · separate with ;  |  hours / spend / energy",
              "每行一周，用分号连接行动  |  工时 / 支出 / 精力")[i]]
    for zh, key in ALIASES.items():
        if key in COSTS:
            h, cost, e = COSTS[key]
            lines.append(f"{zh if i else key:<10}  {h:2}h / {cost:3} / {e:2}")
    lines.extend([("sell 700  |  try 4 50 Test a referral channel", "销售 700  |  实验 4 50 测试转介绍渠道")[i],
                  ("Hire +290/w next week. Loan 1500 due in 8 weeks at 0.5%/w. Pitch offers 20% for 3000.",
                   "招聘下周起每周增加 290。借款 1500，周息 0.5%，8 周后到期。融资以 20% 换 3000。")[i],
                  ("Example: talk;sell  |  help · show · card · fork NAME · load NAME · restart NAME · quit",
                   "示例  访谈；销售  |  帮助 · 面板 · 成绩 · 分支 名称 · 读档 名称 · 重开 名称 · 离开")[i]])
    return "\n".join(lines)
