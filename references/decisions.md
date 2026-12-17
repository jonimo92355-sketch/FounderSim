# Decisions · 行动

A turn is a week. Commands separated by ASCII or Chinese semicolons resolve in order. Each verb once. Quote a whole plan as one CLI argument. A plan costs the listed hours, cash and energy even on failure. Weekly overhead is additional. Energy recovers 22 after a week or 45 on rest, capped at 100. No overtime. 三项预算有任一不足，整周方案退回。休息、退出、转型各自独占一周。

| Verb | 中文 | h / cash / energy | Consequence |
|---|---|---|---|
| talk | 访谈 | 4 / 20 / 6 | +2 leads and one insight. No sale. 仅验证问题 |
| build | 研发 | 12 / 180 / 18 | Quality +1 or +2, tech +1. 品质上限 8 |
| sell [price] | 销售 [单价] | 8 / 40 / 12 | Offer to available leads. Price 1–1,000,000, default scenario list. 当周报价 |
| negotiate | 谈判 | 4 / 0 / 6 | Ask supplier and buyer for terms before selling. 可能引入账期 |
| intro | 引荐 | 3 / 0 / 4 | Spend a contact for 3 leads and investor trust. 消耗一份人脉 |
| pitch | 融资 | 8 / 50 / 12 | On acceptance immediately sell 20% for 3,000. 报价即同意条款 |
| hire | 招聘 | 6 / 250 / 9 | Up to three hires, each +290 weekly and +2 offer capacity from next week. 持续工资 |
| loan | 借款 | 3 / 0 / 5 | 1,500 at 0.5%/week, due after 8 weeks. 一次一笔 |
| repay | 还款 | 1 / 0 / 2 | Full early repayment. 不可同周借还 |
| pivot | 转型 | 12 / 300 / 18 | Change buyer segment, halve quality rounded down. 保留债务、团队与历史 |
| rest | 休息 | 0 / 0 / 0 | Recover and add a contact. 仍付固定费用 |
| exit | 退出 | 0 / 0 / 0 | Close after the week's bills and principal. 结清后停止 |
| try H COST TEXT | 实验 小时 支出 假设 | H / COST / ceil(1.5H) | Test a channel. 2–40 h, cash 0–10⁹. No direct sale. |

Examples — “先在两家健身房摆摊，再报 500” → clarify booth cost/time if missing, then `实验 5 80 健身房摆摊；销售 500`. “Interview the owner on a podcast” → talk if the purpose is discovery, try if the purpose is reach. “Buy out my competitor” → no acquisition accounting in v0.2. Offer a diligence experiment and disclose its limited effect. Never pretend the purchase happened.

An experiment adds an insight and has min(80, 3×hours + floor(spend/20) + 4×sales) percent chance of three leads. Its label documents the hypothesis. Text alone never changes the payout. An experiment cannot stand in for a regulatory approval or a signed deal.

Configuration flags for new or initial play

```text
--lang zh|en  --mode real|virtual|random  --scenario studio|kitchen|applause|saas|ecommerce|enterprise
--country CN  --region Shanghai  --industry "B2B software"  --currency CNY
--difficulty easy|normal|hard  --goal sustainable|validate|survive|"custom text"
--seed 42  --hours 32  --cash 4800  --sales 2  --tech 2  --network 3
```

Use integer cash 0–10⁹, hours 12–40, skills 0–5, contacts 0–10, seed 0–2147483647. Real uses the supplied constraints, virtual uses a fictional profile. Random replaces skills, contacts and hours and draws cash unless explicitly set. CLI random seeds are fresh unless specified. Seed and realized settings persist. 真实人生只用自愿提供的区间或近似数，缺失值按虚拟假设说明。

## v0.2 additional plans · 新增行动

| Verb | 中文 | h / cash / energy | Use |
|---|---|---|---|
| stock N | 备餐 N 或 进货 N | 3 / unit × N / 5 | 1–100 units. Kitchen this week, e-commerce next week. 餐饮当周、电商下周 |
| support | 维护 | 5 / 40 / 7 | Protect accounts, especially in renewal weeks. 维护老客 |
| collect | 催收 | 3 / 30 / 4 | Chase pending enterprise invoices before maturity. 到期前跟进 |
| coach | 带教 | 4 / 40 / 6 | Improve existing staff morale. 提高士气 |
| align | 沟通 | 4 / 0 / 6 | Improve cofounder trust. 仅合伙模式 |
| board | 董事会 | 4 / 0 / 6 | Request investor consent. 授权下一周起生效 |

Choose `--scenario studio|kitchen|applause|saas|ecommerce|enterprise` and `--cofounder yes|no` (default no). If scenario is omitted, recognized industry names including SaaS, 餐饮, 电商 and 企业服务 select their presets. Other labels use studio. Explicit scenario always wins. Pitch also accepts governance rights. See [sectors](sectors.md) and [relationships](npcs.md). No new actions in a legacy save.
