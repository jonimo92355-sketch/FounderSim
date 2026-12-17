# Contributing · 参与贡献

Reproduce a business decision someone actually struggles with. A small scenario, a clearer refusal, a better explanation of cash flow or a bilingual playtest is useful. Describe the decision, what was visible at the time, the expected behavior and a reproducible seed. Use fictionalized numbers and no personal data.

请从一个具体决策出发，附场景、语言、难度、种子、逐周行动、预期与实际表现。欢迎贡献反例、场景、教学改进和双语试玩反馈。不要提交真实存档、姓名、聊天记录或商业机密。

## Model checks

Keep synthetic test data separate from any real game. Review [model results and reproduction](docs/MODELS.md) before updating a benchmark. Preserve raw failures. Never include credentials, model weights or private game files. The optional model runner has separate dependencies.

## Local check

From the root, with Python 3.10+ run

```sh
python3 -m unittest discover -s tests -v
python3 examples/replay.py
python3 scripts/play.py check examples/exit.json
```

For full Draft 2020-12 checks install `jsonschema>=4.18,<5` in a development environment. Only that test skips if unavailable. The game itself uses the standard library.

- Start a small branch. Include a failing example, the fix, both interface languages and updated tests. Use a single writer per save.
- For scenarios use the six current JSON files as field conventions. Provide bilingual title and brief, fictional cash, weekly overhead, price, unit cost and willingness. Extend the schema enum, guides and test matrix. Do not imply empirical calibration.
- When rules change, preserve old replay behavior or version the save format with migration notes. Never edit a fixture just to get a passing test. Reconcile every affected cash bridge.
- Keep Skill context small. Put details in one reference. Test whether a player can propose a non-menu action and receive a fair refusal.
- Research claims need publisher, date, URL and scope. Prompt and model evaluations need host, model version, run date and redacted evidence. Label missing coverage.
- Before publication the project owner must approve terms and distribution. Do not submit external contributions under assumed licensing.

改结算逻辑要同步存档版本、复算测试和教学示例。提交前请说明有无联网、模型实测范围和已知局限。发现隐私或安全问题时，先私下告知项目维护者，公开材料只用脱敏复现。
