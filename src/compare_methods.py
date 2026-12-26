from pathlib import Path


import pandas as pd
from sqlalchemy import create_engine, text

from load_to_db import DB_URL
from reconcile import load_trades, reconcile


def find_breaks_sql(engine) -> pd.DataFrame:
    """Run sql/find_breaks.sql and return its breaks."""
    query = Path("sql/find_breaks.sql").read_text()
    return pd.read_sql(text(query), engine)


if __name__ == "__main__":
    engine = create_engine(DB_URL)

    sql_breaks = find_breaks_sql(engine)
    pandas_breaks = reconcile(
        load_trades("data/internal.csv"), load_trades("data/broker.csv")
    )

    # turn each table into a set of (trade_id, break_type) pairs
    sql_set = set(zip(sql_breaks["trade_id"], sql_breaks["break_type"]))
    pandas_set = set(zip(pandas_breaks["trade_id"], pandas_breaks["break_type"]))

    print(f"SQL: {len(sql_set)} breaks, pandas: {len(pandas_set)} breaks")
    print(
        "Both methods agree!"
        if sql_set == pandas_set
        else f"DIFFERENT: {sql_set ^ pandas_set}"
    )
