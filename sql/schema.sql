
DROP TABLE IF EXISTS internal_trades;
DROP TABLE IF EXISTS broker_trades;



CREATE TABLE internal_trades (
    trade_id    TEXT PRIMARY KEY,
    trade_date  DATE NOT NULL,
    ticker      TEXT NOT NULL,
    side        TEXT NOT NULL CHECK (side IN ('BUY', 'SELL')),
    qty         INT NOT NULL CHECK (qty > 0),
    price       NUMERIC(10,4) NOT NULL
);

CREATE TABLE broker_trades (
    trade_id    TEXT PRIMARY KEY,
    trade_date  DATE NOT NULL,
    ticker      TEXT NOT NULL,
    side        TEXT NOT NULL CHECK (side IN ('BUY', 'SELL')),
    qty         INT NOT NULL CHECK (qty > 0),
    price       NUMERIC(10,4) NOT NULL
);

