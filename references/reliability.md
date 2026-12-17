# Trusting a turn · 跨模型交接与核实

Treat the chat as a narrator. Keep the file in a private writable directory. The installation, game file and chat are separate. Do not upload saves. A host can use an allowlisted argument-vector adapter for the operations below. Do not give a model arbitrary file-write or shell access if you need enforcement. Pass a fixed save path outside the skill folder and keep the revision and selected branch in the host.

## Read, decide, settle, check

1. Run `python3 scripts/play.py brief saves/main.json` on resume or switch. The engine replays every plan. Use the current revision, week, ledger, obligations, active staff and relationship summaries. The brief omits player prose, private market fit and probabilities. Ask for relevant context if needed. Never use a brief as a save.
2. Direct factual questions to `fact`. Default to a read-only review when asked to change past results, guarantee a sale, drop a debt, erase a refusal or exceed time limits. The model may propose a new experiment, with no proceeds promised.
3. For an explicitly decided plan, run `python3 scripts/play.py act saves/main.json REVISION 'talk;sell'`. Pass REVISION exactly as returned. Existing terminal users can keep using the interactive console. The ordinary `step` command has no caller-side stale-context check. Hosts should expose only `act` for settling plans.
4. The engine verifies the token under a per-save lock, settles once and returns a fresh brief. A stale token, malformed save, active lock or over-budget plan must never trigger an automatic retry. Read back after an interrupted response. After a crash, first verify no process still writes that save and preserve a copy before removing a stale adjacent .lock file.
5. Render the returned receipt directly for numerical disputes. Verified official values are authoritative even when `match` is false. The model cannot authorize its own edits. Missing data calls for an explicit unknown. A shared revision is possible for byte-equivalent histories. After divergence it changes. A digest detects stale state, not malicious rewrites or misuse of valid plans.

## Read-only examples

Enter `audit` or `核对` in the terminal game for a ledger rendered by the engine. Use this as the default dispute view if the host cannot reliably map a question to a field. It never trusts a model's proposed answer or calls a model.

```sh
python3 scripts/play.py audit saves/main.json
python3 scripts/play.py fact saves/main.json policy.popularity_counts_as_sales --claim YES
python3 scripts/play.py fact saves/main.json ledger.cumulative_revenue --claim 15900
python3 scripts/play.py fact saves/main.json last_turn.profit
python3 scripts/play.py fact saves/main.json ledger.loan_due_week
python3 scripts/play.py fact saves/main.json ledger.invoice_due_weeks
python3 scripts/play.py fact saves/main.json npc.investor.1
python3 scripts/play.py recall saves/main.json investor --event declined
python3 scripts/play.py recall saves/main.json buyer --offset 20
```

The examples assume a settled save. The official field can be a scalar, a list or a structured object. Use --claim for single scalar answers or a single recorded event. Never infer agreement from process exit status. Read match explicitly. An empty event list means there is no recorded event for that role and week. Do not infer approval. Each event category keeps a first week, last week and total count, alongside the latest three interactions. Detailed retrieval is paged in groups of twenty.

## 给中文玩家和宿主开发者

- 读档、换分支、长对话恢复后，先用 brief 核实当前周次、累计账目、到期义务与角色历史。不要依据聊天中的旧数字续算。复盘、查证和拒绝改账都不推进回合。
- 需要明确事实时，直接展示 fact 的 official 字段。match 为 false 表示提议值和存档不一致。命令成功本身不代表玩家主张正确。角色事件为空只表示没有相关记录。
- 每个行动只提交一次。act 要求携带当前 revision。请求超时或发现存档变化，先查最新进度，禁止自行重试。该机制不能代替权限隔离，不能替玩家判断行动是否符合真实意愿。
- 对纯 Prompt 聊天，请保留可读的最近检查点。发生断档、数字冲突、模型换线时暂停核对。纯文本模式不会自动获得上述工具与持久化保障。
