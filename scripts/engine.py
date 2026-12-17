"""FounderSim 0.2. One week per atomic plan. All money is in whole units."""
from copy import deepcopy
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit
import json

if __package__:
    from .common import RuleError, bounded, remember, require, roll
    from . import operations as ops
else:
    from common import RuleError, bounded, remember, require, roll
    import operations as ops

ROOT = Path(__file__).resolve().parents[1]
SCENARIOS = {p.stem: json.loads(p.read_text(encoding="utf8"))
             for p in sorted((ROOT / "scenarios").glob("*.json"))}
# overhead %, conversion adjustment, adverse event per 100
LEVELS = {"easy": (80, 10, 8), "normal": (100, 0, 16), "hard": (125, -10, 26)}
DEFAULTS = dict(lang="zh", mode="virtual", country="CN", region="Shanghai",
                industry="", currency="CNY", cash=None, difficulty="normal",
                goal="sustainable", seed=42, scenario="studio", hours=32,
                sales=2, tech=2, network=3, evidence=[], cofounder="no")
# hours, cash, energy
COSTS = dict(talk=(4, 20, 6), build=(12, 180, 18), sell=(8, 40, 12),
             negotiate=(4, 0, 6), pitch=(8, 50, 12), hire=(6, 250, 9),
             pivot=(12, 300, 18), intro=(3, 0, 4), rest=(0, 0, 0),
             loan=(3, 0, 5), repay=(1, 0, 2), exit=(0, 0, 0))
ALIASES = dict(zip("访谈 研发 销售 谈判 融资 招聘 转型 引荐 休息 借款 还款 退出 实验".split(),
                   [*COSTS, "try"]))
COSTS.update(stock=(3, 0, 5), support=(5, 40, 7), collect=(3, 30, 4),
             coach=(4, 40, 6), align=(4, 0, 6), board=(4, 0, 6))
ALIASES.update(进货="stock", 备餐="stock", 维护="support", 催收="collect",
               带教="coach", 沟通="align", 董事会="board")
ROLES = ("buyer", "supplier", "investor")


def validate_evidence(items):
    require(type(items) is list and len(items) <= 10, "证据格式错误 / invalid evidence")
    for item in items:
        require(type(item) is dict and set(item) == {"url", "accessed", "claim"}
                and all(type(x) is str and x.isprintable() and 0 < len(x.strip()) <= len(x) <= 500 for x in item.values()),
                "来源、查阅日期、事实缺一不可 / need url, accessed, claim")
        u = urlsplit(item["url"])
        require(item["url"].startswith(("https://", "http://")) and " " not in item["url"] and u.hostname and not u.username,
                "来源网址无效 / invalid source URL")
        try:
            d = date.fromisoformat(item["accessed"])
        except ValueError:
            raise RuleError("日期无效 / invalid date") from None
        require(d.isoformat() == item["accessed"] and d <= date.today(),
                "查阅日期无效 / invalid access date")


