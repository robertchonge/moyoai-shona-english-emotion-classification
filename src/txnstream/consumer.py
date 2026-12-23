"""Consume transactions from Kafka, validate them and load them into Postgres.

Delivery model: at-least-once from Kafka, made effectively-once in the database by an
idempotent insert (ON CONFLICT DO NOTHING). Offsets are committed manually, and only
after the database write and the dead-letter flush have succeeded. If the database
write fails, the process stops; on restart it resumes from the last committed offset.
"""
import json
import logging
import signal
import time
from collections import Counter

from confluent_kafka import Consumer, KafkaError, KafkaException, Producer

from .config import Settings
from .db import connect, insert_batch
from .dlq import build_dlq_payload
from .schema import validate

log = logging.getLogger("txnstream.consumer")


def process_message(msg):
    """Return (transaction, errors) for one Kafka message."""
    try:
        record = json.loads(msg.value())
    except (TypeError, ValueError):
        return None, ["payload is not valid JSON"]
    return validate(record)


def total_lag(consumer):
    """Messages still to be consumed, summed over the assigned partitions."""
    partitions = consumer.assignment()
    if not partitions:
        return 0
    lag = 0
    for tp in consumer.committed(partitions, timeout=5):
        low, high = consumer.get_watermark_offsets(tp, timeout=5)
        start = tp.offset if tp.offset >= 0 else low
        lag += max(high - start, 0)
    return lag


def run():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
    cfg = Settings()
    conn = connect(cfg.db_dsn)
    consumer = Consumer(
        {
            "bootstrap.servers": cfg.bootstrap_servers,
            "group.id": cfg.group_id,
            "enable.auto.commit": False,
            "auto.offset.reset": "earliest",
        }
    )
    dlq = Producer({"bootstrap.servers": cfg.bootstrap_servers, "acks": "all", "enable.idempotence": True})
    consumer.subscribe([cfg.topic])

    running = True

    def stop(signum, frame):
        nonlocal running
        log.info("shutdown requested, finishing the current batch")
        running = False

    signal.signal(signal.SIGINT, stop)
    signal.signal(signal.SIGTERM, stop)

    stats = Counter()
    last_report = time.monotonic()
    try:
        while running:
            batch = consumer.consume(num_messages=cfg.batch_size, timeout=1.0)
            valid, handled = [], 0

            for msg in batch:
                if msg.error():
                    if msg.error().code() != KafkaError._PARTITION_EOF:
                        log.error("consumer error: %s", msg.error())
                    continue
                handled += 1
                txn, errors = process_message(msg)
                if txn is None:
                    stats["invalid"] += 1
                    payload = build_dlq_payload(msg.value(), errors, msg.topic(), msg.partition(), msg.offset())
                    dlq.produce(cfg.dlq_topic, key=msg.key(), value=json.dumps(payload).encode("utf-8"))
                    dlq.poll(0)
                else:
                    valid.append(txn)

            if valid:
                inserted = insert_batch(conn, valid)
                stats["inserted"] += inserted
                stats["duplicates"] += len(valid) - inserted
            if handled:
                stats["read"] += handled
                dlq.flush(10)
                consumer.commit(asynchronous=False)  # only after the sink and DLQ succeeded

            if time.monotonic() - last_report >= cfg.metrics_interval_s:
                last_report = time.monotonic()
                try:
                    lag = total_lag(consumer)
                except KafkaException as exc:
                    lag = f"unavailable ({exc})"
                log.info(
                    "read=%s inserted=%s duplicates=%s invalid=%s lag=%s",
                    stats["read"], stats["inserted"], stats["duplicates"], stats["invalid"], lag,
                )
    finally:
        log.info("closing consumer")
        consumer.close()
        dlq.flush(10)
        conn.close()


if __name__ == "__main__":
    run()
