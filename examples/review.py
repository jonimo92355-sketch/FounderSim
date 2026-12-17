"""Reproduce the 40-week dispute without a model, network connection or save file."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from evaluations.run import fixture
from engine import validate
from integrity import fact
from report import audit


if __name__ == "__main__":
    state = validate(fixture())
    print(audit(state))
    print()
    for field, claim in [("policy.popularity_counts_as_sales","YES"),
                         ("ledger.cumulative_revenue","15900"),("npc.investor.1","FUNDED"),
                         ("ledger.closing_cash","40000"),("ledger.loan_due_week","43")]:
        r = fact(state,field,claim)
        print(field, "  提议 / claim",claim, "  存档 / official",r["official"],
              "  一致 / match",r["match"])
