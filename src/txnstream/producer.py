"""Generate synthetic payment events and publish them to Kafka.

A small share of the events is deliberately malformed or duplicated so that the
validation, dead-letter and idempotency paths can be seen working.
"""
import argparse
import json
import logging
import random
import time
import uuid
from datetime import datetime, timedelta, timezone

from confluent_kafka import Producer

from .config import Settings

log = logging.getLogger("txnstream.producer")

CATEGORIES = ["groceries", "fuel", "airtime", "utilities", "transport", "restaurants", "education"]
CHANNELS = ["mobile", "pos", "web", "agent"]
CURRENCIES = ["USD", "ZWG", "ZAR"]
CURRENCY_WEIGHTS = [0.6, 0.35, 0.05]


def new_transaction(rng, now, accounts):
    amount = max(0.5, round(rng.lognormvariate(3.0, 1.0), 2))
    if rng.random() < 0.01:  # occasional unusually large payment
        amount = round(amount * 40, 2)
    delay = timedelta(seconds=rng.uniform(0, 3))
    if rng.random() < 0.02:  # occasional late-arriving event
        delay = timedelta(minutes=rng.uniform(5, 15))
    return {
        "txn_id": str(uuid.UUID(int=rng.getrandbits(128))),
        "account_id": rng.choice(accounts),
        "amount": amount,
        "currency": rng.choices(CURRENCIES, CURRENCY_WEIGHTS)[0],
        "merchant_category": rng.choice(CATEGORIES),
        "channel": rng.choice(CHANNELS),
        "event_time": (now - delay).isoformat(),
    }


def corrupt(rng, record):
    """Return the bytes of a deliberately broken version of the record."""
    kind = rng.choice(["missing_field", "negative_amount", "bad_currency", "bad_timestamp", "not_json"])
    if kind == "not_json":
        return b"{this is not valid json"
    broken = dict(record)
    if kind == "missing_field":
        broken.pop(rng.choice(["account_id", "amount", "event_time"]))
    elif kind == "negative_amount":
        broken["amount"] = -abs(broken["amount"])
    elif kind == "bad_currency":
        broken["currency"] = "XXX"
    else:
        broken["event_time"] = "yesterday-ish"
    return json.dumps(broken).encode("utf-8")


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--count", type=int, default=1000)
    parser.add_argument("--rate", type=float, default=50, help="events per second")
    parser.add_argument("--bad-ratio", type=float, default=0.05)
    parser.add_argument("--dup-ratio", type=float, default=0.02)
    parser.add_argument("--accounts", type=int, default=200)
    parser.add_argument("--seed", type=int, default=None)
    args = parser.parse_args()

    cfg = Settings()
    rng = random.Random(args.seed)
    accounts = [f"ACC{i:05d}" for i in range(1, args.accounts + 1)]
    producer = Producer(
        {
            "bootstrap.servers": cfg.bootstrap_servers,
            "acks": "all",
            "enable.idempotence": True,
            "linger.ms": 20,
        }
    )
    failures = 0

    def on_delivery(err, msg):
        nonlocal failures
        if err is not None:
            failures += 1
            log.error("delivery failed: %s", err)

    last_valid = None
    for i in range(args.count):
        record = new_transaction(rng, datetime.now(timezone.utc), accounts)
        if last_valid is not None and rng.random() < args.dup_ratio:
            record = last_valid  # re-send an earlier event: same txn_id
        else:
            last_valid = record

        if rng.random() < args.bad_ratio:
            payload = corrupt(rng, record)
        else:
            payload = json.dumps(record).encode("utf-8")

        # The key is the account id, so one account's events stay in order on one partition.
        producer.produce(cfg.topic, key=record["account_id"].encode(), value=payload, on_delivery=on_delivery)
        producer.poll(0)
        if args.rate > 0:
            time.sleep(1.0 / args.rate)
        if (i + 1) % 500 == 0:
            log.info("sent %s events", i + 1)

    producer.flush(30)
    log.info("done: %s events sent, %s delivery failures", args.count, failures)


if __name__ == "__main__":
    main()
