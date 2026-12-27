import pandas as pd

# Dollars. A difference of exactly this much is NOT a break.
# Differences are rounded to cents first, so don't set this below 0.01.
PRICE_TOLERANCE = 0.01


def load_trades(path: str) -> pd.DataFrame:
    """Read one trades CSV."""

    df = pd.read_csv(path)
    return df


def merge_trades(internal: pd.DataFrame, broker: pd.DataFrame) -> pd.DataFrame:
    """Outer-merge on trade_id so every trade from either side appears once."""
    merged = pd.merge(
        internal,
        broker,
        how="outer",
        on="trade_id",
        indicator=True,
        suffixes=("_int", "_brk"),
    )
    return merged


def find_missing(merged: pd.DataFrame) -> pd.DataFrame:
    """Return a DataFrame with columns trade_id, break_type for missing trades."""
    mask = merged["_merge"] == "left_only"

    left = merged.loc[mask, ["trade_id"]].copy()
    left["break_type"] = "missing_at_broker"

    mask = merged["_merge"] == "right_only"

    right = merged.loc[mask, ["trade_id"]].copy()
    right["break_type"] = "missing_internally"

    result = pd.concat([left, right], ignore_index=True)
    return result


def find_mismatches(merged: pd.DataFrame) -> pd.DataFrame:
    """Return trade_id, break_type for qty/price mismatches on trades present on both sides."""

    mask = merged["_merge"] == "both"
    both = merged.loc[mask].copy()

    qty_mask = both["qty_int"] != both["qty_brk"]
    qty = both.loc[qty_mask, ["trade_id"]].copy()
    qty["break_type"] = "qty_mismatch"

    # price mismatch: prices differ by more than the tolerance
    price_mask = (both["price_int"] - both["price_brk"]).abs().round(
        2
    ) > PRICE_TOLERANCE
    price = both.loc[price_mask, ["trade_id"]].copy()
    price["break_type"] = "price_mismatch"

    result = pd.concat([qty, price], ignore_index=True)
    return result


def find_side_mismatches(merged: pd.DataFrame) -> pd.DataFrame:
    both = merged.loc[merged["_merge"] == "both"].copy()
    side_mask = both["side_int"] != both["side_brk"]
    result = both.loc[side_mask, ["trade_id"]].copy()
    result["break_type"] = "side_mismatch"
    return result


def reconcile(internal: pd.DataFrame, broker: pd.DataFrame) -> pd.DataFrame:
    """Return every break (trade_id, break_type) between the two tables."""
    merged = merge_trades(internal, broker)
    breaks = pd.concat(
        [find_missing(merged), find_mismatches(merged), find_side_mismatches(merged)],
        ignore_index=True,
    )
    return breaks


if __name__ == "__main__":
    internal = load_trades("data/internal.csv")
    broker = load_trades("data/broker.csv")
    breaks = reconcile(internal, broker)
    print(breaks)

    answer_key = pd.read_csv("data/answer_key.csv")
    expected_set = set(zip(answer_key["trade_id"], answer_key["break_type"]))

    # compare as sets of (trade_id, break_type) pairs, bc order doesn't matter
    found_set = set(zip(breaks["trade_id"], breaks["break_type"]))

    print(
        "Match!"
        if found_set == expected_set
        else f"MISMATCH\nmissed: {expected_set - found_set}\nextra: {found_set - expected_set}"
    )
