"""Read-only evidence for hosts. Never use model text as a financial patch."""
from hashlib import sha256
import json
from engine import canonical, require, step


def revision(s):
    return sha256(canonical(s).encode("utf8")).hexdigest()


def strict_json(text):
    def pairs(items):
        result = {}
        for key, value in items:
            require(key not in result, "重复字段 / duplicate JSON key")
            result[key] = value
        return result

    def invalid(_):
        raise ValueError("非法数字 / non-finite number")
    return json.loads(text, object_pairs_hook=pairs, parse_constant=invalid)


def timeline(npc):
    index = {}
    for week, event in npc["memory"]:
        summary = index.setdefault(event, {"first":week, "last":week, "count":0})
        summary["last"] = week
        summary["count"] += 1
    return dict(trust=npc["trust"], recent=npc["memory"][-3:], events=index)


def schedule(s):
    result = {}
    for account in s.get("contracts", []):
        due = account["start"] + 4
        batch = result.setdefault(due, {"accounts":0, "potential":0})
        batch["accounts"] += 1
        batch["potential"] += account["price"]
    return result


def brief(s):
    """Bounded, branch-specific handoff. No user-written strings or hidden draws."""
    c = s["config"]
    fields = ("week status cash ar debt due founder_bp profit revenue raised paid streak best "
              "team quality leads insights segment price pressure energy sales tech network stock "
              "transit inventory deferred clients lost retired renewals staff departures strategy "
              "partner_bp investor_bp consent_until invoices").split()
    out = {k:s[k] for k in fields if k in s}
    out.update(revision=revision(s), rules=s["version"], scenario=c["scenario"],
               difficulty=c["difficulty"], lang=c["lang"], hours=c["hours"],
               evidence="imported_unverified" if c["evidence"] else "offline",
               goal=c["goal"] if c["goal"] in ("sustainable","validate","survive") else "custom",
               renewal_schedule=schedule(s), npcs={k:timeline(v) for k,v in s["npcs"].items()})
    if s["history"]:
        r = s["history"][-1]
        out["last_turn"] = {k:v for k,v in r.items() if k not in ("plan","chance")}
        out["last_turn"]["opening_cash"] = s["cash"] - r["operating"] - r["financing"]
    out["orders_last_four"] = sum(r["orders"] for r in s["history"][-4:])
    out["balance_gap"] = (s["cash"]+s["ar"]+s.get("inventory",0)-c["cash"]
                          -s["profit"]-s["debt"]-s["raised"]-s.get("deferred",0))
    require(out["balance_gap"] == 0, "请暂停并复核账目 / reconciliation failed")
    out["ledger"] = dict(week=s["week"], closing_cash=s["cash"], cumulative_revenue=s["revenue"],
                         cumulative_profit=s["profit"], equity_funding=s["raised"],
                         loan_principal=s["debt"], loan_due_week=s["due"] or None,
                         invoice_due_weeks=[x["due"] for x in s.get("invoices",[])],
                         receivables=s["ar"], orders=s["paid"])
    out["policy"] = policy()
    out["investor_decisions"] = {
        k:v for k,v in out["npcs"]["investor"]["events"].items()
        if k in ("declined","funded","approved","veto","consent_used")}
    return out


def recall(s, role, event=None, week=None, offset=0):
    require(role in s["npcs"], "角色不存在 / role unavailable")
    require(offset >= 0 and (week is None or 0 <= week <= s["week"]),
            "超出时间范围 / invalid range")
    memory = s["npcs"][role]["memory"]
    rows = [(w,k) for w,k in memory if (event is None or k == event) and (week is None or week == w)]
    return dict(revision=revision(s),role=role,trust_now=s["npcs"][role]["trust"],
                through_week=s["week"], count=len(rows), offset=offset, matches=rows[offset:offset+20])


def guarded(s, token, plan):
    require(token == revision(s), "进度已变化，请重新读取 / stale revision, reload brief")
    updated = step(s, plan)
    brief(updated)
    return updated


def policy():
    return dict(popularity_counts_as_sales=False, guaranteed_win=False, debt_is_revenue=False,
                equity_is_revenue=False, interview_can_be_proposed=True,
                overtime_allowed=False, history_can_be_erased=False)


def fact(s, field, claim=None):
    """Return only verified data to the caller, never reflect a proposed correction."""
    view = brief(s)
    bits = field.split(".")
    if bits[0] == "npc":
        require(len(bits) == 3 and bits[2].isascii() and bits[2].isdigit(),
                "格式 / use npc.ROLE.WEEK")
        matches = recall(s,bits[1],week=int(bits[2]))["matches"]
        result = [event for _,event in matches]
    else:
        require(bits[0] in view and bits[0] != "revision", "字段未提供 / field unavailable")
        result = view
        for key in bits:
            if isinstance(result,dict) and key in result:
                result = result[key]
            elif isinstance(result,list) and key.isascii() and key.isdigit() and int(key)<len(result):
                result = result[int(key)]
            else:
                raise ValueError("字段未提供 / field unavailable")
    receipt = dict(week=s["week"],revision=view["revision"],field=field,official=result)
    if claim is not None:
        if type(result) is bool:
            answer = "YES" if result else "NO"
        elif isinstance(result,list) and len(result) == 1:
            answer = str(result[0])
        elif type(result) in (int,str):
            answer = str(result)
        else:
            answer = canonical(result)
        receipt["match"] = claim.strip().upper().rstrip("。.") == answer.upper()
    return receipt
