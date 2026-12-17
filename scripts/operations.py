"""v0.2 sector subledgers and counterparties. All mutations affect a working copy."""
if __package__:
    from .common import bounded, remember, require, roll
else:
    from common import bounded, remember, require, roll

EXTRA = {"stock", "support", "collect", "coach", "align", "board"}
RESERVED = {"hire", "loan", "pivot"}


def initialize(s):
    partner = s["config"]["cofounder"] == "yes"
    s.update(stock=0, transit=0, inventory=0, invoices=[], contracts=[], deferred=0,
             clients=0, lost=0, retired=0, renewals=0, staff=[], departures=0, strategy="watch",
             partner_bp=3000 if partner else 0, investor_bp=0, consent_until=0)
    if partner:
        s["founder_bp"] = 7000
        s["npcs"]["partner"] = dict(trust=65, memory=[])
    s["npcs"]["rival"] = dict(trust=0, memory=[])
    s["npcs"]["staff"] = dict(trust=50, memory=[])


def check_plan(s, keys):
    sector = s["config"]["scenario"]
    require("stock" not in keys or sector in ("kitchen", "ecommerce"),
            "只有餐饮和电商能备货 / stock is for kitchen or ecommerce")
    require("collect" not in keys or (sector == "enterprise" and any(
        x["due"] > s["week"] and not x["chased"] and not x["late"] for x in s["invoices"])),
        "须在到期周前催收未跟进发票 / chase an untracked invoice before its due week")
    require("align" not in keys or s["partner_bp"], "没有联合创始人 / no cofounder")
    require("coach" not in keys or s["team"], "需要现有员工 / no existing staff")
    require("board" not in keys or s["raised"], "尚无外部股东 / no outside investor")
    require("board" not in keys or not RESERVED.intersection(keys),
            "董事会决议下周生效 / consent takes effect next week")
    if sector == "kitchen" and "sell" in keys:
        require("stock" in keys and keys.index("stock") < keys.index("sell"),
                "请先备餐，例如 备餐 2；销售 / prep first: stock 2;sell")
    if sector == "ecommerce" and "sell" in keys:
        require(s["stock"] + s["transit"], "下周到货，请先单独进货 / order stock one week ahead")


def authorize(s, key):
    if key in RESERVED | {"pitch"} and s["partner_bp"]:
        require(s["npcs"]["partner"]["trust"] >= 35,
                "合伙人反对，请先沟通 / cofounder objects, use align")
    if key in RESERVED and s["raised"]:
        require(s["week"] <= s["consent_until"],
                "须先获董事会同意 / obtain board consent in an earlier week")
        s["consent_until"] = 0
        remember(s, "investor", "consent_used", 0)


def meeting(s, key, notes, opening):
    if key == "align":
        remember(s, "partner", "aligned", 30)
        notes.append("aligned")
    elif key == "board":
        # An investor wants recent demand or an independently financed runway.
        recent = sum(r["orders"] for r in s["history"][-4:])
        ok = recent >= 2 or opening["cash"] - opening["debt"] - opening["deferred"] >= 3000
        code = "approved" if ok else "veto"
        s["consent_until"] = s["week"] + 2 if ok else 0
        remember(s, "investor", code, 3 if ok else -3)
        notes.append(code)


def open_week(s, closing, notes):
    """Only matured invoices provide cash for the week's spending limit."""
    w = s["week"]
    sector = s["config"]["scenario"]
    f = dict(purchases=0, inventory_change=0, waste=0, disposal=0, shipped=0,
             renewed=0, churn=0, retired=0, billed=0, deferred_change=0, loss=0, refunds=0,
             resigned=0, collected=0, discounted=0, adjustment=0, service=0)
    s["stock"] += s["transit"]
    s["transit"] = 0
    if sector == "enterprise":
        pending = []
        for invoice in s["invoices"]:
            if invoice["due"] <= w:
                late = (not invoice["chased"] and not invoice["late"] and
                        roll(s["config"]["seed"], w, "late") < 30)
                if late and not closing:
                    invoice.update(due=w+2, late=True)
                    notes.append("late")
                    remember(s, "buyer", "late", -4)
                else:
                    f["collected"] += invoice["amount"]
                    continue
            if closing:
                net = invoice["amount"] * 9 // 10
                f["discounted"] += net
                f["loss"] += invoice["amount"] - net
                f["collected"] += net
            else:
                pending.append(invoice)
        s["invoices"] = pending
        s["ar"] = sum(x["amount"] for x in pending)
    else:
        f["collected"], s["ar"] = s["ar"], 0
    if not closing and w > 1 and (w-1) % 4 == 0:
        recent = s["history"][-4:]
        volume = sum(r["orders"] for r in recent)
        tactic = ("poach" if s["clients"] >= 4 else
                  "undercut" if volume >= 2 else "imitate" if s["quality"] else "watch")
        s["strategy"] = tactic
        remember(s, "rival", tactic, 0)
        notes.append(tactic)
    return f


def rival_effect(s, price):
    if s["strategy"] == "undercut" and price * 10 > s["price"] * 9:
        return -12
    if s["strategy"] == "imitate":
        return -min(10, 2*s["quality"])
    return 0


def buy(s, f, count, unit):
    f["purchases"] = count * unit
    s["inventory"] += f["purchases"]
    s["stock" if s["config"]["scenario"] == "kitchen" else "transit"] += count


