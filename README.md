# Trade Reconciliation Bot

A Python tool that compares a firm's internal trade records against the broker's records and flags every mismatch ("break") for investigation.

## What the bot does

1. Takes in two lists of the same trades:
   - **Internal**: what the firm thinks it traded
   - **Broker**: what the broker says actually happened
2. Matches them up by `trade_id`.
3. Flags every mismatch (a "break"): a trade missing on one side, a wrong quantity, or a wrong price.
4. Reports the breaks so someone can investigate.

## Why it matters

If a firm thinks it bought 100 shares but the broker only bought 50, the firm's positions, P&L and risk numbers are all wrong. Ops teams do this check every morning, often by hand in Excel. This bot automates it.

## Trade data format

Each trade has these columns:

| Column     | Type              | Example    | Meaning |
|------------|-------------------|------------|---------|
| trade_id   | string            | T001       | Unique ID for the trade |
| trade_date | date (YYYY-MM-DD) | 2026-12-20 | Day the trade happened |
| ticker     | string            | MSFT       | Stock symbol traded |
| side       | string            | BUY / SELL | Whether it was bought or sold |
| qty        | int               | 10         | Number of shares bought/sold (always positive; `side` gives direction) |
| price      | float             | 300.00     | Price per share |

## Break types

The bot flags these mismatches between internal and broker records:

| Break              | Meaning |
|--------------------|---------|
| Missing at broker  | Trade is in our internal records but not in the broker's file |
| Missing internally | Trade is in the broker's file but not in our internal records |
| Quantity mismatch  | Same `trade_id`, but `qty` differs |
| Price mismatch     | Same `trade_id`, but `price` differs by more than a small tolerance |

## How to run

Needs Python 3.12 or newer. The commands are for macOS/Linux.

```bash
# 1. Get the code
git clone https://github.com/ishitajain2911/recon-bot.git
cd recon-bot

# 2. Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate

# 3. Install the requirements
pip install -r requirements.txt

# 4. Generate the sample data (data/ is not stored in git)
mkdir -p data
python src/generate_data.py

# 5. Run the bot
python src/reconcile.py

# 6. Run the tests
pytest
```

## Example output

The sample data has 20 internal trades with 7 breaks injected on purpose. The bot finds all 7:

```
  trade_id          break_type
0     T012   missing_at_broker
1     T016   missing_at_broker
2     T999  missing_internally
3     T003        qty_mismatch
4     T019        qty_mismatch
5     T001      price_mismatch
6     T013      price_mismatch
Match!
```

`Match!` means the breaks found are exactly the ones in the answer key.

## Design notes

- **Outer merge:** an inner merge keeps only trades found on both sides, so trades missing from one side would silently disappear. An outer merge keeps every trade, and pandas' `_merge` column shows which side each one came from.
- **Rounding to cents:** a price difference of exactly 1 cent is within tolerance. An edge-case test showed the bot was flagging it anyway, because `100.01 - 100.00` comes out as `0.010000000000005116` in floating point. I now round the difference to cents before comparing it to the tolerance.
- **Answer key:** the data generator records every break it injects. The key is used only to grade the results. The matching code never reads it, since real reconciliations don't come with one.
- **False alarms:** one trade (T015) has a 0.001 price difference that is deliberately not in the answer key. It checks that the bot ignores tiny rounding differences instead of reporting them as breaks.

## Status

- **Phase 1 (done):** break detection, checked by a pytest suite.
- **Phase 2 (next):** load trades from Postgres and write the breaks to an Excel report.
