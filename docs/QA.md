# FounderSim verification · 本地验收

2026-12-17 UTC · Linux · CPython 3.12.14 · local execution. Reproduce with `python3 -m unittest discover -s tests -v`. Optional jsonschema installed during verification. **64 tests passed, zero skipped**. See [test source](../tests/test_engine.py) and [CLI suite](../tests/test_cli.py).

## Integrity checks · 状态交接

[13 regression tests](../tests/test_integrity.py) check early investor refusal after W40, event pagination, divergent forks, strict save parsing, hostile player text, ledger disputes and a complete W100 restore from a serialized SaaS game. A three-process write race commits one turn. Interrupted locks, invalid plans, stale revisions and duplicate fields fail closed. Three additional archive checks validate coverage, rescore raw responses and reject untrusted answers as plans. These checks are separate from language model performance. See [measured results](MODELS.md).

## Sector and NPC checks · 行业与角色验证

[Sector and people tests](../tests/test_operations.py) use real plans and seeded states. New 40-week suite covers 6 scenarios × 3 difficulties × 5 seeds = 3,600 turns. Together with the original v0.1 stress suite this exercises 7,200 simulated weeks. Starting capital is deliberately high in these accounting tests.

- SaaS seed 14. W5 retained vs lost subscriber produces cash 4,705 vs 4,060. Verified rounding, refunds, forks, renewal count, unearned balances and active accounts.
- Kitchen seed 42. Three batches, two sold, 330 waste and −490 profit. E-commerce seed 0. Five units ordered for 1,050, one shipped after delivery, inventory 840 and exit proceeds 420.
- Enterprise seed 0. A 1,800 invoice due W5 slips to W7 without follow-up. Checked W+8 terms, payment exactly once, discount on liquidation and actual-customer-payment goal.
- Staff. In the loss-making test a W1 hire quits after W7 payroll. Coaching prevents the departure on the matched branch.
- Co-founder and investor. Conflict blocks reserved actions. After dilution, equity reconciles at 56/24/20. Tested approval, veto, single use, expiry and voluntary exit.
- Four rival tactics from a common seed. Checked the price response and maintenance of retained relationships. Schema and deterministic replay cover both save versions.
- 新版按周核对资产、客户数与持股。主动结束合同与客户自然流失分开记录。以上结果只描述模拟器行为，不代表实际行业概率。

## Baseline and compatibility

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

- 已实测两个本地模型。在线商用模型、真实宿主加载、工具选择与任意自由对话均未验证。 See the [extended manual probes](../tests/MODEL_EVAL.md). No remote CI or other Python/platform matrix results yet.
- Geographic labels and imported sources are context. No real market feed, external claim verification, taxes, permanent customer defaults or sale valuation. Fixed unit costs, a single product, one delay per invoice, cohort-free non-SaaS attrition and simplified employment and voting rules. A payment shortfall is modeled as immediate insolvency. Random events are deliberately sparse.
- Free-form terminal experiments affect discovery and leads only. Text mode uses a smaller arithmetic generator, no Python-save compatibility. Custom goals need human assessment.
- Saves are local plaintext, not authenticated. Replay detects internal inconsistency, not deliberate rewriting of a consistent history. Use one writer. The guarded CLI detects stale updates from cooperating processes. A revision cannot authenticate a file or prevent an authorized shell from editing it. Replay reuses private append-only history lists and rebuilds every turn. Very long saves still take more time and disk space. v0.1 saves stay on their original rules, with no in-place upgrade.
- 分享卡会展示财务金额。默认不含个人标签、地区、实验文本或来源，请自行复核后再分享。真实人生模式不会自动读取任何个人资料。
