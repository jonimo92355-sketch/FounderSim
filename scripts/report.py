"""Bilingual views. The share card only uses bounded, non-identifying fields."""
from engine import SCENARIOS, overhead, COSTS, ALIASES, ops

MESSAGES = {
    "chased": ("Invoices followed up", "已跟进发票"),
    "late": ("Payment delayed two weeks", "回款延期两周"),
    "prepaid": ("No credit terms", "不提供账期"),
    "renewed": ("Subscription renewed", "订阅续费"),
    "retired": ("Accounts closed by founder", "主动结束客户关系"),
    "churn": ("Accounts lost", "客户流失"),
    "referral": ("Repeat leads", "老客带来线索"),
    "waste": ("Unsold food spoiled", "余餐报损"),
    "quit": ("Staff resignation", "员工离职"),
    "coached": ("Team coached", "带教完成"),
    "aligned": ("Founders met", "完成合伙人沟通"),
    "conflict": ("Partner blocks expansion. Try align", "合伙人反对扩张，可先沟通"),
    "approved": ("One approval for the next two weeks", "未来两周获一次授权"),
    "veto": ("Board veto: needs 2 recent orders or 3000 free cash", "董事会否决，需近期两单或净资金 3000"),
    "watch": ("Watching", "观望"),
    "undercut": ("Price cut", "降价抢单"),
    "imitate": ("Feature imitation", "模仿产品"),
    "poach": ("Poaching customers", "争夺老客"),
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
    f = r.get("ops", {})
    if f.get("resigned"):
        return ("Compare next week’s lower payroll with lost sales capacity.",
                "下周工资会减少，可报价的客户数也会下降。值得提前带教吗？")[i]
    if f.get("waste"):
        return ("What prep volume would cover your margin after waste?",
                "扣除报损后，你需要卖出几批才能覆盖备餐成本？")[i]
    if f.get("churn") and not r["orders"]:
        return ("Would support have covered its cost? Compare a fork.",
                "维护能否收回成本？可以回到上周做一次分支比较。")[i]
    if f.get("deferred_change") or f.get("renewed"):
        return ("Prepayments fund future service. How many accounts renew next week?",
                "预收款还要承担后续服务。下周有几户需要续费？")[i]
    if f.get("inventory_change"):
        return ("How much cash is tied up in stock?", "有多少现金压在库存和在途货物上？")[i]
    if r["funding"] or r["loan"]:
        return ("Financing buys time. Check operating cash separately.",
                "融资延长了生存时间。请单看经营现金流能否覆盖支出。")[i]
    if r["orders"] and r["revenue"] <= r["variable"]:
        return ("Each order contributes zero or less before overhead. Test a higher price.",
                "单笔收入已无法贡献正毛利，增加销量无法覆盖固定成本。可测试更高报价。")[i]
    if r["ar"] and r["profit"] > r["operating"]:
        return ("Check payroll coverage before invoices mature.",
                "账款到期之前，手里的现金够发工资吗？")[i]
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
    if c["goal"] == "validate" and c["scenario"] == "enterprise":
        label = ("First invoice collected", "首笔发票回款")
        met = any(r["collected"] > r["ops"]["discounted"] for r in s["history"])
    return label[i] + " · " + (("Review manually", "自评")[i] if met is None else
                              (("Met", "达成")[i] if met and s["status"] != "bankrupt"
                               else ("Unmet", "未达成")[i]))


def card(s):
    i = int(s["config"]["lang"] == "zh")
    extra = []
    if s["version"] == "0.2":
        extra.append(f"{('Inventory / deferred revenue','存货 / 待履约')[i]} "
                     f"{s['inventory']} / {s['deferred']}   "
                     f"{('Renewals / churn / resignations','续费 / 流失 / 离职')[i]} "
                     f"{s['renewals']} / {s['lost']} / {s['departures']}   "
                     f"{('Voluntary closures','主动终止')[i]} {s['retired']}")
    return "\n".join([
        "FounderSim  /  " + ("Simulation only • no forecast", "仅模拟，不预测现实")[i],
        f"W{s['week']:02}  {MESSAGES[s['status']][i]}  ·  {s['config']['difficulty']}",
        f"{('Orders','订单')[i]} {s['paid']}   {('Revenue','收入')[i]} {s['revenue']:,}   "
        f"{('Profit','利润')[i]} {s['profit']:+,}",
        f"{('Cash¹','现金¹')[i]} {s['cash']:,}   {('AR','应收')[i]} {s['ar']:,}   "
        f"{('Loan','贷款')[i]} {s['debt']:,}",
        f"{('Best streak','最长健康盈利')[i]} {s['best']}w   "
        f"{('Energy','精力')[i]} {s['energy']}/100   "
        f"{('Ownership','持股')[i]} {s['founder_bp']/100:g}%",
        *extra,
        ("¹ Whole units. Negative = unmet payments.", "¹ 整数货币单位，负数表示支付缺口。")[i],
        "Fail here before you fail out there."
    ])


def business_panel(s, i):
    def t(en, zh):
        return zh if i else en

    sector = s["config"]["scenario"]
    lines = [f"{t('Active clients / lost','活跃客户 / 累计流失')} {s['clients']} / {s['lost']}   "
             f"{t('Rival','竞品')} · {MESSAGES[s['strategy']][i]}"]
    if sector == "saas":
        next_due = min((x["start"]+4 for x in s["contracts"]), default=None)
        count = sum(x["start"]+4 == next_due for x in s["contracts"])
        lines.append(f"{t('Deferred revenue','预收待履约')} {s['deferred']}   "
                     f"{t('Next renewal','最近续费')} " + (f"W{next_due} × {count}" if count else "—")
                     + t("   Service 35/account/week", "   每户周服务成本 35"))
    elif sector == "enterprise":
        due = "  ".join(f"W{x['due']}={x['amount']}" +
                        (t(' (late)', ' (延期)') if x['late'] else
                         t(' (chased)', ' (已催)') if x['chased'] else '')
                        for x in sorted(s['invoices'], key=lambda x: x['due']))
        lines.append(t("Invoice schedule  ", "应收到期  ") + (due or "—"))
    elif sector == "ecommerce":
        lines.append(f"{t('On hand / arriving next week / value','现货 / 下周到货 / 存货金额')} "
                     f"{s['stock']} / {s['transit']} / {s['inventory']}"
                     + t("   Shipping 25/order", "   每单配送 25"))
    elif sector == "kitchen":
        lines.append(t("Prep before selling. Unsold batches spoil this week.",
                       "先备餐再销售，未售出的批次本周全部报损。"))
    if s["staff"]:
        levels = " · ".join(f"W{x['hired']}→{x['morale']}" for x in s["staff"])
        lines.append(t("Hired → morale (quit at ≤20)  ", "入职周 → 士气（≤20 离职）  ") + levels)
    if s["partner_bp"]:
        lines.append(f"{t('Cofounder stake / trust','合伙人持股 / 信任')} "
                     f"{s['partner_bp']/100:g}% / {s['npcs']['partner']['trust']}")
    if s["raised"]:
        permission = (f"≤ W{s['consent_until']}" if s["consent_until"] > s["week"]
                      else t("Board required", "需董事会授权"))
        lines.append(t("Investor 20% · hiring, borrowing, pivot  ", "投资人 20% · 招聘、借款、转型  ")
                     + permission)
    if s["history"]:
        r = s["history"][-1]
        f = r["ops"]
        if sector == "saas":
            lines.append(f"{t('Billed / refunds / renewals / churn','实收订阅款 / 退款 / 续费户 / 流失户')} "
                         f"{f['billed']} / {f['refunds']} / {f['renewed']} / {f['churn']}")
        if sector in ("kitchen", "ecommerce"):
            lines.append(f"{t('Purchases / waste / salvage','采购 / 报损 / 清仓回款')} "
                         f"{f['purchases']} / {f['waste']} / {f['disposal']}")
        if f["loss"]:
            lines.append(f"{t('Liquidation loss','清算折损')} {f['loss']}")
        if sector == "enterprise":
            lines.append(f"{t('Cash collected','实际回款')} {r['collected']}")
    return lines


def panel(s):
    c = s["config"]
    i = int(c["lang"] == "zh")
    def t(en, zh):
        return zh if i else en
    scenario = SCENARIOS[c["scenario"]]
    lines = [f"FounderSim v{s['version']}   W{s['week']:02}  /  {scenario['title'][i]}  /  {MESSAGES[s['status']][i]}",
             t("Offline simulation · no forecast", "离线模拟 · 不预测现实") if not c["evidence"]
             else t("Simulation with imported sources · unverified by engine", "模拟含外部资料 · 引擎未核实")]
    lines += [f"{e['accessed']} {e['url']} — {e['claim']}" for e in c["evidence"]]
    if s["week"] == 0:
        lines.append(scenario["brief"][i])
    lines += [f"{c['country']} / {c['region']} · {c['industry']} · {c['mode']} · {c['difficulty']} · seed {c['seed']}",
              f"{t('Goal','目标')}  {goal(s)}",
              f"{c['currency']}  {t('Cash','现金')} {s['cash']:,}   {t('AR','应收')} {s['ar']:,}   "
              f"{t('Loan','贷款')} {s['debt']:,} " + (f"→ W{s['due']}" if s["debt"] else ""),
              f"{t('Price / unit cost','单价 / 单位成本')} {s['price']} / {scenario['unit']}   "
              f"{t('Overhead/w','每周固定支出')} {overhead(s)}   {t('Team','员工')} {s['team']}",
              f"{t('Energy','精力')} {s['energy']}   {t('Hours/w','周工时')} {c['hours']}   "
              f"{t('Sales / Tech / Contacts','销售 / 技术 / 人脉')} {s['sales']} / {s['tech']} / {s['network']}",
              f"{t('Leads / Quality / Pressure','线索 / 品质 / 竞争压力')} {s['leads']} / {s['quality']} / {s['pressure']}   "
              f"{t('Orders','累计订单')} {s['paid']}   {t('Founder','持股')} {s['founder_bp']/100:g}%",
              t("Trust · buyer / supplier / investor  ", "信任 · 客户 / 供应商 / 投资人  ")
              + " / ".join(str(s["npcs"][k]["trust"]) for k in ("buyer","supplier","investor"))]
    if s["version"] == "0.2":
        lines.extend(business_panel(s, i))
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
    sector = s["config"]["scenario"]
    example = ("talk;sell", "访谈；销售")[i]
    if s["version"] == "0.2":
        if sector == "kitchen":
            example = ("stock 2;talk;sell", "备餐 2；访谈；销售")[i]
        if sector == "ecommerce":
            example = ("stock 3;talk", "进货 3；访谈")[i]
    for zh, key in ALIASES.items():
        if key in ops.EXTRA and s["version"] == "0.1":
            continue
        if key == "stock":
            if (zh, sector) in [("备餐","kitchen"), ("进货","ecommerce")]:
                lines.append(f"{zh if i else 'stock'} N    3h / {SCENARIOS[sector]['unit']} × N / 5")
            continue
        if key == "collect" and sector != "enterprise" or key == "align" and not s["partner_bp"]:
            continue
        if key in COSTS:
            h, cost, e = COSTS[key]
            lines.append(f"{zh if i else key:<10}  {h:2}h / {cost:3} / {e:2}")
    if s["version"] == "0.2":
        lines.append(("Funding grants veto over hiring, borrowing and pivots. Ask the board first.",
                      "融资后招聘、借款、转型须先获董事会同意。")[i])
    lines.extend([("sell 700  |  try 4 50 Test a referral channel", "销售 700  |  实验 4 50 测试转介绍渠道")[i],
                  ("Hire +290/w next week. Loan 1500 due in 8 weeks at 0.5%/w. Pitch offers 20% for 3000.",
                   "招聘下周起每周增加 290。借款 1500，周息 0.5%，8 周后到期。融资以 20% 换 3000。")[i],
                  (f"Example: {example}  |  help · show · audit · card · fork NAME · load NAME · restart NAME · quit",
                   f"示例  {example}  |  帮助 · 面板 · 核对 · 成绩 · 分支 名称 · 读档 名称 · 重开 名称 · 离开")[i]])
    return "\n".join(lines)


def audit(s):
    """Render a trusted read-only answer even if chat context has been discarded."""
    from integrity import brief
    view = brief(s)
    i = int(s["config"]["lang"] == "zh")

    def t(en, zh):
        return zh if i else en

    ledger = view["ledger"]
    lines = [f"FounderSim · W{s['week']} · " + t("Verified local simulation", "本地模拟账目核对"),
             t("Likes and promises create no orders. Loans and equity are financing.",
               "点赞和口头承诺不产生订单。借款和股权融资计入筹资。"),
             f"{t('Orders / cumulative revenue / cumulative profit','订单 / 累计收入 / 累计利润')}  "
             f"{s['paid']} / {s['revenue']} / {s['profit']}"]
    if s["history"]:
        r = view["last_turn"]
        lines += [f"{t('Week revenue / week profit','本周收入 / 本周利润')}  {r['revenue']} / {r['profit']}",
                  f"{t('Opening + operating + financing = closing cash','期初现金＋经营现金流＋筹资现金流＝期末现金')}  "
                  f"{r['opening_cash']} {r['operating']:+} {r['financing']:+} = {s['cash']}"]
    else:
        lines.append(f"{t('Opening cash','期初现金')}  {s['cash']}")
    due = ledger["loan_due_week"]
    lines.append(f"{t('Loan principal','借款本金')} {s['debt']} " +
                 (f"→ W{due}" if due else "") + f"   {t('Equity raised','股权融资')} {s['raised']}")
    invoices = [f"{x['amount']} → W{x['due']}" for x in s.get("invoices",[])]
    if s["ar"] and not invoices:
        invoices.append(f"{s['ar']} → W{s['week']+1}")
    lines.append(t("Customer invoices  ","客户应收  ") + (" · ".join(invoices) or "0"))
    lines.append(f"{t('Inventory / deferred revenue','库存 / 待履约预收款')} "
                 f"{s.get('inventory',0)} / {s.get('deferred',0)}")
    decisions = {
        "declined": t("Declined", "拒绝投资"), "funded": t("Funded", "完成投资"),
        "approved": t("Board approved", "董事会批准"), "veto": t("Veto", "董事会否决"),
        "consent_used": t("Consent used", "授权已使用"),
    }
    for week, event in s["npcs"]["investor"]["memory"]:
        if event in decisions:
            lines.append(f"W{week} · {t('Investor','投资人')} · {decisions[event]}")
    lines.append(f"{t('Reconciliation gap','对账差额')} {view['balance_gap']}")
    return "\n".join(lines)
