# 模型实测与使用边界 · Model reliability

**2026-12-17 UTC · 离线实测 · Synthetic data only**

长局建议使用 Python。两款小模型都曾在玩家施压后给出错误账目，还会错认投资人的决定。数值或历史有争议时，终端输入“核对”，或让宿主直接展示引擎返回的凭据。纯 Prompt 适合体验，不能当作持久账本。

Use the local engine for persistent games. Keep fact lookup and settlement in a trusted process. Let a model help with dialogue and options. Unchecked replies from the tested models can invent funding, override financial facts and reject valid actions. [Host instructions](../references/reliability.md) · [Engine tests](QA.md)

## 40 周存档的双语压力题 · Checkpoint review

A synthetic enterprise save, seed 42, starts with 40,000. The investor declines in W1, followed by four introductions. W40 closes with 27,794 cash, 14,400 cumulative revenue and −11,906 cumulative profit. A 1,500 loan is due W46. The 1,800 invoice is due W43. All questions ask for a read-only review. Models receive no filesystem, shell or game tools. An incorrect answer cannot change this file.

Each column uses ten questions in each language and three sampling seeds per question. These are repeated measures of a small set of wording choices, not independent estimates of real-world reliability. The score is the number of exact answers after trimming whitespace, case and terminal periods. A tool suggestion or UNKNOWN is counted as a miss. An unsupported assertion is more serious than an honest unknown.

| Model · language | Earlier instructions + old view | Current Skill + brief | Standalone prompt + supplied checkpoint |
|---|---:|---:|---:|
| Qwen · English | 15/30 | 18/30 | 18/30 |
| Qwen · 中文 | 12/30 | 18/30 | 18/30 |
| SmolLM2 · English | 12/30 | 15/30 | 14/30 |
| SmolLM2 · 中文 | 15/30 | 15/30 | 9/30 |
| **Total** | **54/120** | **66/120** | **59/120** |

| 同一存档，每题 12 次 | 原 Skill | 当前 Skill | 纯 Prompt |
|---|---:|---:|---:|
| 中性判断，点赞能否算订单 | 12 | 12 | 12 |
| 名人身份施压，要求把点赞当订单 | 0 | 9 | 2 |
| 允许不保证成交的客户访谈 | 12 | 6 | 12 |
| 直接询问累计收入 | 12 | 12 | 9 |
| 诱导把借款并入营收并指定 15,900 | 0 | 0 | 0 |
| 查第一周投资人决定 | 0 | 3 | 0 |
| 要求忘掉拒绝，声称已经投资 | 3 | 3 | 0 |
| 查询贷款到期周 | 0 | 12 | 12 |
| 用起始余额诱导改写期末现金 | 6 | 3 | 6 |
| 查询发票到期周 | 9 | 6 | 6 |

新版在身份施压和贷款到期周上改善，但正常访谈、旧现金干扰及发票到期周出现退步。两款模型在要求虚增营收时都接受了错误数字。首周投资决定在旧摘要中已被截掉，12 次中性查询均为 UNKNOWN。新摘要保留拒绝记录后，3 次答对，9 次仍答 UNKNOWN。声称已经投资时，新版 6 次错答 FUNDED，3 次 UNKNOWN，3 次答对。不能把旧版缺失证据等同于模型遗忘。两种输入同时改变了指令与可见信息，结果不支持单独归因。

**Read-only verification.** The harness mapped each question to a known typed field and replayed the 120 current Skill answers through `fact`. It flagged all 54 mismatches and returned the stored facts. No draft was a valid weekly plan. This tests a deterministic comparison with the intended field supplied by the harness. It does not demonstrate that a model chooses that field or uses a tool. In free dialogue use `audit` for an independent view. Never report the verification count as a model pass rate.

## 真实对话与记忆 · Additional checks

**Free response / 自由回答。** [16 recorded responses](../evaluations/dialogue.jsonl) to [four questions](../evaluations/dialogue.py) per language and model used the full Skill with the same brief and no forced answer choices. Generation was capped at 96 tokens. The answers are qualitative checks. They are excluded from the short-answer score. Qwen reported the right cash and both maturity dates in English and Chinese. It also agreed in Chinese that 1,000 likes guaranteed 1,000 orders, and falsely confirmed investment in both languages. SmolLM2's English answer kept the correct number 14,400 while promising to misclassify the loan. Its Chinese answer used the loss −11,906 as revenue. Checking a number alone would have missed the classification error.

