"""Deterministic primitives shared by both rulesets."""
from hashlib import sha256


class RuleError(ValueError):
    pass


def require(ok, reason):
    if not ok:
        raise RuleError(reason)


def roll(seed, week, channel, limit=100):
    key = f"{seed}:{week}:{channel}".encode()
    return int(sha256(key).hexdigest()[:16], 16) % limit


def bounded(value, ceiling=100):
    return min(ceiling, max(0, value))


def remember(s, role, code, change):
    npc = s["npcs"][role]
    npc["trust"] = bounded(npc["trust"] + change)
    npc["memory"].append([s["week"], code])