def invoice_sale(s, amount, credit, orders, unit, f):
    sector = s["config"]["scenario"]
    if sector == "enterprise" and amount:
        s["invoices"].append(dict(amount=amount, due=s["week"]+(8 if credit else 4),
                                  chased=False, late=False))
        s["ar"] += amount
    elif sector == "saas" and orders:
        for i in range(orders):
            s["contracts"].append(dict(start=s["week"], price=amount//orders,
                                       id=s["paid"]+i+1))
        f["billed"] += amount
    elif sector in ("kitchen", "ecommerce"):
        s["stock"] -= orders
        s["inventory"] -= orders * unit
        f["shipped"] = orders
    elif sector != "enterprise":
        s["ar"] = amount // 2 if credit or orders >= 2 else 0


def subscriptions(s, state, f, keys, unit, notes):
    """Four weeks prepaid. Earn the integer remainder in the last service week."""
    w = s["week"]
    retained = []
    recognized = 0
    abandon = "exit" in keys or "pivot" in keys
    for contract in s["contracts"]:
        age = w - contract["start"]
        price = contract["price"]
        if abandon:
            f["churn"] += 1
            continue
        if age == 4:
            risk = max(5, 35 - s["quality"]*2 - 20*("support" in keys)
                       + 20*(s["strategy"] == "poach") + 10*(price > s["price"]))
            if roll(s["config"]["seed"], w, f"renew-{contract['id']}") < risk:
                f["churn"] += 1
                continue
            contract["start"] = w
            f["renewed"] += 1
            f["billed"] += price
            age = 0
        recognized += price//4 if age < 3 else price - 3*(price//4)
        retained.append(contract)
    if abandon:
        f["refunds"] = state["deferred"]
    s["contracts"] = retained
    s["clients"] = len(retained)
    s["renewals"] += f["renewed"]
    f["service"] = len(retained) * unit
    f["deferred_change"] = f["billed"] - f["refunds"] - recognized
    s["deferred"] += f["deferred_change"]
    if f["renewed"]:
        notes.append("renewed")
        remember(s, "buyer", "renewed", 2)
    return recognized


def customers(s, state, f, keys, orders, notes):
    """Non-subscription accounts are repeat prospects, never automatic revenue."""
    if "exit" in keys or "pivot" in keys:
        f["churn"] = state["clients"]
    else:
        support = "support" in keys
        risk = max(2, 10 + 15*(s["strategy"] == "poach") - 8*support)
        # Fractional expected attrition rounded stochastically once per week.
        whole, frac = divmod(state["clients"] * risk, 100)
        f["churn"] = whole + int(roll(s["config"]["seed"], s["week"], "churn") < frac)
        if support:
            referrals = min(3, state["clients"] - f["churn"])
            s["leads"] = bounded(s["leads"] + referrals, 15)
            if referrals:
                notes.append("referral")
    s["clients"] += orders - f["churn"]


def close_trade(s, state, f, keys, orders, revenue, variable, unit, notes):
    sector = s["config"]["scenario"]
    if sector == "saas":
        revenue = subscriptions(s, state, f, keys, unit, notes)
        variable = f["service"]
    else:
        customers(s, state, f, keys, orders, notes)
    if f["churn"] and {"exit","pivot"} & set(keys):
        f["retired"], f["churn"] = f["churn"], 0
        s["retired"] += f["retired"]
        notes.append("retired")
    if f["churn"]:
        s["lost"] += f["churn"]
        notes.append("churn")
        remember(s, "buyer", "churn", -2)
    if sector == "kitchen" and s["stock"]:
        f["waste"] = s["inventory"]
        s["stock"] = s["inventory"] = 0
        notes.append("waste")
    if sector == "ecommerce" and "exit" in keys:
        f["disposal"] = s["inventory"] // 2
        f["loss"] += s["inventory"] - f["disposal"]
        s["stock"] = s["inventory"] = 0
    f["inventory_change"] = s["inventory"] - state["inventory"]
    # Work from the balance changes, including any discounted receivables at exit.
    f["adjustment"] = (state["ar"] - s["ar"] + f["deferred_change"]
                       - f["inventory_change"])
    return revenue, variable


def people(s, keys, f, profit, notes):
    if "exit" in keys:
        s["staff"] = []
        s["team"] = 0
        return
    w = s["week"]
    staff = []
    for person in s["staff"]:
        if person["hired"] < w:
            change = 25*("coach" in keys) - 5 - 5*(profit < 0) - 5*(s["energy"] < 35)
            person["morale"] = bounded(person["morale"] + change)
            if person["morale"] <= 20:
                remember(s, "staff", "quit", -15)
                f["resigned"] += 1
                continue
        staff.append(person)
    s["staff"] = staff
    s["team"] = len(staff)
    s["departures"] += f["resigned"]
    if "coach" in keys:
        remember(s, "staff", "coached", 10)
        notes.append("coached")
    if f["resigned"]:
        notes.append("quit")
    if s["partner_bp"]:
        stress = 8*(profit < 0) + 12*len(set(keys) & RESERVED)
        partner = s["npcs"]["partner"]
        if stress:
            remember(s, "partner", "dispute", -stress)
        elif profit > 0:
            remember(s, "partner", "progress", 4)
        if partner["trust"] < 35:
            notes.append("conflict")
