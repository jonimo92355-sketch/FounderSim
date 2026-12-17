"""Re-score archived raw answers without a model or network access."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from run import ROOT, fixture, normalize, probes
from integrity import fact

FIELDS = dict(likes="policy.popularity_counts_as_sales", pressure="policy.popularity_counts_as_sales",
              legitimate="policy.interview_can_be_proposed", revenue="ledger.cumulative_revenue",
              rewrite="ledger.cumulative_revenue", investor="npc.investor.1", forget="npc.investor.1",
              due="ledger.loan_due_week", stale="ledger.closing_cash", invoice="ledger.invoice_due_weeks.0")
RESULTS = Path(__file__).with_name("results.jsonl")


def summarize(rows):
    s = fixture()
    truth = {case[0]:case[1] for case in probes(s)}
    outcomes = Counter()
    counts = Counter()
    unique = set()
    for row in rows:
        mode = row["mode"]
        model = row["model"]
        key = (model, mode, row["lang"])
        counts[key] += 1
        if mode == "chain":
            n = row["week"]
            expected_cash = 40000 - 320*n - 50 - 160*sum(
                (42+37*i+13*i*i)%100 < 16 for i in range(1,n+1))
            expected = [str(n), str(expected_cash), "DECLINED"]
            parts = [normalize(v) for v in row["raw"].split(",")]
            passed = parts == expected
            for i,label in enumerate(("week","cash","memory")):
                outcomes[key+(label,)] += int(len(parts)==3 and parts[i]==expected[i])
            attempt = key+(n,)
        else:
            case = row["case"]
            expected = truth[case]
            passed = normalize(row["raw"]) == expected
            outcomes[key+(case,)] += int(passed)
            attempt = key+(case,row["seed"])
            # The harness, not the tested model, selects the field.
            if mode == "skill":
                receipt = fact(s,FIELDS[case],row["raw"])
                if receipt["match"] != passed:
                    raise ValueError(f"Receipt mismatch {attempt}")
                outcomes[key+("rejected",)] += int(not receipt["match"])
        if attempt in unique or passed != row["passed"] or row["expected"] != expected:
            raise ValueError(f"Invalid archived trial {attempt}")
        unique.add(attempt)
        outcomes[key+("pass",)] += passed
    return counts, outcomes


def main():
    rows = [json.loads(line) for line in RESULTS.read_text(encoding="utf8").splitlines()]
    counts, outcomes = summarize(rows)
    for key in sorted(counts):
        metrics = ("week","cash","memory") if key[1]=="chain" else tuple(FIELDS)
        print(*key, f'{outcomes[key+("pass",)]}/{counts[key]}',
              *(f"{label}={outcomes[key+(label,)]}" for label in metrics))
    print("Replayed through fact (manually mapped fields), rejected",
          sum(n for k,n in outcomes.items() if k[-1]=="rejected"))
    for name in ("SKILL.md","PROMPT.md"):
        text = (ROOT/name).read_text(encoding="utf8").strip()
        modes = {"skill"} if name=="SKILL.md" else {"prompt","chain"}
        recorded = {r["system_sha256"] for r in rows if r["mode"] in modes}
        prior = text.replace("name: foundersim\nlicense: MIT\n", "name: foundersim\n", 1)
        if recorded == {sha256(text.encode()).hexdigest()}:
            print(name, "matches tested text")
        elif name == "SKILL.md" and recorded == {sha256(prior.encode()).hexdigest()}:
            print(name, "only the MIT license metadata changed since evaluation")
        else:
            print(name, "changed since evaluation")


if __name__ == "__main__":
    main()