def new(*, version="0.2", **options):
    require(version in ("0.1", "0.2"), "不支持的版本 / unsupported version")
    c = deepcopy({**DEFAULTS, **options})
    if version == "0.2" and "scenario" not in options and isinstance(c["industry"], str):
        presets = {"saas": "saas", "餐饮": "kitchen", "catering": "kitchen",
                   "电商": "ecommerce", "ecommerce": "ecommerce", "e-commerce": "ecommerce",
                   "企业服务": "enterprise", "enterprise": "enterprise", "企业客户": "enterprise"}
        c["scenario"] = presets.get(c["industry"].strip().lower(), c["scenario"])
    require(c.keys() == DEFAULTS.keys(), "配置项未知 / unknown option")
    for key, choices in dict(lang=("en", "zh"), mode=("real", "virtual", "random"),
                             scenario=SCENARIOS, difficulty=LEVELS).items():
        require(c[key] in choices, f"{key} ∉ {list(choices)}")
    for key, low, high in (("seed", 0, 2**31-1), ("sales", 0, 5), ("tech", 0, 5),
                           ("network", 0, 10), ("hours", 12, 40)):
        require(type(c[key]) is int and low <= c[key] <= high, f"{key} ∈ [{low},{high}]")
    require(c["cofounder"] in ("yes", "no"), "cofounder yes|no")
    if version == "0.1":
        require(c.pop("cofounder") == "no" and c["scenario"] in ("studio", "kitchen", "applause"),
                "旧版不支持 / unavailable in v0.1")
    if c["mode"] == "random":
        for key, base, span in (("sales", 0, 5), ("tech", 0, 5), ("network", 1, 6),
                                ("hours", 20, 21)):
            c[key] = base + roll(c["seed"], 0, key, span)
        if c["cash"] is None:
            c["cash"] = 1500 + roll(c["seed"], 0, "cash", 6001)
    scenario = SCENARIOS[c["scenario"]]
    if c["cash"] is None:
        c["cash"] = scenario["cash"]
    require(type(c["cash"]) is int and 0 <= c["cash"] <= 10**9, "资金无效 / invalid cash")
    if c["industry"] == "":
        c["industry"] = scenario["industry"]
    for key in ("country", "region", "industry", "goal", "currency"):
        require(type(c[key]) is str and c[key].isprintable() and 0 < len(c[key].strip()) <= len(c[key]) <= 100,
                f"invalid {key}")
    validate_evidence(c["evidence"])
    state = dict(version=version, config=c, week=0, status="active", cash=c["cash"],
                ar=0, debt=0, due=0, founder_bp=10000, profit=0, revenue=0, raised=0,
                paid=0, streak=0, best=0, team=0, quality=0, leads=1, insights=0,
                segment=0, fit=scenario["fit"], price=scenario["price"], pressure=20,
                energy=100, sales=c["sales"], tech=c["tech"], network=c["network"],
                npcs={k: dict(trust=30, memory=[]) for k in ROLES}, history=[])
    if version == "0.2":
        ops.initialize(state)
    return state


def restart(state):
    return new(version=state["version"], **state["config"])


def overhead(s):
    c = s["config"]
    return SCENARIOS[c["scenario"]]["rent"] * LEVELS[c["difficulty"]][0] // 100 + s["team"] * 290


