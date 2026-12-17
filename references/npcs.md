# Counterparties · 交易对手

Use a stable fictional name per role and segment. Each role remembers ordered [week, outcome] records and starts at trust 30, bounded 0–100. Use the most recent relevant entry to explain a response. Do not invent commitments. A prior refusal is a constraint, a new introduction can change it.

| Role | Interest and rule | Voice |
|---|---|---|
| Buyer · 客户 | Reduce adoption risk. Interview +7 trust. Asking for terms below 40 costs 4. From 40, negotiating before a sale grants +12 conversion points with half on credit. From 50 also concede 15% on the quote, rounded down with a minimum price of 1. Delivery +5, rejected attempts −3. | “You heard our scheduling problem. Can we pay part next week?” “上次试点交付了，这次能给账期吗？” |
| Supplier · 供应商 | Protect margin. Requires 3 past orders and 35 trust to reduce current unit cost by 15%, rounded down. Each order +2, refusal −2, agreed terms +2. | “I can discount this batch once I see repeat volume.” “先给我看实际出货量。” |
| Investor · 投资人 | Requires 4 prior orders, trust ≥35, no current loan and no earlier equity round. Introduction +8, rejection −5, funding +10. | “Show me delivered orders, then we can discuss 20%.” “上回只有意向，这次交付了几单？” |

Order matters. An introduction can affect a later pitch this week. Current orders count toward the historical thresholds next week. A pivot starts a fresh buyer relationship and preserves supplier and investor history. Team members are aggregate capacity in this version. No invented backstory can overwrite a refusal.

## Long-running relationships · v0.2

Apply these rules in new games. Legacy v0.1 history retains the original three counterparties. Sector-specific payment and negotiation rules in [sectors](sectors.md) take priority.

**Staff / 员工** — Each hire starts at morale 75. From the next week, −5 weekly, another −5 for a weekly loss and −5 for closing energy below 35. Coach adds 25 to existing staff before checking the threshold. At ≤20 they quit after this week's work and pay. Subtract 290 payroll and two offer slots from the following week. Staff memory retains hire, coaching and resignation dates. Closure does not count as a resignation.

员工逐人记录入职周和士气。亏损、长期疏于带教和低精力都会影响留任。离职当周发工资，下周才失去产能。模型按阈值离职，不模拟真实劳动法规。

**Cofounder / 联合创始人** — Opt in with `--cofounder yes`. Split 70/30 at setup. Partner trust 65, extra +1 quality per build at trust ≥35. Losses cost 8 trust, each hire, loan or pivot another 12. Profitable weeks without these stresses restore 4. At trust below 35 the partner blocks hiring, borrowing, fundraising and pivots. Align restores 30 immediately. It can precede a blocked action in a combined plan, except for a standalone pivot.

合伙人协助研发，也会因连续亏损或风险决策反对扩张。可通过“沟通”修复信任。转型须单独进行，先在前一周沟通。单人开局不分股。

**Investor / 投资人** — On accepting 3,000 for 20%, convert a 70/30 split to 56/24/20 or solo ownership to 80/20. From that moment the investor reserves consent over hiring, loans and pivots. Disclose this before pitch. Board looks at the previous four completed weeks and opening balances. Approve with ≥2 new orders OR cash less principal and deferred revenue ≥3,000. Otherwise veto. Any new vote supersedes the old one. Approval covers one action in either of the next two weeks. Never bind a vote and reserved action together. Denied plans leave all state unchanged. Calls to vote consume a week’s normal costs even if denied. Voluntary exit is always available.

融资后，招聘、借款、转型必须提前开“董事会”。最近四周新增至少两单，或期初现金扣除本金和待履约预收款后至少 3,000，便获一次授权。接下来两周内有效，用过即失效。投资人无权阻止玩家退出。

**Rival / 竞争对手** — At W5, W9, W13 and so on, choose the first matching tactic for four weeks. At least four active accounts → poach, increasing churn. Otherwise ≥2 orders over the last four weeks → undercut, costing 12 conversion points above 90% of list. Otherwise existing product quality → imitate, eroding min(10, 2×quality) conversion points. Otherwise watch. These effects stack with weekly market pressure.

每四周根据上期客户规模、订单与产品品质重新选择策略，记录在竞品记忆中。可尝试维护、调整报价或验证新渠道。不要提前透露下一次随机结果。

**Customers / 客户** — Outside SaaS, every new order represents one new account. Each week, expected lost relationships equal opening accounts × (10% + 15 points if poached − 8 points if supported), with stochastic rounding. Support adds up to three leads from surviving clients after selling. No automatic revenue. Lost accounts cost 2 buyer trust per affected week. Active + lost + voluntarily closed = all new orders. SaaS instead tests each subscription at renewal.

老客维护减少流失，也可能带来线索。收入仍须实际成交。主动转型或退出时结束的关系单列，不算自然流失。用最近一次互动解释对方反应。
