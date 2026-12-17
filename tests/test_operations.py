"""v0.2 regression tests using only real opening states and accepted plans."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from engine import new, step, validate, RuleError, SCENARIOS, LEVELS, restart
from play import branch, compare
from report import panel, menu, card, goal


def weeks(s, *plans):
    for p in plans:
        s = step(s, p)
    return s


def row(s):
    return s["history"][-1]


def funded(partner=False):
    return weeks(new(seed=11, cofounder="yes" if partner else "no"),
                 "talk;sell", "talk;sell", "talk;sell", "intro;pitch")


class Sectors(unittest.TestCase):
    def test_aliases_and_canonical_restart(self):
        for name, scenario in [("SaaS","saas"), ("餐饮","kitchen"), ("电商","ecommerce"),
                               ("企业服务","enterprise")]:
            s = new(industry=name)
            self.assertEqual(s["config"]["scenario"], scenario)
            self.assertEqual(restart(s), s)
        self.assertEqual(new(industry="电商",scenario="studio")["config"]["scenario"], "studio")
        with self.assertRaises(RuleError):
            new(cofounder="maybe")

    def test_subscription_revenue_and_renewal_fork(self):
        s = step(new(scenario="saas", seed=14), "talk;sell")
        self.assertEqual((s["paid"], s["deferred"], s["revenue"]), (1,540,180))
        self.assertEqual((s["cash"], s["profit"]), (5765,-275))
        s = weeks(s, "rest", "rest", "rest")
        self.assertEqual((s["deferred"], s["revenue"]), (0,720))
        lost, kept = step(s,"rest"), step(s,"维护")
        self.assertEqual((lost["clients"], lost["lost"], lost["cash"]), (0,1,4060))
        self.assertEqual((kept["clients"], kept["renewals"], kept["cash"]), (1,1,4705))
        self.assertEqual((kept["paid"],kept["revenue"],kept["deferred"]), (1,900,540))
        self.assertEqual(branch(validate(kept),4),s)
        self.assertIn("+645",compare(lost,kept))
        self.assertEqual(kept["npcs"]["buyer"]["memory"][-1], [5,"renewed"])

    def test_published_renewal_table(self):
        case = (ROOT/"examples/RENEWAL.md").read_text()
        records = [line for line in case.splitlines() if line.startswith("| ") and line[2].isdigit()]
        self.assertEqual(len(records),6)
        s = new(scenario="saas",seed=14)
        for line in records:
            week,plan,*values = [x.strip() for x in line.strip("|").split("|")]
            current = step(s,plan)
            observed = [current["cash"],row(current)["revenue"],row(current)["profit"],
                        current["deferred"],current["clients"]]
            self.assertEqual(observed,[int(v.replace(",","").replace("−","-")) for v in values])
            if week != "5 A":
                s = current

    def test_subscription_rounding_and_refunds(self):
        s = step(new(scenario="saas",seed=14), "talk;sell 719")
        self.assertEqual(row(s)["revenue"],179)
        t = weeks(s,"rest","rest","rest")
        self.assertEqual((t["revenue"],row(t)["revenue"],t["deferred"]), (719,182,0))
        for plan in ("exit", "pivot"):
            t = step(s,plan)
            self.assertEqual(t["deferred"],0)
            self.assertEqual(t["contracts"],[])
            self.assertEqual((t["lost"], t["retired"]), (0,1))
            self.assertEqual(row(t)["ops"]["refunds"],540)
            self.assertEqual(row(t)["operating"],row(t)["profit"]-540)

    def test_food_waste(self):
        s = new(scenario="kitchen")
        with self.assertRaises(RuleError):
            step(s,"sell;stock 2")
        t = step(s,"备餐 3；访谈；销售")
        self.assertEqual((t["paid"], t["inventory"], t["stock"]), (2,0,0))
        self.assertEqual((row(t)["variable"],row(t)["ops"]["waste"]), (660,330))
        self.assertEqual(t["profit"], -490)
        self.assertEqual(row(step(s,"stock 2"))["ops"]["waste"],660)
        self.assertEqual(row(step(t,"rest"))["ops"]["waste"],0)

    def test_ecommerce_in_transit_and_cost(self):
        s = new(scenario="ecommerce",seed=0)
        with self.assertRaises(RuleError):
            step(s,"stock 5;sell")
        t = step(s,"进货 5；访谈")
        self.assertEqual((t["stock"],t["transit"],t["inventory"]), (0,5,1050))
        self.assertEqual(row(t)["operating"],row(t)["profit"]-1050)
        u = step(t,"sell")
        self.assertEqual((u["paid"],u["stock"],u["inventory"],u["cash"]), (1,4,840,3985))
        self.assertEqual(row(u)["variable"],235)
        self.assertEqual(row(u)["operating"],row(u)["profit"]+210)
        v = step(u,"exit")
        self.assertEqual((v["inventory"],row(v)["ops"]["loss"],row(v)["ops"]["disposal"]),
                         (0,420,420))
        self.assertEqual(v["cash"]-u["cash"],420-250)

    def test_inventory_limits(self):
        for sector in ("kitchen","ecommerce"):
            s = new(scenario=sector,cash=500)
            old = deepcopy(s)
            for p in ("stock 0", "stock -2", "stock 101", "stock 4", "stock 2;loan"):
                with self.assertRaises(RuleError):
                    step(s,p)
                self.assertEqual(s,old)
        with self.assertRaises(RuleError):
            step(new(),"stock 1")

    def test_invoice_delay_and_collection(self):
        s = step(new(scenario="enterprise",seed=0),"talk;sell")
        self.assertEqual((s["ar"],s["cash"],s["profit"]), (1800,6530,730))
        self.assertEqual(s["invoices"][0]["due"],5)
        early = weeks(s,"催收","rest","rest","rest")
        late = weeks(s,"rest","rest","rest","rest")
        self.assertEqual((early["ar"],row(early)["collected"]), (0,1800))
        self.assertEqual((late["ar"],late["invoices"][0]["due"]), (1800,7))
        self.assertEqual(early["cash"]-late["cash"],1770)
        self.assertEqual(row(weeks(late,"rest","rest"))["collected"],1800)
        self.assertEqual(row(weeks(late,"rest","rest","rest"))["collected"],0)
        with self.assertRaises(RuleError):
            step(branch(late,4),"collect")
        closed = step(s,"exit")
        self.assertEqual((closed["ar"],row(closed)["collected"],row(closed)["ops"]["loss"]),
                         (0,1620,180))

    def test_invoice_goal_needs_customer_cash(self):
        s = step(new(scenario="enterprise",seed=0,goal="validate",lang="en"),"talk;sell")
        self.assertIn("Unmet",goal(s))
        self.assertIn("Unmet",goal(step(s,"exit")))
        self.assertIn("Met",goal(weeks(s,"collect","rest","rest","rest")))

    def test_extended_invoice(self):
        s = weeks(new(scenario="enterprise",seed=0), "talk","talk;negotiate;sell")
        self.assertIn("terms",row(s)["notes"])
        self.assertTrue(s["invoices"])
        self.assertEqual(s["invoices"][0]["due"],10)
        self.assertEqual(row(s)["collected"],0)


class People(unittest.TestCase):
    def test_quitting_and_coaching(self):
        s = step(new(cash=20000),"hire")
        a = weeks(s,*["rest"]*6)
        b = weeks(s,"rest","coach","rest","coach","rest","coach")
        self.assertEqual((a["team"],a["departures"],row(a)["fixed"]), (0,1,610))
        self.assertEqual(row(step(a,"rest"))["fixed"],320)
        self.assertEqual((b["team"],b["departures"]), (1,0))
        self.assertEqual(a["npcs"]["staff"]["memory"][-1],[7,"quit"])
        self.assertEqual(validate(b),b)

    def test_partner_conflict_and_repair(self):
        s = new(cofounder="yes")
        self.assertEqual(step(s,"build")["quality"],2)
        s = weeks(s,*["rest"]*4)
        self.assertLess(s["npcs"]["partner"]["trust"],35)
        self.assertEqual(step(s,"build")["quality"],1)
        for p in ("pivot","hire","loan","pitch"):
            with self.assertRaisesRegex(RuleError,"cofounder"):
                step(s,p)
        self.assertEqual(step(s,"沟通；招聘")["team"],1)
        self.assertEqual(weeks(s,"align","pivot")["segment"],1)

    def test_dilution_and_one_use_consent(self):
        s = funded(True)
        self.assertEqual((s["founder_bp"],s["partner_bp"],s["investor_bp"]), (5600,2400,2000))
        for p in ("hire","loan","pivot","board;loan"):
            with self.assertRaises(RuleError):
                step(s,p)
        board = step(s,"董事会")
        self.assertIn("approved",row(board)["notes"])
        t = step(board,"hire")
        self.assertEqual(t["consent_until"],0)
        with self.assertRaisesRegex(RuleError,"board"):
            step(t,"loan")
        self.assertEqual(step(board,"pivot")["segment"],1)

    def test_consent_expiry_and_veto(self):
        s = step(funded(),"board")
        s = weeks(s,"rest","rest")
        with self.assertRaisesRegex(RuleError,"board"):
            step(s,"loan")
        s = step(s,"try 2 4600 test")
        t = step(s,"board")
        self.assertIn("veto",row(t)["notes"])
        with self.assertRaisesRegex(RuleError,"board"):
            step(t,"pivot")
        self.assertEqual(step(t,"exit")["status"],"exited")

    def test_rival_reacts_to_same_seed(self):
        s = new(seed=11)
        watch = weeks(s,*["rest"]*5)
        imitate = weeks(s,"build",*["rest"]*4)
        cut = weeks(s,"talk;sell","talk;sell","rest","rest","talk;sell")
        poach = weeks(s,*["talk;sell"]*5)
        self.assertEqual([x["strategy"] for x in (watch,imitate,cut,poach)],
                         ["watch","imitate","undercut","poach"])
        self.assertEqual(poach["npcs"]["rival"]["memory"][-1],[5,"poach"])
        self.assertEqual(step(poach,"rest")["strategy"],"poach")
        self.assertGreater(row(step(cut,"talk;sell 585"))["chance"],
                           row(step(cut,"talk;sell"))["chance"]+10)

    def test_active_relationships_need_maintenance(self):
        s = weeks(new(seed=11),*["talk;sell"]*4)
        a,b = weeks(s,"rest","rest","rest"),weeks(s,"support","support","support")
        self.assertGreater(b["leads"],a["leads"])
        self.assertLessEqual(b["lost"],a["lost"])
        self.assertEqual(a["revenue"],b["revenue"])

    def test_legacy_pinned(self):
        s = new(version="0.1",scenario="kitchen")
        self.assertEqual(validate(step(s,"sell"))["version"], "0.1")
        self.assertNotIn("备餐 N",menu(s))
        with self.assertRaises(RuleError):
            step(s,"stock 2")
        with self.assertRaises(RuleError):
            compare(s,new(scenario="kitchen"))

    def test_extended_schema_and_tamper(self):
        try:
            import jsonschema
        except ImportError:
            self.skipTest("optional jsonschema")
        validator = jsonschema.Draft202012Validator(json.loads(
            (ROOT/"schemas/game-state.schema.json").read_text()))
        for s in (funded(True),step(new(scenario="saas",seed=14),"talk;sell"),
                  step(new(scenario="enterprise",seed=0),"talk;sell"),
                  step(new(),"hire"),step(new(scenario="ecommerce"),"stock 3")):
            validator.validate(s)
            for k in ("deferred","inventory","consent_until","partner_bp"):
                with self.assertRaises(RuleError):
                    validate({**s,k:s[k]+1})
            self.assertFalse(validator.is_valid({**s,"stock":-1}))


class Soak(unittest.TestCase):
    def test_six_sectors(self):
        for sector in SCENARIOS:
            for difficulty in LEVELS:
                for seed in range(5):
                    s = new(scenario=sector,difficulty=difficulty,seed=seed,cash=200000,
                            cofounder="yes",lang="en" if seed%2 else "zh")
                    for week in range(40):
                        plan = "talk;sell"
                        if sector=="ecommerce":
                            plan = "stock 3;talk" + (";sell" if week else "")
                        elif sector=="kitchen":
                            plan = "stock 3;talk;sell"
                        if week%4==2:
                            plan = "support"
                        old = s
                        s = step(s,plan)
                        r = row(s)
                        f = r["ops"]
                        self.assertEqual(s["inventory"],(s["stock"]+s["transit"])*SCENARIOS[sector]["unit"])
                        self.assertEqual(s["clients"]+s["lost"],s["paid"])
                        if sector=="enterprise":
                            self.assertEqual(s["ar"],sum(x["amount"] for x in s["invoices"]))
                        elif sector=="saas":
                            self.assertEqual(s["clients"],len(s["contracts"]))
                            self.assertEqual(s["deferred"],sum(
                                x["price"]-(week+2-x["start"])*(x["price"]//4)
                                for x in s["contracts"] if week+1-x["start"]<3))
                        self.assertEqual(r["profit"],r["revenue"]-sum(r[k] for k in
                            ("fixed","spend","interest","variable","shock"))-f["waste"]-f["loss"])
                        self.assertEqual(s["cash"]-old["cash"],r["profit"]+old["ar"]-s["ar"]
                            +s["deferred"]-old["deferred"]-s["inventory"]+old["inventory"])
                    self.assertEqual(s,validate(s))
                    self.assertIn("W40",panel(s))
                    self.assertIn("W40",card(s))
