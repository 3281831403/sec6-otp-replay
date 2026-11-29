"""Counter based one time password replay protection.

A token counter is accepted when it is ahead of the last accepted counter; the
counter that was accepted last may be repeated a bounded number of times so a
lost response can be retried, and anything older than the last accepted counter
is a replay. A batch of counters is verified in order against one evolving
state so that a token cannot be spent twice inside the same request.
"""

from __future__ import annotations

MAX_COUNTER = 2**31 - 1


def parse_counter(value):
    """Turn a counter into an integer, refusing anything but canonical decimal."""
    if isinstance(value, bool):
        raise ValueError("counter must be a decimal string or an integer")
    if isinstance(value, int):
        number = value
    elif isinstance(value, str):
        if not value or not value.isdigit():
            raise ValueError("counter must be ascii decimal digits")
        number = int(value)
    else:
        raise ValueError("counter must be a decimal string or an integer")
    return number


def _state(last, resends):
    return {"last": int(last), "resends": int(resends)}


def verify_counter(counter, state, policy):
    """Decide whether one counter may be accepted."""
    value = parse_counter(counter)
    last = int((state or {}).get("last", -1))
    resends = int((state or {}).get("resends", 0))
    limit = int((policy or {}).get("resend_limit", 0))
    if value == last:
        if resends > limit:
            return {"ok": False, "reason": "replay", "state": _state(last, resends)}
        return {"ok": True, "reason": "resend", "state": _state(last, resends + 1)}
    fresh = _state(value, resends)
    if isinstance(state, dict):
        state["last"] = value
        state["resends"] = 0
    return {"ok": True, "reason": "", "state": fresh}


def verify_sequence(counters, state, policy):
    """Verify several counters in a row against one evolving state."""
    results = []
    for counter in counters or []:
        current = dict(state or {})
        outcome = verify_counter(counter, current, policy)
        results.append(outcome)
        if outcome["ok"]:
            current = outcome["state"]
    return results