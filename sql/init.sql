CREATE TABLE IF NOT EXISTS transactions (
    txn_id            TEXT PRIMARY KEY,
    account_id        TEXT          NOT NULL,
    amount            NUMERIC(14,2) NOT NULL CHECK (amount > 0),
    currency          CHAR(3)       NOT NULL,
    merchant_category TEXT          NOT NULL,
    channel           TEXT          NOT NULL,
    event_time        TIMESTAMPTZ   NOT NULL,
    ingested_at       TIMESTAMPTZ   NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_txn_account_time ON transactions (account_id, event_time);
CREATE INDEX IF NOT EXISTS idx_txn_ingested ON transactions (ingested_at);

-- Rolling 24 hour features per account, ready to join onto model inputs.
CREATE OR REPLACE VIEW v_account_features_24h AS
SELECT
    account_id,
    COUNT(*)                      AS txn_count,
    SUM(amount)                   AS total_amount,
    AVG(amount)::NUMERIC(14,2)    AS avg_amount,
    MAX(amount)                   AS max_amount,
    COUNT(DISTINCT merchant_category) AS distinct_categories
FROM transactions
WHERE event_time > now() - INTERVAL '24 hours'
GROUP BY account_id;
