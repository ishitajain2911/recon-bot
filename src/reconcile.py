import pandas as pd 

def load_trades(path: str) -> pd.DataFrame:
    """Read one trades CSV."""

    df = pd.read_csv(path)
    return df
 


def merge_trades(internal: pd.DataFrame, broker: pd.DataFrame) -> pd.DataFrame:
    """Outer-merge on trade_id so every trade from either side appears once.""" 
    merged=pd.merge(internal,broker,how="outer",on="trade_id",indicator=True,suffixes=("_int", "_brk"))
    return merged


def find_missing(merged: pd.DataFrame) -> pd.DataFrame:
    """Return a DataFrame with columns trade_id, break_type for missing trades."""
    mask= merged["_merge"]=="left_only"

    left=merged.loc[mask,["trade_id"]].copy()
    left["break_type"]="missing_at_broker"

    mask=merged["_merge"]=="right_only"

    right=merged.loc[mask,["trade_id"]].copy()
    right["break_type"]="missing_internally"

    result=pd.concat([left,right], ignore_index=True)
    return result


   

if __name__ == "__main__":
    internal = load_trades("data/internal.csv")
    broker = load_trades("data/broker.csv")
    merged = merge_trades(internal, broker)
    breaks = find_missing(merged)
    print(breaks)

    answer_key = pd.read_csv("data/answer_key.csv")
    missing_types = ["missing_at_broker", "missing_internally"]
    expected = answer_key[answer_key["break_type"].isin(missing_types)]         

    # compare as sets of (trade_id, break_type) pairs, because order doesn't matter
    found_set = set(zip(breaks["trade_id"], breaks["break_type"]))
    expected_set = set(zip(expected["trade_id"], expected["break_type"]))

    print("Match!" if found_set == expected_set else f"MISMATCH\nmissed: {expected_set - found_set}\nextra: {found_set - expected_set}")
