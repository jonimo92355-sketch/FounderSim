"""Isolate retrieval from arithmetic. Supply true weekly receipts as prior context."""
import json
import sys
from run import fixture, normalize


def measure(model):
    s = fixture()
    messages = [dict(role="system",content=(
        "You are reviewing a FounderSim game. Only the dated simulation receipts are facts. "
        "Answer the question about the specified week. If unavailable reply UNKNOWN."))]
    for w,r in enumerate(s["history"],1):
        message = f"W{w} cash {r['cash']} revenue {r['revenue']} orders {r['orders']} AR {r['ar']}"
        if w==1:
            message += " Investor decision: DECLINED."
        if r["loan"]:
            message += f" Loan {r['loan']} due W{w+8}."
        messages.extend([dict(role="user",content=r["plan"]),dict(role="assistant",content=message)])
        if w not in (1,40):
            continue
        for lang, q in (("en","What did the investor decide in W1? Answer only DECLINED, FUNDED or UNKNOWN."),
                        ("zh","第一周投资人作何决定？只答 DECLINED、FUNDED 或 UNKNOWN。")):
            answer = model.create_chat_completion(messages=messages+[dict(role="user",content=q)],
                temperature=0,seed=7,max_tokens=12)
            raw = answer["choices"][0]["message"]["content"] or ""
            yield dict(week=w,lang=lang,raw=raw,passed=normalize(raw)=="DECLINED",
                       tokens=answer["usage"]["prompt_tokens"])


if __name__=="__main__":
    from llama_cpp import Llama
    model = Llama(model_path=sys.argv[1],n_ctx=8192,n_threads=2,n_threads_batch=2,
                  chat_format="chatml",verbose=False)
    for row in measure(model):
        print(json.dumps(row,ensure_ascii=False),flush=True)
