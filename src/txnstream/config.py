import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    """Runtime settings, read from environment variables with local defaults."""

    bootstrap_servers: str = os.getenv("KAFKA_BOOTSTRAP", "localhost:9092")
    topic: str = os.getenv("TXN_TOPIC", "transactions")
    dlq_topic: str = os.getenv("TXN_DLQ_TOPIC", "transactions.dlq")
    group_id: str = os.getenv("CONSUMER_GROUP", "txn-loader")
    batch_size: int = int(os.getenv("BATCH_SIZE", "100"))
    metrics_interval_s: int = int(os.getenv("METRICS_INTERVAL_S", "10"))
    db_dsn: str = os.getenv(
        "DATABASE_URL", "postgresql://pipeline:pipeline@localhost:5432/pipeline"
    )
