"""Export per-account features to CSV as of a chosen moment (point-in-time)."""
import argparse
import csv
from datetime import datetime, timedelta, timezone

from .config import Settings
from .db import connect
from .features import compute_account_features
from .schema import Transaction, parse_event_time

QUERY = """
SELECT txn_id, account_id, amount, currency, merchant_category, channel, event_time
FROM transactions
WHERE event_time > %s AND event_time <= %s
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--as-of", help="ISO timestamp, default: now (UTC)")
    parser.add_argument("--window-hours", type=int, default=24)
    parser.add_argument("--out", default="features.csv")
    args = parser.parse_args()

    as_of = parse_event_time(args.as_of) if args.as_of else datetime.now(timezone.utc)
    window = timedelta(hours=args.window_hours)

    conn = connect(Settings().db_dsn)
    with conn.cursor() as cur:
        cur.execute(QUERY, (as_of - window, as_of))
        txns = [Transaction(*row) for row in cur.fetchall()]
    conn.close()

    features = compute_account_features(txns, as_of, window)
    columns = ["account_id", "as_of", "txn_count", "total_amount", "avg_amount",
               "max_amount", "amount_std", "distinct_categories", "night_txn_share"]
    with open(args.out, "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        for account_id, values in sorted(features.items()):
            writer.writerow({"account_id": account_id, "as_of": as_of.isoformat(), **values})
    print(f"wrote {len(features)} accounts to {args.out}")


if __name__ == "__main__":
    main()
