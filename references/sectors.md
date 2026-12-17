# Sector accounting · 行业经济 · v0.2

Use the selected scenario as the contract. All coefficients are fictional. A week is one settlement period. The examples use CNY and integers. Record sector movements in the latest turn’s `ops`. An old v0.1 save always keeps its own rules.

### SaaS · 预收与续约

A subscription prepays four weeks at its own quoted price. Recognize floor(price / 4) each of the first three weeks and the balance in week four. Charge 35 per active account per week, including the start week. Reserve service costs for existing contracts before discretionary actions. A W1 sale first renews in W5, then W9 if retained. No new sales action is required. Renewals increase cash and deferred revenue once, and never increment new orders. A profitable, cash-safe week of paid service may count toward the streak.

Each expiring account draws separately. Churn risk in points = max(5, 35 − 2 × quality − 20 if supported + 20 if targeted by the rival + 10 if above list). Use `support` in the renewal week. Exit or pivot refunds all unearned balances, cancels contracts and records voluntary closures separately. The pricing model assumes no mid-term cancellation.

例：四周订阅 720，第一周收 720，确认收入 180，待履约 540。每周每户服务成本 35。第 5 周按原价逐户决定是否续费。当周“维护”降低流失风险，无法保证成交。转型或退出退回全部未履约预收款。续费、活跃户、新订单分别计数。

### Kitchen · 备餐与损耗

Use `stock N` before `sell` in the same plan. Each batch costs 330 upfront and sells at a 520 list price. Fulfilled units consume inventory at cost. Every unsold batch spoils at close. Record the spoilage once as an expense. No carry-over or credit. Sales still require available leads, time and staff capacity.

例如“备餐 3；访谈；销售”。总备餐成本 990。卖出两批时履约成本 660，剩余一批报损 330。采购现金支出不能再从利润中重复扣除。库存越多，能接的单越多，卖不掉的成本也更高。

### E-commerce · 在途与现货

`stock N` pays 210 per unit now and delivers next opening. The asset includes in-transit and on-hand stock. Selling is limited by units available at opening and the cash for shipping (25 per unit, eligible for the supplier discount). Cost of goods sold is 210 per shipped unit. Sales settle immediately. Unsold items carry forward. Exit liquidates remaining inventory at half cost and expenses the difference. No outside suppliers, credit purchases, returns or seasonal pricing.

“进货 5”当周现金减少 1,050，库存资产增加 1,050。下周开始可以销售。售出一件才确认成本 210，另付配送费。转型沿用同一商品，退出按成本五折清仓。

### Enterprise · 应收与催收

A sale recognizes revenue at delivery, with 100% due W+4. Negotiating successfully before a sale extends terms to W+8. Invoices are weekly batches. At opening, eligible unchased invoices due that week share a 30% chance of one two-week delay. `collect` marks outstanding invoices before their due week and prevents that delay at a 2-point trust cost. It does not pull payment forward. New invoices after that action are unaffected. Only actual collections fund new spending. At exit, matured invoices settle, future amounts are sold at 90% rounded down and the haircut is expensed. The validate goal requires actual customer payment. Factoring proceeds do not count.

开票不等于回款。普通企业单四周后收款，谈成账期则八周。到期周之前“催收”能避免模型里的首次延期，不能提前到账。每笔最多延期两周。退出时未到期发票按九折变现，折损单列。模型未引入永久坏账。

### Reconciliation · 对账

- Profit = recognized revenue − fixed expenses − actions − fulfillment/service − interest − repairs − waste − liquidation losses.
- Operating cash flow = profit − Δreceivables − Δinventory + Δdeferred revenue. Financing cash flow is unchanged.
- Cash + receivables + inventory = initial cash + cumulative profit + debt + equity proceeds + deferred revenue.
- 经营现金流＝利润−应收增加−存货增加＋待履约预收款增加。预收是履约义务，存货包括在途，未收发票不能用来发工资。
- Studio and applause keep the ordinary collection and credit rules. In SaaS, kitchen and e-commerce, buyer negotiation at trust ≥40 gives +8 conversion points, no credit. Trust ≥50 also discounts the quote by 15%. Kitchen ingredients and SaaS service rates are fixed.
