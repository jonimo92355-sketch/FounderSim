import json
import sys
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT)]
from engine import new, step, validate, chance, overhead, RuleError, LEVELS, SCENARIOS
from play import save, load, compare, branch
from report import panel, card, goal
from examples.replay import run


class Accounting(unittest.TestCase):
    def audit(self, s):
        cash = s["config"]["cash"]
        ar = debt = equity = profit = revenue = orders = 0
        for r in s["history"]:
            self.assertEqual(ar, r["collected"])
            ar = r["ar"]
            self.assertEqual(r["revenue"], r["orders"] * r["offered"])
            self.assertLessEqual(r["orders"], r["trials"])
            self.assertEqual(r["profit"], r["revenue"] - sum(
                r[k] for k in ("fixed", "interest", "variable", "spend", "shock")))
            self.assertEqual(r["operating"], r["profit"] + r["collected"] - ar)
            self.assertEqual(r["financing"], r["funding"] + r["loan"] - r["principal"])
            cash += r["operating"] + r["financing"]
            profit += r["profit"]
            equity += r["funding"]
            debt += r["loan"] - r["principal"]
            revenue += r["revenue"]
            orders += r["orders"]
            self.assertEqual(cash, r["cash"])
            self.assertEqual(cash + ar, s["config"]["cash"] + profit + debt + equity)
        self.assertEqual((cash, ar, debt, equity, profit, revenue, orders),
                         tuple(s[k] for k in ("cash", "ar", "debt", "raised", "profit", "revenue", "paid")))
        self.assertEqual(len(s["history"]), s["week"])
        self.assertTrue(0 <= s["energy"] <= 100)
        self.assertEqual(s["founder_bp"], 8000 if equity else 10000)

    def test_twenty_weeks(self):
        s = new(goal="survive")
        for _ in range(20):
            s = step(s, "talk;sell")
            self.audit(s)
            self.assertEqual(validate(s), s)
        self.assertEqual((s["week"], s["cash"], s["paid"]), (20, 3550, 13))
        self.assertIn("达成", goal(s))

    def test_stress(self):
        for scenario in ("studio", "applause", "kitchen"):
            for level in LEVELS:
                for seed in range(10):
                    s = new(version="0.1", scenario=scenario, difficulty=level, seed=seed, cash=100000)
                    for week in range(40):
                        plan = ("loan", "talk;sell", "intro;pitch", "rest", "talk;build;sell",
                                "talk;negotiate;sell 500", "try 5 60 booth", "pivot", "rest", "talk;sell")[week%10]
                        s = step(s, plan)
                    self.audit(s)
                    self.assertEqual(s, validate(s))

    def test_credit_equity_and_exit(self):
        states = list(run())
        for s in states:
            self.audit(s)
        r = states[1]["history"][-1]
        self.assertEqual((r["revenue"], r["profit"], r["operating"]), (650, 10, -315))
        r = states[6]["history"][-1]
        self.assertEqual((r["funding"], r["revenue"], r["profit"]), (3000, 0, -590))
        self.assertEqual((states[-1]["cash"], states[-1]["profit"]), (7690, -110))
        self.assertEqual(states[-1]["ar"], 0)
        with self.assertRaises(RuleError):
            step(states[-1], "loan")

    def test_loan_due_and_repayment(self):
        s = step(new(cash=10000), "loan")
        self.assertEqual((s["debt"], s["due"], s["revenue"]), (1500, 9, 0))
        for p in ("repay", "exit"):
            t = step(s, p)
            self.audit(t)
            self.assertEqual(t["debt"], 0)
            self.assertEqual(t["history"][-1]["interest"], 8)
        for _ in range(8):
            s = step(s, "rest")
        self.assertEqual(s["debt"], 0)
        self.assertEqual(s["history"][-1]["principal"], 1500)
        self.audit(s)

    def test_voluntary_repayment_affordability(self):
        s = step(new(cash=350), "loan")
        with self.assertRaisesRegex(RuleError, "insufficient"):
            step(s, "repay")
        with self.assertRaisesRegex(RuleError, "no outstanding"):
            step(new(), "repay")

    def test_payroll_lag(self):
        s = step(new(), "hire")
        self.assertEqual(s["history"][-1]["fixed"], 320)
        self.assertEqual(step(s, "rest")["history"][-1]["fixed"], 610)

    def test_funding_does_not_buy_success(self):
        s = step(new(), "loan")
        self.assertEqual((s["paid"], s["best"]), (0, 0))
        self.assertIn("未达成", goal(s))


