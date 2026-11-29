"""Public smoke tests for the counter replay helpers."""

from __future__ import annotations

import pytest

from otpreplay import parse_counter, verify_counter, verify_sequence

POLICY = {"resend_limit": 0}


def test_counters_must_be_canonical_decimal() -> None:
    with pytest.raises(ValueError):
        parse_counter("007")


def test_counters_must_be_ascii_digits() -> None:
    with pytest.raises(ValueError):
        parse_counter("\u0665")


def test_a_counter_behind_the_last_one_is_a_replay() -> None:
    state = {"last": 10, "resends": 0}
    assert verify_counter(9, state, POLICY) == {
        "ok": False,
        "reason": "replay",
        "state": {"last": 10, "resends": 0},
    }


def test_verification_leaves_the_caller_state_alone() -> None:
    state = {}
    verify_counter("5", state, POLICY)
    assert state == {}


def test_a_sequence_spends_a_counter_only_once() -> None:
    results = verify_sequence(["5", "5"], {}, POLICY)
    assert [item["ok"] for item in results] == [True, False]
    assert results[1]["reason"] == "replay"