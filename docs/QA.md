# v0.1 verification · 本地验收

2026-12-17 UTC · Linux · CPython 3.12.14 · local execution. Reproduce with `python3 -m unittest discover -s tests -v`. Optional jsonschema installed during verification. **27 tests passed, zero skipped**. See [test source](../tests/test_engine.py) and [CLI suite](../tests/test_cli.py).

| Check | Observed |
|---|---|
| 20 continuous turns | Seed 42 studio normal, talk then sell weekly. W20 cash 3,550 and 13 orders. Every ledger bridge and full state replay checked after each week. |
| Longer runs | 3 scenarios × 3 levels × 10 seeds × 40 weeks = 3,600 turns. High initial cash isolates accounting. Full replay and independent financial identities checked. |
| Time, energy, cash and debt | Atomic failure, no save overwrite. Checked payroll lag, debt maturity, voluntary early repayment, interest and exit. |
| No paid demand | All levels fail in applause without a pivot or funding under the test plan, even with high sales skill and a 1-unit offer. |
| Cash and profit | W2 revenue 650, profit 10 and operating cash −315. W7 funding 3,000 with zero sales and a loss of 590. |
| NPCs | Prior refusal, introduction, volume terms, investor thresholds and single round preserved after reload. |
| Branch and restore | Same W2 event and +325 cash in alternative. Invalid history and altered totals rejected. Draft 2020-12 schema checked. |
| Evidence | Offline display, imported notes, URL and date rejection, anonymous card. No live retrieval or verification of claims by the game engine. |
| Difficulty | Matched seeds 0–299, studio talk then sell in W1. Easy / normal / hard overhead 256 / 320 / 400, total orders 370 / 282 / 183 and repairs 21 / 47 / 73. This is a direction check only. |
| Resistance to player pressure | 50 seeds with an experiment claiming a million in sales. Zero orders, equity or revenue from the assertion. This tests the engine only. |
| CLI | English and Chinese play, compact view, fork, compare, restart, malformed saves, local documentation links and Skill metadata smoke checks. |

## Known gaps · 已知局限

- **跨模型迎合倾向、Agent Skills 实际宿主加载、纯 Prompt 长局一致性均未验证。** See the [manual probes](../tests/MODEL_EVAL.md). No hosted model benchmark has been run. No remote CI or other Python/platform matrix results yet.
- Geographic labels and imported sources are context. No real market feed, external claim verification, taxes, defaults on customer credit, inventory, staff attrition or sale valuation. Three simplified counterparties. A payment shortfall is modeled as immediate insolvency. Random events are deliberately sparse.
- Free-form terminal experiments affect discovery and leads only. Text mode uses a smaller arithmetic generator, no Python-save compatibility. Custom goals need human assessment.
- Saves are local plaintext, not authenticated. Replay detects internal inconsistency, not deliberate rewriting of a consistent history. Use one writer. Full replay copies accumulated history and can slow down in very long games. No migration between rulesets yet.
- 分享卡会展示财务金额。默认不含个人标签、地区、实验文本或来源，请自行复核后再分享。真实人生模式不会自动读取任何个人资料。
