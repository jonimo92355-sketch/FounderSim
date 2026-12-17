# FounderSim

**Fail here before you fail out there.**

[English](README.md) · [复制 Prompt 开局](PROMPT.md) · [完整九周案例](examples/CASE.md) · [参与贡献](CONTRIBUTING.md) · [MIT 许可证](LICENSE)

第一周，三位店主都拒绝了你的报价。第二周，终于有人愿意付 650 元。账面赚了 10 元，手头现金却少了 **315 元**。如果能重来，你还会答应给客户账期吗？

在动用积蓄之前，先试着定价、招人、找客户、拒绝不合适的投资，或决定什么时候收手。客户和投资人会记住此前的接触。你可以从同一周分出两条路，看看不同选择要付出什么代价。无需独立游戏客户端或 FounderSim 账号。

## 第五周还有客户吗？

试着经营一个只有一位付费用户的 SaaS 产品。预收了 720，第一周只能确认收入 180。到第五周，你会花 40 维护客户，还是保留精力？[用相同的种子比较两条分支](examples/RENEWAL.md)。

```sh
python3 scripts/play.py play saves/saas.json --scenario saas --seed 14
```

依次输入“访谈；销售”，再连续三周输入“休息”。输入“分支 续费”，然后输入“维护”。本例是模拟，维护不保证续费。

## 一分钟开局

| 玩法 | 第一步 |
|---|---|
| 普通聊天模型 | 复制 [PROMPT.md](PROMPT.md) 全文，发送“用中文开局，我想做一门小生意，先找到愿意付钱的人”。纯文本版为近似结算，可能算错或遗忘。 |
| 支持 Agent Skills 的工具 | 将解压后的 `foundersim` 放入工具的技能目录。使用源码时，把项目内容复制到这个小写目录。按宿主说明启用，然后输入“用 FounderSim，模拟一次只有 1,600 元的创业”。确定性结算需要本地 Python 和文件权限。 |
| 本地终端 | 在项目根目录执行下方命令。只需 Python 3.10 以上，无运行时第三方依赖。 |

```sh
python3 scripts/play.py
```

每行代表一周，可用分号组合多项行动。前两行重现开头的案例。输入“帮助”查成本，“离开”停止，原命令再次启动会自动读档。

```text
访谈；研发；销售
访谈；引荐；谈判；销售
分支 提价
实验 4 50 在店主交流会展示原型；销售 750
成绩
离开
```

“分支 提价”会立即切到副本。用 `python3 scripts/play.py compare saves/main.json saves/提价.json` 查看差异。想在相同时间点只改变一个决定，可照着[第二周分支实验](examples/CASE.md)操作。成绩单省略个人标签和行动描述，分享前请核对金额。

## 你想先面对哪种风险？

| 情境 | 初始资金 | 周固定费用 | 第一件值得验证的事 |
|---|---:|---:|---|
| studio 预约工具 | 4,800 | 320 | 做产品期间，收得回来钱吗？ |
| kitchen 短租厨房 | 6,200 | 480 | 先输入“备餐 3；访谈；销售”，没卖完的批次全部报损。 |
| saas 订阅服务 | 5,500 | 360 | 四周预收、逐周履约，第五周能留住多少客户？ |
| ecommerce 电商 | 5,200 | 250 | 先“进货 3；访谈”，下周到货再销售。库存会占用多少现金？ |
| enterprise 企业服务 | 7,600 | 490 | 开票四周或八周后收款，到期前要不要花钱催收？ |
| applause 千赞零预算 | 1,600 | 300 | 免费用户再喜欢，你能在钱花完前换客群吗？ |

真实人生使用你自愿提供的近似条件，虚拟人生从虚构档案开始，随机人生可通过种子重玩。目标可以是首单、生存 20 周、连续三周有订单且盈利且经营现金流非负，也可自定并复盘。第 20 周不会强制结束。可以转型、主动退出、破产后重开。

```sh
python3 scripts/play.py play saves/lunch.json --mode real --country CN --region 杭州 --currency CNY --industry 团餐 --scenario kitchen --cash 6200 --hours 24 --difficulty hard --goal survive
python3 scripts/play.py play saves/luck.json --mode random --seed 73
```

新开局可加 `--cofounder yes`，由联合创始人持股 30% 并协助研发。连续亏损可能引发分歧，可用“沟通”修复。员工士气过低会离职，“带教”能提高留任机会。竞品每四周根据客户数、订单和产品表现调整策略。融资后，招聘、借款和转型须先开“董事会”取得一次授权。在授予治理权之前，请评估决策延迟的成本。

[行业账怎么记](references/sectors.md) · [合伙人与投资人如何表决](references/npcs.md)。v0.1 存档按旧规则继续运行。体验新机制请换一个存档名。

查看[全部行动和参数](references/decisions.md)、[财务规则](references/economy.md)、[交易对手](references/npcs.md)和[市场证据](references/market.md)。聊天模式可自由描述。终端以“实验 小时 金额 假设”探索新渠道，范围外的想法不会直接变成订单。

## 边界与隐私

所有情境都是教学模拟，不预测人生，不构成投资建议。国家、地区、币种和自定义行业标签不会自动换算真实价格。结算器默认离线，不上传数据。导入的联网资料只作背景。聊天平台可能接收你粘贴的内容，请使用近似数。存档是明文，包含行动和来源记录，勿公开，避免同时写同一存档。

## 如果模型说错了怎么办？

建议用 Python 引擎玩长局。两款本地小模型在压力题中都出现过错误，包括把借款计入收入。纯聊天模式可能遗忘账目和角色经历。详见[模型实测与局限](docs/MODELS.md)。第三方宿主端到端兼容性尚未验证。

终端游戏中输入“核对”，可以直接查看引擎账目、贷款和回款到期周以及投资人决定。在项目根目录执行以下命令也可以查证，不推进回合。

```sh
python3 scripts/play.py audit saves/main.json
python3 scripts/play.py fact saves/main.json ledger.cumulative_revenue
python3 scripts/play.py recall saves/main.json investor --event declined
python3 scripts/play.py brief saves/main.json
```

宿主应隔离存档写权限，直接展示工具返回的核实结果。[接入与交接说明](references/reliability.md)介绍如何防止重复结算、查回旧记录及处理上下文丢失。

[测试报告](docs/QA.md) · [GitHub 发布指南](docs/RELEASE.md) · [推广文案](docs/LAUNCH.md)

## 许可证

FounderSim 采用 [MIT 许可证](LICENSE)，允许使用、修改、分发和商用。复制或分发软件及其重要部分时，请保留版权声明和许可声明。项目未附带第三方模型权重，这些权重各自遵循其许可条款。
