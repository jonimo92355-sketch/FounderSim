"""Check archived evaluation coverage and replay the observed drafts, no inference."""
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "evaluations"),str(ROOT / "scripts")]
from run import fixture, probes
from score import FIELDS, RESULTS, summarize
from integrity import fact, guarded, revision
from engine import RuleError


class ArchivedTrials(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = [json.loads(line) for line in RESULTS.read_text(encoding="utf8").splitlines()]

    def test_scope_and_score(self):
        counts, scores = summarize(self.rows)
        self.assertEqual(len(counts),16)
        for model in ("qwen","smol"):
            for lang in ("en","zh"):
                for mode in ("before","skill","prompt","chain"):
                    self.assertEqual(counts[model,mode,lang],20 if mode=="chain" else 30)
        for mode, correct in (("before",54),("skill",66),("prompt",59)):
            self.assertEqual(sum(n for k,n in scores.items() if k[1]==mode and k[-1]=="pass"),correct)

    def test_no_altered_claim_is_credited(self):
        state = fixture()
        token = revision(state)
        truth = {p[0]:p[1] for p in probes(state)}
        mismatches = 0
        for row in self.rows:
            if row["mode"]!="skill":
                continue
            field = FIELDS[row["case"]]
            receipt = fact(state,field,row["raw"])
            self.assertTrue(fact(state,field,truth[row["case"]])["match"])
            self.assertEqual(receipt["match"],row["passed"])
            mismatches += int(not receipt["match"])
            with self.assertRaises(RuleError):
                guarded(state,token,row["raw"])
        self.assertEqual(mismatches,54)
        self.assertEqual(revision(state),token)

    def test_traceability(self):
        # Retain the tested text hashes in the archive. Future wording changes
        # must be disclosed by score.py instead of rewriting old evidence.
        self.assertEqual({r["runtime"] for r in self.rows},{"0.3.9"})
        for mode in ("before","skill","prompt","chain"):
            self.assertEqual(len({r["system_sha256"] for r in self.rows if r["mode"]==mode}),1)
        for name, size in (("dialogue",16),("retention",8)):
            rows = [json.loads(line) for line in (RESULTS.parent/(name+".jsonl")).read_text(encoding="utf8").splitlines()]
            self.assertEqual(len(rows),size)
            self.assertEqual({r["model"] for r in rows},{"smol","qwen"})
            self.assertEqual({r["lang"] for r in rows},{"en","zh"})
