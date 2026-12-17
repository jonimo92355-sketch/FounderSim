# Settlement · 财务

For studio, applause and legacy games apply the baseline below. For new industry games replace payment timing, service obligations, inventory and the balance check with [sector rules](sectors.md). 新行业先看行业分账规则。

All amounts are whole units of one chosen currency. No FX conversion or tax model. Money uses integers. An order is delivered in the sale week. Cash received at delivery is revenue less new receivables. All prior receivables collect once at the next opening. For two or more orders or accepted buyer terms, floor(50% of batch revenue) rolls forward. A single ordinary order settles immediately.

1. Reserve weekly overhead, opening loan interest rounded up and principal due, including voluntary repayment or closure. Collect last week's receivables. A positive planned spend must fit the remaining cash. A zero-spend week may still face insolvency.
2. Use remaining working capital to cap offers by affordable units. Do not spend this week's anticipated sales or new capital in the plan. A surprise repair can still break the budget.
3. Profit = delivered revenue − overhead − action expenses − fulfillment − interest − repairs. Operating cash flow = profit + collections of previous receivables − new receivables.
4. Financing cash flow = new debt + new equity capital − principal paid. Closing cash = opening cash + operating + financing. No dividends. Founder and outside ownership total 10,000 basis points. A single equity round issues 2,000 basis points to the investor.
5. Check closing cash + receivables = initial cash + cumulative profit + outstanding principal + equity proceeds. A negative closing balance records the unfunded shortfall and ends the run immediately. It is never spendable cash. Zero may continue. Exit collects opening receivables, incurs one final week's overhead, charges interest, retires debt and closes without a random shock. No implied sale, dividend, legal liquidation or personal payout.

中文核对式

- 利润＝交付收入−固定支出−行动成本−履约成本−利息−意外损失。
- 经营现金流＝利润＋收回上周应收−本周新增应收。筹资现金流＝借款＋股权融资−偿还本金。
- 期末现金＋应收＝起始资金＋累计利润＋未偿本金＋累计股权融资。负现金是未覆盖缺口，立即结束。
- 单笔通常现结，多笔或接受账期时一半延后到下周，零头当周收。借款从下周计息，每周向上取整。退出仍付末周固定开支。示例没有税、坏账、库存折旧或创始人工资。

Use the ledger in scripts/engine.py as authority. Never balance a discrepancy by inventing sales, adjusting costs or treating funding as earnings.
