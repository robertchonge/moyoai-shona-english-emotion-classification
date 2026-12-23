"""Exit with a non-zero status when the newest loaded record is too old.

Run it from cron or a CI job to turn "no data is arriving" into an alert.
"""
import argparse
import sys

from .config import Settings
from .db import connect


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-age-seconds", type=int, default=300)
    args = parser.parse_args()

    conn = connect(Settings().db_dsn)
    with conn.cursor() as cur:
        cur.execute("SELECT EXTRACT(EPOCH FROM (now() - max(ingested_at))) FROM transactions")
        (age,) = cur.fetchone()
    conn.close()

    if age is None:
        print("FAIL: the transactions table is empty")
        sys.exit(1)
    age = float(age)
    if age > args.max_age_seconds:
        print(f"FAIL: newest record is {age:.0f}s old (limit {args.max_age_seconds}s)")
        sys.exit(1)
    print(f"OK: newest record is {age:.0f}s old")


if __name__ == "__main__":
    main()