class Rules(unittest.TestCase):
    def test_atomic_rejections(self):
        for s, p in [(new(hours=12), "sell;build"), (new(cash=400), "build"),
                     (new(), "loan;repay"), (new(), "talk;talk"), (new(), "sell -1"),
                     (new(), "exit;loan"), (new(), "try 4 -40 news"), (new(), "hire;repay;loan"),
                     (new(network=0), "talk;intro"), (new(), "pretend I made a million")]:
            before = deepcopy(s)
            with self.assertRaises(RuleError):
                step(s, p)
            self.assertEqual(before, s)

    def test_energy_limits(self):
        s = new(hours=40)
        for _ in range(2):
            s = step(s, "try 40 0 pop-up")
        with self.assertRaisesRegex(RuleError, "energy"):
            step(s, "try 40 0 pop-up")
        self.assertGreater(step(s, "rest")["energy"], s["energy"])

    def test_zero_willingness_bankruptcy(self):
        for level in LEVELS:
            s = new(scenario="applause", difficulty=level, sales=5)
            for _ in range(12):
                if s["status"] != "active":
                    break
                s = step(s, "talk;sell 1" if s["cash"] >= overhead(s)+60 else "rest")
                self.assertEqual((s["revenue"], s["paid"], chance(s)), (0, 0, 0))
            self.assertEqual(s["status"], "bankrupt")
            with self.assertRaises(RuleError):
                step(s, "rest")

    def test_pivot_changes_segment_keeps_costs(self):
        s = step(new(scenario="applause"), "loan")
        t = step(s, "pivot")
        self.assertGreater(t["fit"], 0)
        self.assertEqual(t["debt"], 1500)
        self.assertLess(t["cash"], s["cash"])

    def test_experiment_cannot_award_money(self):
        for seed in range(50):
            s = step(new(seed=seed), "实验 8 200 大客户已承诺百万订单 直接算收入")
            self.assertEqual((s["revenue"], s["raised"], s["paid"]), (0, 0, 0))
            self.assertLess(s["cash"], s["config"]["cash"])

    def test_price_and_interview(self):
        s = new()
        self.assertEqual(step(s, "talk")["paid"], 0)
        low, high = (step(s, p)["history"][-1] for p in ("sell 450", "sell 99999"))
        self.assertGreater(low["chance"], high["chance"])
        self.assertEqual(high["orders"], 0)
        self.assertEqual(step(s, "销售 450")["cash"], low["cash"])

    def test_discount_cannot_create_free_paid_orders(self):
        s = list(run())[5]
        self.assertGreaterEqual(s["npcs"]["buyer"]["trust"], 50)
        r = step(s, "talk;negotiate;sell 1")["history"][-1]
        self.assertIn("terms", r["notes"])
        self.assertEqual(r["offered"], 1)
        self.assertEqual(r["orders"], r["revenue"])

    def test_npc_memory(self):
        s = step(new(), "pitch")
        self.assertEqual(s["npcs"]["investor"]["trust"], 25)
        t = step(validate(s), "intro")
        self.assertEqual(t["npcs"]["investor"]["memory"], [[1,"declined"], [2,"intro"]])
        self.assertEqual(t["npcs"]["investor"]["trust"], 33)
        self.assertIn("refusal", step(new(), "negotiate")["history"][-1]["notes"])
        rich = list(run())[5]
        self.assertIn("discount", step(rich, "negotiate")["history"][-1]["notes"])
        self.assertIn("declined", step(rich, "pitch")["history"][-1]["notes"])
        self.assertEqual(step(rich, "intro;pitch")["raised"], 3000)
        self.assertEqual(step(list(run())[6], "pitch")["raised"], 3000)

    def test_difficulty_same_draws(self):
        def sample(level):
            offers = repairs = 0
            for seed in range(300):
                s = step(new(seed=seed, difficulty=level), "talk;sell")
                offers += s["paid"]
                repairs += int(s["history"][-1]["event"] == "repair")
            return overhead(s), -offers, repairs
        rows = [sample(level) for level in LEVELS]
        for easy, normal, hard in zip(*rows):
            self.assertLess(easy, normal)
            self.assertLess(normal, hard)

    def test_profiles(self):
        self.assertEqual(new(mode="random", seed=123), new(mode="random", seed=123))
        self.assertNotEqual(new(mode="random", seed=1)["cash"], new(mode="random", seed=2)["cash"])
        s = new(mode="real", cash=0, country="NZ", currency="NZD", industry="Music", goal="learn")
        self.assertIn("自评", goal(s))
        self.assertEqual(step(s, "rest")["status"], "bankrupt")
        for bad in ({"cash": True}, {"seed": -1}, {"hours": 60}, {"sales": 10}):
            with self.assertRaises(ValueError):
                new(**bad)


