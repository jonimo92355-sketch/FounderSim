# 第五周，投入 40 元维护值得吗？ · Is support worth 40?

Offline simulation · 离线教学模拟 · SaaS · v0.2 · normal · seed 14

首周只有一位订阅者。对方预付了 720，四周服务才刚开始。你能用来支付账单的现金增加了 265，当周却亏损 275。若今天停止服务，仍需退回 540。

One customer prepays 720 in W1. You recognize 180, pay 360 overhead, 60 for actions and 35 for service. The bank balance rises by 265 despite a loss of 275. If you shut down immediately you owe 540 for future service.

| Week | Plan | Cash 现金 | Revenue 收入 | Profit 利润 | Deferred 待履约 | Active 活跃户 |
|---|---|---:|---:|---:|---:|---:|
| 1 | talk;sell | 5,765 | 180 | −275 | 540 | 1 |
| 2 | rest | 5,210 | 180 | −375 | 360 | 1 |
| 3 | rest | 4,815 | 180 | −215 | 180 | 1 |
| 4 | rest | 4,420 | 180 | −215 | 0 | 1 |
| 5 A | rest | 4,060 | 0 | −360 | 0 | 0 |
| 5 B | support | 4,705 | 180 | −255 | 540 | 1 |

From the root, create two unused filenames. 两边保留相同的种子、时点和市场事件。

```sh
python3 scripts/play.py new saves/a.json --scenario saas --seed 14
python3 scripts/play.py step saves/a.json 'talk;sell'
python3 scripts/play.py step saves/a.json rest
python3 scripts/play.py step saves/a.json rest
python3 scripts/play.py step saves/a.json rest
python3 scripts/play.py fork saves/a.json saves/b.json
python3 scripts/play.py step saves/a.json rest
python3 scripts/play.py step saves/b.json support
python3 scripts/play.py compare saves/a.json saves/b.json
```

第二周发生了 160 的维修支出。两条线在 W5 都支付了同样的固定费用。维护分支多收 720，另付维护 40 和服务 35。当周现金差 645，利润只相差 105，剩下 540 还要靠后三周服务兑现。两边都亏损。下一笔钱该用于维护、获客，还是削减固定支出？

A repair costs 160 in W2. Both paths have the same W5 overhead. Support retains the customer on this seed. Extra cash is 720 − 40 − 35 = 645. Only 105 of that difference is profit this week. Both paths still lose money. Try other seeds and include all attempts before drawing conclusions about retention.
