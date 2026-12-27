
SELECT i.trade_id, 'missing_at_broker' AS break_type
FROM internal_trades i
FULL OUTER JOIN broker_trades b ON i.trade_id = b.trade_id
WHERE b.trade_id IS NULL

UNION ALL


SELECT b.trade_id, 'missing_internally' AS break_type
FROM internal_trades i
FULL OUTER JOIN broker_trades b ON i.trade_id = b.trade_id
WHERE i.trade_id IS NULL

UNION ALL

SELECT i.trade_id, 'qty_mismatch' AS break_type
FROM internal_trades i
INNER JOIN broker_trades b ON i.trade_id = b.trade_id
WHERE i.qty <> b.qty

UNION ALL


SELECT i.trade_id, 'side_mismatch' AS break_type
FROM internal_trades i
INNER JOIN broker_trades b ON i.trade_id = b.trade_id
WHERE i.side<>b.side

UNION ALL 

SELECT i.trade_id, 'price_mismatch' AS break_type
FROM internal_trades i
INNER JOIN broker_trades b ON i.trade_id = b.trade_id
WHERE ABS(i.price-b.price)>0.01
ORDER BY break_type, trade_id;

