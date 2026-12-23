# Kafka transaction stream pipeline

A small, runnable streaming data pipeline: synthetic payment events go into Kafka, a consumer validates them and loads them into PostgreSQL, bad records are sent to a dead-letter topic, and the clean data is turned into per-account features for ML.

I built it to practise the parts of streaming data engineering that matter in production: ordering, delivery guarantees, idempotent loads, data quality, monitoring and point-in-time features. The data is synthetic, so nothing here reflects real customers or a real payment system.

## Architecture

```mermaid
flowchart LR
  P[Producer<br/>synthetic payments] -->|key = account_id| T[(Kafka topic<br/>transactions<br/>3 partitions)]
  T --> C[Consumer<br/>validate and batch]
  C -->|valid: idempotent insert| DB[(PostgreSQL<br/>transactions)]
  C -->|invalid| D[(Kafka topic<br/>transactions.dlq)]
  DB --> V[SQL view<br/>24h account features]
  DB --> E[export_features.py<br/>point-in-time CSV]
  DB --> F[check_freshness.py<br/>freshness alert]
```

## Design decisions

| Concern | Decision | Why |
| --- | --- | --- |
| Ordering | The message key is `account_id` | Kafka orders messages only within a partition, so one account's events stay in order |
| Durability | Producer uses `acks=all` and `enable.idempotence=true` | Retries cannot create duplicates and writes survive a broker failure |
| Delivery | Offsets are committed manually, after the database write and DLQ flush | A crash replays messages instead of losing them (at-least-once) |
| Duplicates | `INSERT ... ON CONFLICT (txn_id) DO NOTHING` | Replays and re-sent events do not create duplicate rows, so results are effectively once |
| Data quality | `schema.py` checks fields, types, amount range, currency, channel and timestamps | Bad records are caught at the door, not found later in reports |
| Bad records | Rejected messages go to `transactions.dlq` with reasons and their source offset | Nothing is silently dropped and failures can be inspected or replayed |
| Failures | If the database write fails, the consumer stops and resumes from the last commit | Simple, safe behaviour; a supervisor such as Docker or systemd restarts it |
| Monitoring | The consumer logs read, inserted, duplicate and invalid counts plus consumer lag | Growing lag shows the consumer is falling behind |
| Freshness | `check_freshness.py` exits non-zero when data is older than a limit | Catches silent upstream outages that logs alone would not |
| ML features | `features.py` only uses events at or before the `as_of` time | Point-in-time correctness avoids leaking the future into training data |

## Run it locally

You need Docker, Docker Compose and Python 3.10 or newer.

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt

docker compose up -d                       # Kafka (KRaft mode) and PostgreSQL
PYTHONPATH=src python -m txnstream.create_topics

# terminal 1: start the consumer
PYTHONPATH=src python -m txnstream.consumer

# terminal 2: send 2,000 events, roughly 5% malformed and 2% duplicated
PYTHONPATH=src python -m txnstream.producer --count 2000 --rate 100
```

`make up`, `make topics`, `make consume`, `make produce`, `make freshness`, `make features`, `make test` and `make down` wrap the same commands.

### What you should see

The consumer logs a line every 10 seconds, for example `read=2000 inserted=1850 duplicates=45 invalid=105 lag=0`. Exact numbers vary because the generator is random; use `--seed 42` to repeat a run.

Inspect the results:

```bash
docker exec -it txn-postgres psql -U pipeline -d pipeline \
  -c "SELECT count(*) FROM transactions;" \
  -c "SELECT * FROM v_account_features_24h ORDER BY txn_count DESC LIMIT 5;"

docker exec -it txn-kafka /opt/kafka/bin/kafka-console-consumer.sh \
  --bootstrap-server localhost:9092 --topic transactions.dlq --from-beginning --max-messages 3

PYTHONPATH=src python -m txnstream.check_freshness --max-age-seconds 300
PYTHONPATH=src python -m txnstream.export_features --out features.csv
```

Try breaking things on purpose: stop the consumer, produce more events and watch the lag grow, then restart it and watch it catch up with no duplicates.

## Tests

```bash
python -m pytest -q
```

The unit tests cover validation rules, feature computation (including the point-in-time rule), retry with backoff and the dead-letter payload. These parts are pure Python, so the tests need neither Kafka nor a database. The end-to-end flow is run with the commands above.

## Project layout

```
src/txnstream/
  schema.py           validation rules and the Transaction type
  features.py         point-in-time feature computation
  producer.py         synthetic event generator (with bad and duplicate events)
  consumer.py         consume, validate, load, dead-letter, commit offsets, lag
  db.py               idempotent batch insert and connection retry
  dlq.py              dead-letter payload builder
  retry.py            exponential backoff helper
  create_topics.py    creates the two topics
  check_freshness.py  freshness check for alerting
  export_features.py  CSV export of features as of a chosen time
sql/init.sql          table, indexes and the 24 hour feature view
tests/                unit tests
```

## Limitations and next steps

- Messages are JSON. A schema registry with Avro or Protobuf would enforce compatibility between producers and consumers.
- One consumer process and a single-broker Kafka suit local work. Production needs replication factor 3, more than one consumer in the group and partition counts sized for the expected load.
- Dead-lettered messages can repeat after a crash, because the DLQ is at-least-once too.
- Next: Spark Structured Streaming or Flink for windowed aggregations, Prometheus and Grafana for lag and throughput dashboards, and a model-scoring service that reads the features.

## Licence

MIT. See `LICENSE`.