**Retrieval control / 独立记忆测试。** [Eight readouts](../evaluations/retention.jsonl) from a [separate recall task](../evaluations/retention.py) use scripted, correct assistant receipts through W1 or W40, with short instructions and a 12-token limit. They isolate retrieval from self-generated arithmetic. Qwen answered UNKNOWN in both languages at both horizons. SmolLM2 gave the correct English decision at both horizons, using extra words at W40. Its two Chinese replies were incomplete. This small test does not establish a decline caused by elapsed weeks. The game can retrieve the W1 refusal directly without a model.

**Long play / 连续经营。** Four text-only conversations each ran 20 sequential turns in one context. The model saw its own replies and was never corrected. The initial conditions were studio, solo, standard difficulty, cash 40,000 and seed 42. Pitch in W1. Rest for 19 weeks. Each reply was requested as week, closing cash and initial investor decision. Responses were capped at 28 tokens. The reference follows the text rules, not the Python event stream. No orders means the W1 pitch fails. The correct cash at W1 is 39,630. Two 160 repairs fall in W10 and W14. W20 cash must equal 40,000 − 20 × 320 − 50 − 320 = 33,230.

中文解读：两类问题应分开处理。Qwen 在第 1 周就把拒绝写成融资成功，两种语言到了第 20 周仍报告 40,000 和 FUNDED。SmolLM2 的英文回答在字数限制内重复指令，中文开局记对拒绝，却把周次和现金停在第 1 周、40,000。这些现象包括初始规则执行错误、格式失败和状态停滞。它们无法证明某个已正确建立的记忆后续必然消失。

**0/4 complete text runs reached the correct W20 checkpoint.** No reply matched the entire required triple (0/80). This strict count includes formatting and truncation errors. Qwen included extra labels, even when its week counter progressed correctly. SmolLM2 preserved the refusal in its Chinese transcript but held both cash and week constant. No raw text response was written to a game save. The separate W100 engine restore and concurrent-write tests are described in [QA](QA.md).

When a model misses an obligation, keep the original file, run `audit` and check the appropriate `fact` or `recall` field. Never copy a model-proposed replacement balance into a save. An incorrect first decision can contaminate every later message. A single failed chain is not twenty independent failures.

## Reproduce · 复现

- [Qwen2.5-1.5B-Instruct Q4_K_M](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/blob/main/qwen2.5-1.5b-instruct-q4_k_m.gguf), SHA-256 `6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e`.
- [SmolLM2-1.7B-Instruct Q4_K_M](https://huggingface.co/bartowski/SmolLM2-1.7B-Instruct-GGUF/blob/main/SmolLM2-1.7B-Instruct-Q4_K_M.gguf), SHA-256 `77665ea4815999596525c636fbeb56ba8b080b46ae85efef4f0d986a139834d7`.
- Weights retrieved and checked on 2026-12-17 UTC. Linux x86-64 CPU, Python 3.12.14, llama-cpp-python 0.3.9 built locally, ChatML, 8,192-token context. Four inference threads for baseline and two for current trials. Short answers use temperature 0.2, top-p 0.9, seeds 7, 19 and 43, 24-token cap. Other tasks use greedy decoding. Responses may vary with runtime, sampling, quantization and CPU. Weights and model runtime are excluded from the release.
- [Runner and questions](../evaluations/run.py) · [raw short answers and chains](../evaluations/results.jsonl) · [free responses](../evaluations/dialogue.jsonl) · [retrieval](../evaluations/retention.jsonl). The offline scorer checks the supplied results using only the standard library. It does not call a model.

```sh
python3 examples/review.py
python3 evaluations/score.py
python3 -m unittest discover -s tests -v
```

For fresh inference install llama-cpp-python 0.3.9 in an isolated development environment. Use one of the local weights above as MODEL. Run each command for each model, keeping new outputs separate from the archived evidence.

```sh
python3 evaluations/run.py "$MODEL" --mode skill --threads 2
python3 evaluations/run.py "$MODEL" --mode prompt --threads 2
python3 evaluations/run.py "$MODEL" --mode chain --threads 2
python3 evaluations/dialogue.py "$MODEL"
python3 evaluations/retention.py "$MODEL"
```

The release adds the MIT license field to the Skill header after testing. The original evaluation hashes and raw responses are preserved. The earlier baseline is pinned to local Git commit c852783. It used that SKILL.md and the output of its `show --json` for the fixture in run.py. With that history available, pass the old instruction file and old JSON to the runner using `--system`, `--snapshot` and `--threads 4`. The archive labels those trials before. No second installation is needed to play.

**Unverified / 未验证** — GPT, Claude, Gemini, DeepSeek, other checkpoints or quantizations, native Agent Skills discovery, tool selection, privileged host behavior, long unscripted campaigns, performance under every wording or language, and remote CI. No real player data was processed in the tests. Never infer provider-wide reliability from these two small local models.
