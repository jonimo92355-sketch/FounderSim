# FounderSim

**Fail here before you fail out there.**

[简体中文](README.zh-CN.md) · [Play in chat](PROMPT.md) · [Replay a complete run](examples/CASE.md) · [Contribute](CONTRIBUTING.md) · [MIT License](LICENSE)

A studio owner loves your idea. Nobody pays in week one. In week two you finally deliver a 650 order, earn 10 in profit and **lose 315 in cash**. Would you offer credit again?

Rehearse pricing, customer interviews, hiring and walking away before risking real savings. Describe your own plan in chat, watch buyers and investors remember previous meetings, then replay the week with one decision changed. No separate client, account or subscription required by FounderSim.

## Who renews in week five?

Your first subscriber prepays 720. Only 180 is earned this week. In W5, do you spend 40 on support or keep your time free? [Replay both decisions](examples/RENEWAL.md).

```sh
python3 scripts/play.py play saves/saas.json --lang en --scenario saas --seed 14
```

Enter `talk;sell`, then `rest` for each of the next three weeks. Enter `fork retention` and try `support` on the new branch. A renewal is never guaranteed.

## Start in a minute

| How you want to play | First step |
|---|---|
| Any chat model | Paste the full [standalone prompt](PROMPT.md). Say “Play in English. I want to test whether studios will pay before I build.” Text arithmetic and replay are approximate. |
| Agent Skills host | Put the unpacked skill folder named `foundersim` in your host's skill directory. For a source checkout, copy the project contents into that lowercase folder. Enable it per host instructions. Ask “Use FounderSim to simulate a lunch business with 6,200.” Local Python and file access enable deterministic play. |
| Local terminal | From the unpacked project root, use Python 3.10+ with no runtime packages. Run the command below once. |

```sh
python3 scripts/play.py play saves/first.json --lang en
```

At the prompt, enter one line per week. The first two reproduce the case above. Enter `help` to see costs or `quit` to stop. Every accepted plan saves automatically. Resume with `python3 scripts/play.py play saves/first.json` without setup flags.

```text
talk;build;sell
talk;intro;negotiate;sell
fork higher
try 4 50 Demo at the studio owners' meetup;sell 750
card
quit
```

The fork switches to a separate save. Compare the files with `python3 scripts/play.py compare saves/first.json saves/higher.json`. For a matched two-week comparison, follow the [worked example](examples/CASE.md). The share card omits personal labels and action text. Review financial amounts before sharing it yourself.

## Which risk do you want to test?

| Scenario | Starting cash | Weekly overhead | First question |
|---|---:|---:|---|
| studio | 4,800 | 320 | Can you collect enough cash while building? |
| kitchen | 6,200 | 480 | Try `stock 3;talk;sell`. Unsold batches expire. |
| saas | 5,500 | 360 | Can you retain subscribers every four weeks? |
| ecommerce | 5,200 | 250 | Try `stock 3;talk`. Orders arrive next week. Can you finance stock? |
| enterprise | 7,600 | 490 | Can you wait four or eight weeks to collect? |
| applause | 1,600 | 300 | Can you leave a popular free product before the money runs out? |

Choose real-life constraints, a fictional profile or a seeded random start. Try to survive 20 weeks, get your first paying order, reach three consecutive profitable weeks with nonnegative operating cash flow and orders, or judge a personal goal. Pivot, negotiate, exit or start again. No forced ending at week 20.

```sh
python3 scripts/play.py play saves/lunch.json --lang en --mode real --country CA --region Toronto --currency CAD --industry Catering --scenario kitchen --cash 6200 --hours 24 --difficulty hard --goal survive
python3 scripts/play.py play saves/luck.json --lang en --mode random --seed 73
```

Opt into a 70/30 founding team with `--cofounder yes`. Your partner helps build until conflict blocks expansion. Try `align` to rebuild trust. Use `coach` to retain staff. Rivals reassess tactics every four weeks. An equity investor gets approval rights over hiring, borrowing and pivots. Call `board` before a reserved action.

Read the [industry ledgers](references/sectors.md) and [governance rules](references/npcs.md). Existing v0.1 saves replay on their original rules. Start a new filename for v0.2.

See [all actions and settings](references/decisions.md), [cash rules](references/economy.md), [NPC interests](references/npcs.md) and [market evidence](references/market.md). Natural language interpretation belongs to the chat host. In the terminal use `try HOURS COST TEXT` to test a new channel. Unsupported ideas can be explored as hypotheses, with no automatic payoff.

## Boundaries and privacy

Synthetic educational scenarios, no prediction or professional advice. Geography, currency and custom industry labels do not reprice scenarios. The engine runs offline and performs no telemetry. Optional imported citations are context only. The chat provider may receive whatever you paste. Use approximate figures. Save files contain plans and source notes in plain text. Keep them private and use one writer per save.

## What if the narrator gets it wrong?

Use the Python ledger for decisions you want to replay. Two local models made mistakes under pressure, including counting a loan as revenue. A pure chat session can lose track of balances and people. Check [the measured results](docs/MODELS.md) for exact scope. End-to-end integration with third-party hosts remains unverified.

Enter `audit` during play to see the ledger and investor decisions. From the project root, the following checks also leave the week unchanged.

```sh
python3 scripts/play.py audit saves/first.json
python3 scripts/play.py fact saves/first.json ledger.cumulative_revenue
python3 scripts/play.py recall saves/first.json investor --event declined
python3 scripts/play.py brief saves/first.json
```

For host integrations, keep the save outside model control and display the verified receipt directly. Read [the host guide](references/reliability.md) for stale-state protection and limitations.

[Test results](docs/QA.md) · [Release guide](docs/RELEASE.md) · [Launch copy](docs/LAUNCH.md)

## License

FounderSim is released under the [MIT License](LICENSE). You can use, modify and redistribute it, including commercially. Keep the copyright and permission notices with copies or substantial portions of the software. Third-party model weights are distributed separately under their own terms.
