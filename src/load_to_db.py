import pandas as pd
from sqlalchemy import create_engine, text

DB_URL = "postgresql+psycopg://localhost:5432/recon_bot"


def load_csv_to_table(path: str, table: str, engine) -> int:
    """Replace the contents of one table with one CSV. Returns the number of rows."""
    df = pd.read_csv(path, parse_dates=["trade_date"])  # which column is a date?

    with engine.begin() as conn:
        conn.execute(text(f"TRUNCATE {table}"))
        df.to_sql(table, conn, if_exists="append", index=False)

    return len(df)


if __name__ == "__main__":
    engine = create_engine(DB_URL)
    n = load_csv_to_table("data/internal.csv", "internal_trades", engine)
    print(f"internal_trades: {n} rows")

    m = load_csv_to_table("data/broker.csv", "broker_trades", engine)
    print(f"broker_trades: {m} rows")
