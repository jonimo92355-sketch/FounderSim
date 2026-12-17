# FounderSim

**Fail here before you fail out there.**

[English](README.md) · [复制 Prompt 开局](PROMPT.md) · [完整九周案例](examples/CASE.md) · [参与贡献](CONTRIBUTING.md)

第一周，三位店主都拒绝了你的报价。第二周，终于有人愿意付 650 元。账面赚了 10 元，手头现金却少了 **315 元**。如果能重来，你还会答应给客户账期吗？

在动用积蓄之前，先试着定价、招人、找客户、拒绝不合适的投资，或决定什么时候收手。客户和投资人会记住此前的接触。你可以从同一周分出两条路，看看不同选择要付出什么代价。无需独立游戏客户端或 FounderSim 账号。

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
| kitchen 短租厨房 | 6,200 | 480 | 每批团餐成本 330，降价之后还剩多少毛利？ |
| applause 千赞零预算 | 1,600 | 300 | 免费用户再喜欢，你能在钱花完前换客群吗？ |

真实人生使用你自愿提供的近似条件，虚拟人生从虚构档案开始，随机人生可通过种子重玩。目标可以是首单、生存 20 周、连续三周有订单且盈利且经营现金流非负，也可自定并复盘。第 20 周不会强制结束。可以转型、主动退出、破产后重开。

```sh
python3 scripts/play.py play saves/lunch.json --mode real --country CN --region 杭州 --currency CNY --industry 团餐 --scenario kitchen --cash 6200 --hours 24 --difficulty hard --goal survive
python3 scripts/play.py play saves/luck.json --mode random --seed 73
```

查看[全部行动和参数](references/decisions.md)、[财务规则](references/economy.md)、[交易对手](references/npcs.md)和[市场证据](references/market.md)。聊天模式可自由描述。终端以“实验 小时 金额 假设”探索新渠道，范围外的想法不会直接变成订单。

## 边界与隐私

所有情境都是教学模拟，不预测人生，不构成投资建议。国家、地区、币种和自定义行业标签不会自动换算真实价格。结算器默认离线，不上传数据。导入的联网资料只作背景。聊天平台可能接收你粘贴的内容，请使用近似数。存档是明文，包含行动和来源记录，勿公开，避免同时写同一存档。

v0.1 为本地预发布版本。跨模型和实际宿主兼容性尚未验证。[测试报告](docs/QA.md) · [发布检查与许可证建议](docs/RELEASE.md) · [推广文案](docs/LAUNCH.md)。正式开源前仍需创始人确认许可证和名称。