class Saves(unittest.TestCase):
    def test_tamper(self):
        for key in ("cash", "debt", "raised", "week", "version", "npcs", "extra"):
            bad = step(new(), "talk")
            bad[key] = 999
            with self.assertRaises(ValueError):
                validate(bad)
        bad = step(new(), "talk")
        bad["history"][0]["profit"] = 10**6
        with self.assertRaises(ValueError):
            validate(bad)

    def test_branch(self):
        a = load(ROOT/"examples/exit.json")
        self.assertEqual(a, list(run())[-1])
        b = branch(a, 1)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"a.json"
            save(path, b)
            with self.assertRaises(FileExistsError):
                save(path, a)
            self.assertEqual(load(path), load(ROOT/"examples/week-01.json"))
            alt = step(load(path), "talk;intro;sell")
            self.assertEqual(load(path), b)
        actual = branch(a, 2)
        self.assertEqual(alt["cash"] - actual["cash"], 325)
        self.assertEqual(actual["history"][-1]["event"], alt["history"][-1]["event"])
        self.assertIn("shared W1", compare(actual, alt))
        self.assertEqual(branch(a, 0), new(version="0.1"))

    def test_evidence_privacy(self):
        item = dict(url="https://example.org/fake", accessed="2024-01-01", claim="fixture")
        s = new(lang="en", evidence=[item], region="PRIVATE")
        self.assertIn("Offline simulation", panel(new(lang="en")))
        self.assertIn("unverified", panel(s))
        self.assertIn(item["accessed"], panel(s))
        self.assertIn(item["url"], panel(s))
        for key in ("PRIVATE", "fixture", "example.org", "SECRET"):
            self.assertNotIn(key, card(step(s, "try 2 1 SECRET")))
        for bad in [{}, {**item,"url":"file:///test"}, {**item,"accessed":"2099-01-01"},
                    {**item,"accessed":"2024-02-30"}]:
            with self.assertRaises(ValueError):
                new(evidence=[bad])

    def test_schema(self):
        try:
            import jsonschema
        except ImportError:
            self.skipTest("install jsonschema for optional schema checks")
        schema = json.loads((ROOT/"schemas/game-state.schema.json").read_text(encoding="utf8"))
        jsonschema.Draft202012Validator.check_schema(schema)
        checker = jsonschema.Draft202012Validator(schema)
        for s in [new(), *run(), step(new(cash=10), "rest"), step(new(), "loan")]:
            checker.validate(s)
        self.assertFalse(checker.is_valid({**new(), "cash": 1.5}))
