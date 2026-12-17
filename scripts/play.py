#!/usr/bin/env python3
"""Interactive and noninteractive local entry point."""
import argparse
import json
import os
from pathlib import Path
import re
import secrets
import sys
from tempfile import NamedTemporaryFile

from engine import DEFAULTS, new, replay, restart, validate, require
from report import audit, card, menu, panel
from integrity import brief, fact, guarded, recall, revision, schedule, strict_json


def load(path):
    return validate(strict_json(path.read_text(encoding="utf8")))


def save(path, state, *, replace=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    data = json.dumps(state, ensure_ascii=False, indent=2) + "\n"
    with NamedTemporaryFile(dir=path.parent, delete=False, mode="w", encoding="utf8") as f:
        tmp = Path(f.name)
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    try:
        if replace:
            os.replace(tmp, path)
        else:
            os.link(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def advance(path, token, plan):
    # Serialize the check and replace. A leftover lock fails closed after a crash.
    lock = path.with_name(path.name + ".lock")
    require(not path.is_symlink(), "请使用实际存档文件 / no symlink saves")
    lock.open("x").close()
    try:
        result = guarded(load(path), token, plan)
        save(path, result, replace=True)
        return result
    finally:
        lock.unlink(missing_ok=True)


def branch(state, week=None):
    if week is None:
        return state
    return replay(state, week)


def compare(a, b):
    require(a["version"] == b["version"] and a["config"] == b["config"], "开局配置不同 / different starting conditions")
    common = 0
    for left, right in zip(a["history"], b["history"]):
        if left != right:
            break
        common += 1
    lines = [f"共同进度 / shared W{common}   A W{a['week']} → B W{b['week']}   Δ = B − A"]
    if a["week"] != b["week"]:
        lines.append("比较周期不等 / unequal time horizons")
    fields = ["cash", "ar", "profit", "revenue", "paid", "debt", "founder_bp", "energy"]
    if a["version"] == "0.2":
        fields.extend(["inventory", "deferred", "clients", "lost", "renewals", "team", "departures"])
    for k in fields:
        lines.append(f"{k:12} {a[k]:8} → {b[k]:8}  {b[k]-a[k]:+8}")
    return "\n".join(lines)


def interactive(path, state):
    print(path)
    print(panel(state))
    print(menu(state))
    commands = dict(zip("帮助 面板 成绩 分支 读档 重开 离开 核对".split(),
                        "help show card fork load restart quit audit".split()))
    while True:
        try:
            line = input(f"[{path.stem} W{state['week']}] > ").strip()
            if not line:
                continue
            cmd, _, name = line.partition(" ")
            cmd = commands.get(cmd, cmd)
            if cmd == "quit":
                return
            if cmd == "audit":
                state = load(path)
                print(audit(state))
                continue
            if cmd in ("help", "show", "card"):
                print({"help": menu, "show": panel, "card": card}[cmd](state))
                continue
            if cmd in ("fork", "load", "restart"):
                require(re.fullmatch(r"[\w-]{1,40}", name), "请输入存档名 / use a simple name")
                dest = path.with_name(name + ".json")
                if cmd == "load":
                    result = load(dest)
                else:
                    result = restart(state) if cmd == "restart" else state
                    save(dest, result)
                path = dest
            else:
                result = advance(path, revision(state), line)
            state = result
            print(panel(state))
        except (OSError, ValueError) as exc:
            print(f"! {exc}")
        except (EOFError, KeyboardInterrupt):
            print()
            return


def add_options(parser):
    for k, default in DEFAULTS.items():
        parser.add_argument("--" + k, type=int if type(default) is int or k == "cash" else str,
                            default=argparse.SUPPRESS, help="JSON file" if k == "evidence" else f"{default}")


def main():
    p = argparse.ArgumentParser(description="FounderSim · local saves / 本地存档")
    sub = p.add_subparsers(dest="command", required=True)
    for key in ("play", "new", "step", "show", "check", "fork", "restart", "compare", "card", "brief", "recall", "act", "fact", "audit"):
        q = sub.add_parser(key)
        if key == "play":
            q.add_argument("file", type=Path, nargs="?", default=Path("saves/main.json"))
        else:
            q.add_argument("file", type=Path)
        if key in ("play", "new"):
            add_options(q)
        if key == "fact":
            q.add_argument("field")
            q.add_argument("--claim")
        if key == "recall":
            q.add_argument("role")
            q.add_argument("--event")
            q.add_argument("--week", type=int)
            q.add_argument("--offset", type=int, default=0)
        if key == "act":
            q.add_argument("revision")
        if key in ("step","act"):
            q.add_argument("plan")
        if key in ("fork", "restart", "compare"):
            q.add_argument("other", type=Path)
        if key == "fork":
            q.add_argument("--week", type=int)
        if key in ("new", "show", "step"):
            q.add_argument("--json", action="store_true", help="compact view, last turn only")
    args = p.parse_args(sys.argv[1:] or ["play"])
    cmd, path = args.command, args.file
    options = {k: v for k, v in vars(args).items() if k in DEFAULTS}
    if cmd == "new" or (cmd == "play" and not path.exists()):
        if options.get("mode") == "random":
            options.setdefault("seed", secrets.randbelow(2**31))
        if "evidence" in options:
            options["evidence"] = json.loads(Path(options["evidence"]).read_text(encoding="utf8"))
        state = new(**options)
        save(path, state)
    else:
        require(not options, "已有存档，请换新文件名 / existing save, choose another file")
        state = load(path)
    if cmd == "play":
        return interactive(path, state)
    if cmd == "audit":
        return print(audit(state))
    if cmd == "fact":
        return print(json.dumps(fact(state,args.field,args.claim),ensure_ascii=False))
    if cmd == "brief":
        return print(json.dumps(brief(state), ensure_ascii=False))
    if cmd == "recall":
        return print(json.dumps(recall(state,args.role,args.event,args.week,args.offset),ensure_ascii=False))
    if cmd in ("step","act"):
        token = args.revision if cmd == "act" else revision(state)
        state = advance(path, token, args.plan)
        if cmd == "act":
            return print(json.dumps(brief(state), ensure_ascii=False))
    elif cmd == "check":
        return print(f"OK W{state['week']}")
    elif cmd == "card":
        return print(card(state))
    elif cmd == "compare":
        return print(compare(state, load(args.other)))
    elif cmd in ("fork", "restart"):
        state = restart(state) if cmd == "restart" else branch(state, args.week)
        save(args.other, state)
    if getattr(args, "json", False):
        evidence = brief(state)
        state["history"] = state["history"][-1:]
        for npc in state["npcs"].values():
            npc["memory"] = npc["memory"][-3:]
        if state.get("contracts"):
            state["renewal_schedule"] = schedule(state)
            del state["contracts"]
        state["npc_events"] = {k:v["events"] for k,v in evidence["npcs"].items()}
        state["revision"] = evidence["revision"]
        print(json.dumps(state, ensure_ascii=False))
    else:
        print(panel(state))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, RecursionError) as e:
        print(f"! {e}", file=sys.stderr)
        sys.exit(2)
