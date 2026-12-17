# FounderSim · AI startup simulator

[中文直接试玩](README.zh-CN.md) · [Full game](#start-in-a-minute) · [Contribute](CONTRIBUTING.md) · [MIT](LICENSE)

## 🦊 Would you give your first customer a week to pay?

**30-second demo · Tap a choice to play · No login or download**

You built a booking tool. Three pitches, zero sales. You have **¥4,240** left.

> 🦊 “I can do ¥650. Half today, the rest next week. Deal?”

<details>
<summary><strong>🟨 A　Take half now, half next week</strong></summary>

**First sale! You earned ¥10 and lost ¥315 in cash.**

A surprise repair costs ¥160. Add ¥320 in overhead, ¥60 in sales costs and ¥100 for delivery. You spent ¥640, collected ¥325 and are still owed ¥325.

**End of week 2 · Cash ¥3,925 · Energy 80/100**

Pick your plan for next week.

<details>
<summary><strong>🤝 Offer the next buyer a discount and split payments</strong></summary>

**A second sale!** The first buyer pays the remaining ¥325. You collect ¥276 on a new ¥552 order and spend ¥480. Cash rises ¥121. Profit is ¥72.

**End of week 3 · Cash ¥4,046 · Receivables ¥276 · Energy 74/100**

If the first buyer had paid a week late, you'd have only ¥3,721. Try B with the same discount and see how the timing changes.

</details>

<details>
<summary><strong>🎤 Keep your price and pitch an investor</strong></summary>

**The investor passes.** You have one past order and no new sales. The buyer pays the remaining ¥325. Expenses total ¥430. You lose ¥430, but cash falls just ¥105.

**End of week 3 · Cash ¥3,820 · Receivables ¥0 · Energy 72/100**

You can spend the cash you collected. You already counted the sale last week. [See what changed the investor’s mind in week seven](examples/CASE.md).

</details>

</details>

<details>
<summary><strong>🟩 B　Ask for full payment and risk losing the sale</strong></summary>

**The buyer hesitates, then pays in full.**

You collect ¥650. A ¥160 repair, ¥320 in overhead, ¥60 in sales costs and ¥100 for delivery add up to ¥640. Profit and cash both rise ¥10.

**End of week 2 · Cash ¥4,250 · Energy 86/100**

Pick your plan for next week.

<details>
<summary><strong>🤝 Offer the next buyer a discount and split payments</strong></summary>

**A second sale!** You collect ¥276 on a new ¥552 order and spend ¥480. You earn ¥72, yet cash falls ¥204.

**End of week 3 · Cash ¥4,046 · Receivables ¥276 · Energy 80/100**

Try the same discount after A. Cash rises ¥121 there. Both routes end with the same amount in the bank because the first payment came in at different times.

</details>

<details>
<summary><strong>🎤 Keep your price and pitch an investor</strong></summary>

**Two rejections.** No new orders, no investment and no outstanding invoices to collect. You spend ¥430. Profit and cash both fall ¥430.

**End of week 3 · Cash ¥3,820 · Receivables ¥0 · Energy 78/100**

Would you test a new price or interview more buyers next week?

</details>

</details>

Try another choice to replay. These fixed branches from the [nine-week simulation](examples/CASE.md) don't save progress. Another buyer might walk away.

**Have a different plan?** Start a new game with the [chat prompt](PROMPT.md) or use the [local engine](#start-in-a-minute) for custom actions, saves and reliable accounting.

Try pricing, hiring and product decisions in six fictional startup scenarios. Propose your own plan, rewind a week and compare the consequences.

**Fail here before you fail out there.**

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

At the prompt, enter one line per week. The first two follow the actions in route A. Enter `help` to see costs or `quit` to stop. Every accepted plan saves automatically. Resume with `python3 scripts/play.py play saves/first.json` without setup flags.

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
