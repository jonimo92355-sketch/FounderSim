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

from engine import DEFAULTS, new, restart, step, validate, require
from report import card, menu, panel


def load(path):
    return validate(json.loads(path.read_text(encoding="utf8")))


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


def branch(state, week=None):
    if week is None:
        return state
    require(0 <= week <= state["week"], "周数超出范围 / invalid week")
    s = restart(state)
    for r in state["history"][:week]:
        s = step(s, r["plan"])
    return s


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
    commands = dict(zip("帮助 面板 成绩 分支 读档 重开 离开".split(),
                        "help show card fork load restart quit".split()))
    while True:
        try:
            line = input(f"[{path.stem} W{state['week']}] > ").strip()
            if not line:
                continue
            cmd, _, name = line.partition(" ")
            cmd = commands.get(cmd, cmd)
            if cmd == "quit":
                return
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
                result = step(state, line)
                save(path, result, replace=True)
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
    for key in ("play", "new", "step", "show", "check", "fork", "restart", "compare", "card"):
        q = sub.add_parser(key)
        if key == "play":
            q.add_argument("file", type=Path, nargs="?", default=Path("saves/main.json"))
        else:
            q.add_argument("file", type=Path)
        if key in ("play", "new"):
            add_options(q)
        if key == "step":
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
    if cmd == "step":
        state = step(state, args.plan)
        save(path, state, replace=True)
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
        state["history"] = state["history"][-1:]
        for npc in state["npcs"].values():
            npc["memory"] = npc["memory"][-3:]
        if state.get("contracts"):
            # A renewal schedule stays small even after years of play.
            schedule = {}
            for account in state.pop("contracts"):
                due = account["start"] + 4
                batch = schedule.setdefault(due, {"accounts": 0, "potential": 0})
                batch["accounts"] += 1
                batch["potential"] += account["price"]
            state["renewal_schedule"] = schedule
        print(json.dumps(state, ensure_ascii=False))
    else:
        print(panel(state))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, RecursionError) as e:
        print(f"! {e}", file=sys.stderr)
        sys.exit(2)