def quote(s, price, negotiated=False):
    percent = 85 if negotiated and s["npcs"]["buyer"]["trust"] >= 50 else 100
    return max(1, price * percent // 100)


def parse(plan):
    require(type(plan) is str and 0 < len(plan) <= 600 and plan.isprintable(),
            "行动不能为空或超长 / invalid plan")
    result = []
    for part in plan.replace("；", ";").split(";"):
        parts = part.strip().split(maxsplit=3)
        require(parts, "空行动 / empty action")
        key = ALIASES.get(parts[0], parts[0])
        price = None
        if key == "stock":
            require(len(parts) == 2 and parts[1].isascii() and parts[1].isdigit()
                    and 1 <= int(parts[1]) <= 100, "进货 数量 / stock 1..100")
            price = int(parts[1])
            spec = COSTS[key]
        elif key == "sell" and len(parts) == 2:
            require(parts[1].isascii() and parts[1].isdigit() and 1 <= int(parts[1]) <= 10**6,
                    "销售 正整数单价 / sell PRICE (1..1000000)")
            price = int(parts[1])
            spec = COSTS[key]
        elif key == "try":
            require(len(parts) == 4 and all(x.isascii() and x.isdigit() for x in parts[1:3]),
                    "实验 小时 金额 假设 / try HOURS COST HYPOTHESIS")
            h, cost = map(int, parts[1:3])
            require(2 <= h <= 40 and cost <= 10**9, "实验超限 / invalid experiment")
            spec = (h, cost, (3*h+1)//2)
        else:
            require(key in COSTS and len(parts) == 1,
                    "未知行动，可用 实验 小时 金额 描述 / unknown action, use try HOURS COST TEXT")
            spec = COSTS[key]
        require(key not in [a[0] for a in result], "每项每周一次 / once per week")
        result.append((key, *spec, price))
    keys = {a[0] for a in result}
    require(len(keys) == 1 or not keys.intersection({"rest", "exit", "pivot"}),
            "休息、退出或转型须单独进行 / rest, exit or pivot must stand alone")
    require(not {"repay", "loan"} <= keys, "同周不可借还 / no same-week refinancing")
    return result


def chance(s, bonus=0):
    if not s["fit"]:
        return 0
    level = LEVELS[s["config"]["difficulty"]]
    return bounded(s["fit"] + level[1] + s["sales"] * 3 + s["quality"] * 4
                   + s["npcs"]["buyer"]["trust"] // 5 - s["pressure"]
                   + min(s["insights"], 6) + bonus, 90)


def step(state, plan):
    # Public callers keep their original branch, even if a plan fails.
    return _settle(state, plan, deepcopy(state))


def replay(state, week=None):
    """Build a private state. Its append-only logs never alias the supplied save."""
    rebuilt = restart(state)
    journal = state["history"]
    if week is not None:
        require(type(week) is int and 0 <= week <= len(journal), "周数超出范围 / invalid week")
        journal = journal[:week]
    for row in journal:
        # Reusing only private append-only lists avoids copying all old weeks
        # on every replay step. Contracts, invoices and staff remain isolated.
        logs = [rebuilt["history"], *(n["memory"] for n in rebuilt["npcs"].values())]
        working = deepcopy(rebuilt, {id(log):log for log in logs})
        rebuilt = _settle(rebuilt, row["plan"], working)
    return rebuilt


def _settle(state, plan, s):
    require(state["status"] == "active", "已结束，请重开或读档 / closed, restart or load")
    actions = parse(plan)
    c = s["config"]
    seed = c["seed"]
    hours, spend, energy = [sum(a[i] for a in actions) for i in (1, 2, 3)]
    require(hours <= c["hours"], "时间不足 / time budget exceeded")
    require(energy <= s["energy"], "精力不足，请休息 / energy budget exceeded")
    s["week"] += 1
    w = s["week"]
    keys = [a[0] for a in actions]
    modern = s["version"] == "0.2"
    scenario = SCENARIOS[c["scenario"]]
    sector = c["scenario"] if modern else "legacy"
    physical = sector in ("kitchen", "ecommerce")
    if modern:
        ops.check_plan(s, keys)
    else:
        require(not ops.EXTRA.intersection(keys), "旧存档不支持新行动 / legacy save")
    closing = "exit" in keys
    fixed = overhead(s)
    interest = (s["debt"] + 199) // 200
    principal = s["debt"] if closing or w >= s["due"] or "repay" in keys else 0
    notes = []
    if modern:
        f = ops.open_week(s, closing, notes)
        collected = f["collected"]
    else:
        collected, s["ar"] = s["ar"], 0
    available = s["cash"] + collected - fixed - interest - principal
    purchase = sum(a[4] * scenario["unit"] for a in actions if a[0] == "stock")
    if sector == "saas" and "pivot" in keys:
        available -= s["deferred"]
    if sector == "saas" and not closing and "pivot" not in keys:
        available -= len(s["contracts"]) * scenario["unit"]
    available -= purchase
    if "repay" in keys:
        require(s["debt"] > 0, "无待还贷款 / no outstanding loan")
        require(available >= 0, "还款资金不足 / insufficient funds for voluntary repayment")
    require((spend == 0 and purchase == 0) or spend <= available, "先预留固定支出与到期债务 / cash budget exceeded")
    unit = scenario.get("shipping", 0) if physical else scenario["unit"]
    offered = trials = p = revenue = orders = funding = loan = variable = shock = 0
    bonus = 0
    s["debt"] -= principal
    if not s["debt"]:
        s["due"] = 0
    adverse = LEVELS[c["difficulty"]][2]
    draw = roll(seed, w, "event")
    event = "quiet"
    if not closing:
        if draw < adverse:
            event, shock = "repair", 160
        elif draw < adverse + 15:
            event = "rival"
        elif draw >= 88:
            event = "inquiry"
            s["leads"] = bounded(s["leads"] + 2, 15)
        drift = roll(seed, w, "market", 9) - 5
        s["pressure"] = bounded(s["pressure"] + drift + (9 if event == "rival" else 0), 55)
    for key, h, cost, _, price in actions:
        buyer = s["npcs"]["buyer"]
        if modern:
            ops.authorize(s, key)
        if key == "stock":
            ops.buy(s, f, price, scenario["unit"])
        elif key == "collect":
            for invoice in s["invoices"]:
                invoice["chased"] = True
            notes.append("chased")
            remember(s, "buyer", "chased", -2)
        elif key in ("board", "align"):
            ops.meeting(s, key, notes, state)
        elif key == "talk":
            s["insights"] += 1
            s["leads"] = bounded(s["leads"] + 2, 15)
            remember(s, "buyer", "interview", 7)
            notes.append("no_budget" if not s["fit"] else "interest")
        elif key == "build":
            help_build = "partner" in s["npcs"] and s["npcs"]["partner"]["trust"] >= 35
            s["quality"] = bounded(s["quality"] + 1 + s["tech"] // 3 + int(help_build), 8)
            s["tech"] = bounded(s["tech"] + 1, 5)
        elif key == "try":
            success = roll(seed, w, key) < min(80, h*3 + cost//20 + s["sales"]*4)
            s["insights"] += 1
            s["leads"] = bounded(s["leads"] + int(success)*3, 15)
            notes.append("signal" if success else "null")
        elif key == "intro":
            require(s["network"] > 0, "没有可用引荐 / no contacts left")
            s["network"] -= 1
            s["leads"] = bounded(s["leads"] + 3, 15)
            remember(s, "investor", "intro", 8)
        elif key == "negotiate":
            # A supplier insists on volume before offering a one-week discount.
            deal = s["paid"] >= 3 and s["npcs"]["supplier"]["trust"] >= 35
            if sector in ("saas", "kitchen"):
                deal = False
            if deal:
                unit = unit * 85 // 100
            remember(s, "supplier", "discount" if deal else "refusal", 2 if deal else -2)
            notes.append("discount" if deal else "refusal")
            if sector in ("saas", "kitchen", "ecommerce"):
                if buyer["trust"] >= 40:
                    bonus = 8
                notes.append("prepaid")
            elif buyer["trust"] >= 40:
                bonus = 12
                notes.append("terms")
            else:
                remember(s, "buyer", "pressure", -4)
        elif key == "sell":
            capacity = max(0, available - spend) // unit if unit else s["stock"]
            if physical:
                capacity = min(capacity, s["stock"])
            trials = min(s["leads"], 3 + state["team"]*2, capacity)
            offered = quote(s, price or s["price"], bonus > 0)
            adjustment = min(20, (s["price"] - offered) * 70 // s["price"])
            if modern:
                adjustment += ops.rival_effect(s, offered)
            p = chance(s, bonus + adjustment)
            orders = sum(roll(seed, w, f"buyer{i}") < p for i in range(trials))
            notes.append("sold" if orders else ("rejected" if trials else "blocked"))
            s["leads"] -= trials
            variable = orders * (unit + (scenario["unit"] if physical else 0))
            revenue = orders * offered
            if modern:
                ops.invoice_sale(s, revenue, bonus, orders, scenario["unit"], f)
            else:
                s["ar"] = revenue // 2 if bonus or orders >= 2 else 0
            if trials:
                remember(s, "buyer", "delivery" if orders else "pass", 5 if orders else -3)
                s["sales"] = bounded(s["sales"] + 1, 5)
            if orders:
                remember(s, "supplier", "volume", orders * 2)
                s["pressure"] = bounded(s["pressure"] + orders, 55)
        elif key == "pitch":
            inv = s["npcs"]["investor"]
            accepted = (s["paid"] >= 4 and inv["trust"] >= 35 and not s["raised"]
                        and s["debt"] == 0)
            if accepted:
                funding = 3000
                if modern:
                    s["investor_bp"] = 2000
                    s["founder_bp"] = s["founder_bp"] * 80 // 100
                    s["partner_bp"] = s["partner_bp"] * 80 // 100
                else:
                    s["founder_bp"] -= 2000
            remember(s, "investor", "funded" if accepted else "declined", 10 if accepted else -5)
            notes.append("funded" if accepted else "declined")
        elif key == "hire":
            require(s["team"] < 3, "团队已满 / team limit")
            s["team"] += 1
            if modern:
                s["staff"].append(dict(hired=w, morale=75))
                remember(s, "staff", "hired", 0)
        elif key == "pivot":
            s["segment"] += 1
            s["fit"] = 18 + roll(seed, w, "pivot", 29)
            s["quality"] //= 2
            s["leads"], s["insights"] = 1, 0
            remember(s, "buyer", "pivot", 30 - buyer["trust"])
            notes.append("pivot")
        elif key == "loan":
            require(not state["debt"], "先结清贷款 / outstanding loan")
            loan = 1500
            s["debt"], s["due"] = loan, w + 8
        elif key == "rest":
            s["network"] = bounded(s["network"] + 1, 10)
    s["energy"] = bounded(s["energy"] - energy + (45 if "rest" in keys else 22))
    if not orders and s["leads"] and w % 3 == 0:
        s["leads"] -= 1
    if modern:
        revenue, variable = ops.close_trade(s, state, f, keys, orders, revenue, variable,
                                            scenario["unit"], notes)
    expenses = fixed + interest + spend + variable + shock + (f["loss"] + f["waste"] if modern else 0)
    profit = revenue - expenses
    operating = profit + (f["adjustment"] if modern else collected - s["ar"])
    if modern:
        ops.people(s, keys, f, profit, notes)
    financing = loan + funding - principal
    s["cash"] += operating + financing
    s["profit"] += profit
    s["raised"] += funding
    s["revenue"] += revenue
    s["paid"] += orders
    paid_service = orders or (modern and sector == "saas" and revenue > 0)
    s["streak"] = s["streak"] + 1 if profit > 0 and operating >= 0 and paid_service else 0
    s["best"] = max(s["best"], s["streak"])
    if s["cash"] < 0:
        s["status"] = "bankrupt"
    elif closing:
        s["status"] = "exited"
    s["history"].append(dict(plan=plan, event=event, notes=notes, hours=hours, energy=energy,
                             fixed=fixed, interest=interest, principal=principal, spend=spend,
                             variable=variable, shock=shock, revenue=revenue, orders=orders,
                             trials=trials, chance=p, offered=offered,
                             collected=collected, ar=s["ar"], profit=profit, operating=operating,
                             loan=loan, funding=funding, financing=financing, cash=s["cash"]))
    if modern:
        s["history"][-1]["ops"] = f
        require(s["cash"] + s["ar"] + s["inventory"] ==
                c["cash"] + s["profit"] + s["raised"] + s["debt"] + s["deferred"],
                "资产核对失败 / balance mismatch")
        require(s["clients"] + s["lost"] + s["retired"] == s["paid"],
                "客户数核对失败 / customer count mismatch")
        require(s["founder_bp"] + s["partner_bp"] + s["investor_bp"] == 10000,
                "股权核对失败 / ownership mismatch")
    return s


def canonical(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, allow_nan=False)


def validate(state):
    """Rebuild even derived fields and NPC memories. Saves are untrusted input."""
    try:
        rebuilt = replay(state)
        require(canonical(rebuilt) == canonical(state), "存档复算不一致 / save replay mismatch")
        return rebuilt
    except (KeyError, TypeError, IndexError, AttributeError) as exc:
        raise RuleError("存档结构错误 / malformed save") from exc
