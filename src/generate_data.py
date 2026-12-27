import numpy as np
import pandas as pd

TICKERS = ["AAPL", "MSFT", "GOOG", "TSLA", "NVDA"]

BASE_PRICES = {
    "AAPL": 190.0,
    "MSFT": 450.0,
    "GOOG": 260.0,
    "TSLA": 350.0,
    "NVDA": 180.0,
}


def make_clean_trades(n: int, rng: np.random.Generator) -> pd.DataFrame:
    """Return n made-up trades with the README's 6 columns."""
    trade_ids = [f"T{i:03d}" for i in range(1, n + 1)]
    trade_date = "2026-12-20"
    tickers = rng.choice(TICKERS, size=n)
    sides = rng.choice(["BUY", "SELL"], size=n)
    qtys = rng.integers(1, 501, size=n)
    prices = [
        round(BASE_PRICES[t] * (1 + rng.uniform(-0.02, 0.02)), 2) for t in tickers
    ]

    return pd.DataFrame(
        {
            "trade_id": trade_ids,
            "trade_date": trade_date,
            "ticker": tickers,
            "side": sides,
            "qty": qtys,
            "price": prices,
        }
    )


def inject_breaks(internal: pd.DataFrame, rng: np.random.Generator):
    """Copy internal → broker, add known breaks. Return (broker, answer_key)."""
    broker = internal.copy()
    answer_key = []  # list of dicts: {"trade_id": ..., "break_type": ...}

    # 1. Pick 8 DIFFERENT trade_ids to mess with (2 + 2 + 2 + 1 + 1)
    picked = rng.choice(internal["trade_id"], size=8, replace=False)
    missing_ids = picked[0:2]
    qty_ids = picked[2:4]
    price_ids = picked[4:6]
    nudge_id = picked[6]
    side_id = picked[7]

    # 2. Missing at broker: delete those rows from broker
    broker = broker[~broker["trade_id"].isin(missing_ids)]
    for tid in missing_ids:
        answer_key.append({"trade_id": tid, "break_type": "missing_at_broker"})

    # 3. Quantity mismatch: change qty on those rows
    mask = broker["trade_id"].isin(qty_ids)
    broker.loc[mask, "qty"] = broker.loc[mask, "qty"] + 10
    for tid in qty_ids:
        answer_key.append({"trade_id": tid, "break_type": "qty_mismatch"})

    # 4. Price mismatch
    mask = broker["trade_id"].isin(price_ids)
    broker.loc[mask, "price"] = broker.loc[mask, "price"] + 1.50
    for tid in price_ids:
        answer_key.append({"trade_id": tid, "break_type": "price_mismatch"})

    # 5. Tiny nudge
    mask = broker["trade_id"] == (nudge_id)
    broker.loc[mask, "price"] = broker.loc[mask, "price"] + 0.001

    # 6. Missing internally
    new_row = {
        "trade_id": "T999",
        "trade_date": "2026-12-20",
        "ticker": "MSFT",
        "side": "BUY",
        "qty": 100,
        "price": 450.0,
    }
    

    broker = pd.concat([broker, pd.DataFrame([new_row])], ignore_index=True)
    answer_key.append({"trade_id": "T999", "break_type": "missing_internally"})

    # 7. side mismatch
    mask = broker["trade_id"] == side_id
    sides = {"BUY": "SELL", "SELL": "BUY"}
    broker.loc[mask, "side"] = broker.loc[mask, "side"].map(sides)
    answer_key.append({"trade_id": side_id, "break_type": "side_mismatch"})

    return broker, pd.DataFrame(answer_key)


if __name__ == "__main__":
    rng = np.random.default_rng(42)
    internal = make_clean_trades(20, rng)
    broker, answer_key = inject_breaks(internal, rng)
    print(internal)
    print(broker)
    print(answer_key)
    internal.to_csv("data/internal.csv", index=False)
    broker.to_csv("data/broker.csv", index=False)
    answer_key.to_csv("data/answer_key.csv", index=False)
