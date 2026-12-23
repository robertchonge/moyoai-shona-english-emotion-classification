"""Validation of incoming transaction events.

Validation is a pure function so it can be unit tested without Kafka or a database.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation

ALLOWED_CURRENCIES = {"USD", "ZWG", "ZAR"}
ALLOWED_CHANNELS = {"mobile", "pos", "web", "agent"}
MAX_AMOUNT = Decimal("50000")
MAX_FUTURE_SKEW = timedelta(minutes=5)
MAX_ID_LENGTH = 64
REQUIRED_FIELDS = (
    "txn_id",
    "account_id",
    "amount",
    "currency",
    "merchant_category",
    "channel",
    "event_time",
)


@dataclass(frozen=True)
class Transaction:
    txn_id: str
    account_id: str
    amount: Decimal
    currency: str
    merchant_category: str
    channel: str
    event_time: datetime  # always timezone-aware, in UTC


def parse_event_time(value) -> datetime:
    """Parse an ISO 8601 timestamp and return it as an aware UTC datetime."""
    if not isinstance(value, str):
        raise ValueError("event_time must be a string")
    text = value.strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    parsed = datetime.fromisoformat(text)
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def _parse_amount(value) -> Decimal:
    if isinstance(value, bool):
        raise ValueError("amount must be numeric")
    try:
        amount = Decimal(str(value))
    except InvalidOperation as exc:
        raise ValueError("amount must be numeric") from exc
    if not amount.is_finite():
        raise ValueError("amount must be finite")
    return amount


def validate(record, now: datetime | None = None):
    """Validate one decoded JSON record.

    Returns (Transaction, []) when the record is valid, otherwise (None, [reasons]).
    """
    if not isinstance(record, dict):
        return None, ["payload is not a JSON object"]

    errors = [
        f"missing field: {name}"
        for name in REQUIRED_FIELDS
        if record.get(name) in (None, "")
    ]
    if errors:
        return None, errors

    for name in ("txn_id", "account_id", "merchant_category"):
        value = record[name]
        if not isinstance(value, str) or len(value) > MAX_ID_LENGTH:
            errors.append(f"{name} must be a string of at most {MAX_ID_LENGTH} characters")

    amount = None
    try:
        amount = _parse_amount(record["amount"])
        if amount <= 0:
            errors.append("amount must be greater than zero")
        elif amount > MAX_AMOUNT:
            errors.append(f"amount exceeds the limit of {MAX_AMOUNT}")
    except ValueError as exc:
        errors.append(str(exc))

    if record["currency"] not in ALLOWED_CURRENCIES:
        errors.append(f"unsupported currency: {record['currency']}")
    if record["channel"] not in ALLOWED_CHANNELS:
        errors.append(f"unsupported channel: {record['channel']}")

    event_time = None
    try:
        event_time = parse_event_time(record["event_time"])
        reference = now or datetime.now(timezone.utc)
        if event_time > reference + MAX_FUTURE_SKEW:
            errors.append("event_time is in the future")
    except ValueError:
        errors.append("event_time is not a valid ISO 8601 timestamp")

    if errors:
        return None, errors

    return (
        Transaction(
            txn_id=record["txn_id"],
            account_id=record["account_id"],
            amount=amount,
            currency=record["currency"],
            merchant_category=record["merchant_category"],
            channel=record["channel"],
            event_time=event_time,
        ),
        [],
    )
