from datetime import datetime, timezone


def build_dlq_payload(raw, errors, topic, partition, offset, failed_at=None):
    """Describe a rejected message so it can be inspected and replayed later."""
    if isinstance(raw, (bytes, bytearray)):
        raw = raw.decode("utf-8", errors="replace")
    return {
        "errors": list(errors),
        "source": {"topic": topic, "partition": partition, "offset": offset},
        "raw": raw,
        "failed_at": (failed_at or datetime.now(timezone.utc)).isoformat(),
    }
