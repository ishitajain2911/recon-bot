import pandas as pd
import numpy as np
from generate_data import make_clean_trades, inject_breaks
from reconcile import (
    merge_trades,
    find_missing,
    find_mismatches,
    reconcile,
    find_side_mismatches,
)


def to_pairs(df: pd.DataFrame) -> set:
    """Turn a breaks table into a set of (trade_id, break_type) pairs."""
    pairs = set(zip(df["trade_id"], df["break_type"]))
    return pairs


def test_to_pairs():
    df = pd.DataFrame(
        {"trade_id": ["T001", "T002"], "break_type": ["qty_mismatch", "price_mismatch"]}
    )
    assert to_pairs(df) == {("T001", "qty_mismatch"), ("T002", "price_mismatch")}


def trade(trade_id, qty=100, price=100.0, side="BUY"):
    """One trade row; only qty and price vary in our tests."""
    return {
        "trade_id": trade_id,
        "trade_date": "2026-12-20",
        "ticker": "AAPL",
        "qty": qty,
        "price": price,
        "side": side,
    }


def test_bot_matches_answer_key():
    # 1. make data with known breaks (same as generate_data's main block)
    rng = np.random.default_rng(42)
    internal = make_clean_trades(20, rng)
    broker, answer_key = inject_breaks(internal, rng)

    # 2. run the bot (same as reconcile's main block)
    breaks = reconcile(internal, broker)

    # 3. check

    expected_set = to_pairs(answer_key)
    found_set = to_pairs(breaks)

    assert found_set == expected_set


def test_qty_mismatch():
    internal = pd.DataFrame([trade("A", qty=100), trade("B", qty=50)])
    broker = pd.DataFrame([trade("A", qty=100), trade("B", qty=60)])

    breaks = find_mismatches(merge_trades(internal, broker))

    assert to_pairs(breaks) == {("B", "qty_mismatch")}


def test_price_mismatch():
    internal = pd.DataFrame([trade("A", price=50), trade("B", price=100)])
    broker = pd.DataFrame([trade("A", price=50), trade("B", price=101.50)])

    breaks = find_mismatches(merge_trades(internal, broker))

    assert to_pairs(breaks) == {("B", "price_mismatch")}


def test_side_mismatch():
    internal = pd.DataFrame([trade("A"), trade("B", side="BUY")])
    broker = pd.DataFrame([trade("A"), trade("B", side="SELL")])

    breaks = find_side_mismatches(merge_trades(internal, broker))

    assert to_pairs(breaks) == {("B", "side_mismatch")}
    assert to_pairs(reconcile(internal, broker)) == {("B", "side_mismatch")}


def test_missing_trades():
    internal = pd.DataFrame([trade("A"), trade("B")])
    broker = pd.DataFrame([trade("A"), trade("C")])

    breaks = find_missing(merge_trades(internal, broker))

    assert to_pairs(breaks) == {("B", "missing_at_broker"), ("C", "missing_internally")}


def test_price_exactly_at_tolerance():
    internal = pd.DataFrame([trade("A", price=100.00)])
    broker = pd.DataFrame([trade("A", price=100.01)])

    breaks = find_mismatches(merge_trades(internal, broker))

    assert to_pairs(breaks) == set()
