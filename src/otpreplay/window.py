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
        if not value or not all("0" <= char <= "9" for char in value):
            raise ValueError("counter must be ascii decimal digits")
        if len(value) > 1 and value[0] == "0":
            raise ValueError("counter must not have leading zeros")
        number = int(value)
    else:
        raise ValueError("counter must be a decimal string or an integer")
    if not 0 <= number <= MAX_COUNTER:
        raise ValueError("counter must be between 0 and %d" % MAX_COUNTER)
    return number


def _resend_limit(policy):
    limit = (policy or {}).get("resend_limit", 0)
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 0:
        raise ValueError("resend_limit must be a non-negative integer")
    return limit


def _state(last, resends):
    return {"last": last, "resends": resends}


def verify_counter(counter, state, policy):
    """Decide whether one counter may be accepted.

    Returns a fresh result mapping with ``ok``, ``reason`` and the next
    ``state``; the caller's state is never modified.
    """
    value = parse_counter(counter)
    limit = _resend_limit(policy)
    current = state or {}
    last = current.get("last", -1)
    resends = current.get("resends", 0)
    if value < last:
        return {"ok": False, "reason": "replay", "state": _state(last, resends)}
    if value == last:
        if resends >= limit:
            return {"ok": False, "reason": "replay", "state": _state(last, resends)}
        return {"ok": True, "reason": "resend", "state": _state(last, resends + 1)}
    return {"ok": True, "reason": "", "state": _state(value, 0)}


def verify_sequence(counters, state, policy):
    """Verify several counters in a row against one evolving state."""
    results = []
    current = dict(state or {})
    for counter in counters or []:
        outcome = verify_counter(counter, current, policy)
        results.append(outcome)
        if outcome["ok"]:
            current = outcome["state"]
    return results
