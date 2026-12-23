"""Feature preparation for ML.

Features are computed as of a given moment and only use events that happened at or
before it. This point-in-time rule prevents label leakage when the same logic is used
to build training data.
"""
from __future__ import annotations

from datetime import datetime, timedelta
from statistics import mean, pstdev
from typing import Iterable

from .schema import Transaction


def compute_account_features(
    transactions: Iterable[Transaction],
    as_of: datetime,
    window: timedelta = timedelta(hours=24),
) -> dict[str, dict]:
    start = as_of - window
    grouped: dict[str, list[Transaction]] = {}
    for txn in transactions:
        if start < txn.event_time <= as_of:
            grouped.setdefault(txn.account_id, []).append(txn)

    features = {}
    for account_id, txns in grouped.items():
        amounts = [float(t.amount) for t in txns]
        night = sum(1 for t in txns if t.event_time.hour < 5)  # 00:00 to 04:59 UTC
        features[account_id] = {
            "txn_count": len(txns),
            "total_amount": round(sum(amounts), 2),
            "avg_amount": round(mean(amounts), 2),
            "max_amount": round(max(amounts), 2),
            "amount_std": round(pstdev(amounts), 2) if len(amounts) > 1 else 0.0,
            "distinct_categories": len({t.merchant_category for t in txns}),
            "night_txn_share": round(night / len(txns), 3),
        }
    return features
