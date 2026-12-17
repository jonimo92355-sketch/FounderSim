"""Rebuild the published case in memory. No save is modified."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from engine import new, step
from report import card

PLANS = ["talk;build;sell", "talk;intro;negotiate;sell", "talk;sell;pitch",
         "talk;sell", "talk;sell", "talk;sell", "intro;pitch;talk;sell",
         "talk;sell", "exit"]


def run():
    s = new(version="0.1")
    for plan in PLANS:
        s = step(s, plan)
        yield s


if __name__ == "__main__":
    for state in run():
        r = state["history"][-1]
        print(state["week"], r["plan"], r["revenue"], r["profit"], r["operating"],
              r["financing"], state["cash"], sep=" | ")
    print(card(state))
