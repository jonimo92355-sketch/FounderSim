# The profitable week that lost 315 in cash
# 赚了 10 元，现金却少了 315 元

**v0.1 legacy replay · 旧规则存档，使用原版结算**

**Offline simulation · 离线模拟** · Studio · CNY · normal · seed 42 · W0 cash 4,800

A studio owner hates no-shows. You have 32 hours a week. Do you build a booking tool before someone pays? The first prototype gets three rejections. On the second visit the owner asks for credit. The supplier refuses a discount and a repair bill lands.

店主最怕顾客爽约。第一周，你边访谈边做原型，报了三次价，零成交。第二周，客户愿意谈账期，供应商不肯降价，偏偏又有一笔维修费。还要接这单吗？

| W | Plan 行动 | Revenue 收入 | Profit 利润 | Operating 经营现金流 | Financing 筹资现金流 | AR 应收 | Cash 现金 |
|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | talk;build;sell | 0 | −560 | −560 | 0 | 0 | 4,240 |
| 2 | talk;intro;negotiate;sell | 650 | +10 | −315 | 0 | 325 | 3,925 |
| 3 | talk;sell;pitch | 0 | −430 | −105 | 0 | 0 | 3,820 |
| 4 | talk;sell | 650 | +170 | +170 | 0 | 0 | 3,990 |
| 5 | talk;sell | 650 | +170 | +170 | 0 | 0 | 4,160 |
| 6 | talk;sell | 1,300 | +720 | +70 | 0 | 650 | 4,230 |
| 7 | intro;pitch;talk;sell | 0 | −590 | +60 | +3,000 | 0 | 7,290 |
| 8 | talk;sell | 1,300 | +720 | +70 | 0 | 650 | 7,360 |
| 9 | exit | 0 | −320 | +330 | 0 | 0 | 7,690 |

## Three decisions · 三个决定

**W2 — take credit terms?** One delivery at 650 less overhead 320, actions 60, fulfillment 100 and repairs 160 leaves 10. The buyer pays 325 now. The other 325 arrives in W3. Profit − increase in receivables = 10 − 325 = −315.

**W3 → W7 — pitch again?** The first approach fails with one historical order. By W7 there are five and another introduction restores investor confidence. You sell 20% for 3,000. No orders land that week. Collections of 650 cover a loss of 590, leaving 60 in operating cash. How much ownership would you have retained by waiting?

**W9 — walk away?** The player closes voluntarily to measure what the trial generated. Collect 650 and pay 320. Company cash is 7,690 = 4,800 + 3,000 − 110. Seven paid orders and a three-week streak coexist with a cumulative loss. The balance belongs to the company.

第二周交付 650，扣去固定 320、行动 60、履约 100、维修 160，利润只剩 10。应收占用 325，现金净流出 315。第三周融资被拒，第七周凭五笔历史订单和再次引荐才换来 3,000，代价是 20% 股权。那周零成交，经营现金流为正靠的是收回 650。第九周主动结束试验，期末公司现金 7,690，累计亏损 110。曾有三周连续健康盈利，仍值得追问盈利能否持续。

## Replay or change W2 · 复现与分支

From the project root, use unused filenames. The published checkpoints stay untouched. 在项目根目录执行，两个新存档互不覆盖。

```sh
python3 examples/replay.py
python3 scripts/play.py fork examples/exit.json saves/terms.json --week 2
python3 scripts/play.py fork examples/week-01.json saves/cash.json
python3 scripts/play.py step saves/cash.json 'talk;intro;sell'
python3 scripts/play.py compare saves/terms.json saves/cash.json
python3 scripts/play.py play saves/cash.json
```

The cash offer also wins **one** order on this seed. W2 cash is 4,250, up 325, with zero AR and the same profit. Given the same W3 actions both close W3 with 3,820. Negotiating also changed the odds and supplier relationship. One seed cannot establish that credit is always a mistake.

同种子取消谈判，第二周仍成交一单，现金变成 4,250，应收归零，利润不变。第三周执行相同计划后，两条线现金都为 3,820。账期改变了资金到达时间，谈判还改变了成交概率和供应商关系。这个案例不能证明拒绝账期总是更好。

> **FounderSim / W9** · 主动退出 · 7 单 · 收入 4,550 · 累计利润 −110 · 公司现金 7,690 · 无债务 · 持股 80% · 精力 98
> 我的下一局想试试，若不卖掉 20% 的股份，仅靠回款能撑多久？
> *How long could I last without selling 20% of the company?*
> **Fail here before you fail out there.**
