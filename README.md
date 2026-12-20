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

## Status

🚧 In progress: project setup done.
