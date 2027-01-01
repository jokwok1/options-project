"""Price target storage (CSV) and helpers."""

import csv
import os

TARGETS_FILE = "price_targets.csv"
FIELDS = ["ticker", "target_below"]


def load_targets(path=TARGETS_FILE):
    """Return {TICKER: target_below_float} from CSV. Missing/invalid rows skipped."""
    targets = {}
    if not os.path.exists(path):
        return targets
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            ticker = (row.get("ticker") or "").strip().upper()
            raw = (row.get("target_below") or "").strip()
            if not ticker or not raw:
                continue
            try:
                targets[ticker] = float(raw)
            except ValueError:
                continue
    return targets


def save_targets(targets, path=TARGETS_FILE):
    """Write {TICKER: target_below} to CSV, sorted by ticker."""
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        for ticker in sorted(targets):
            writer.writerow({"ticker": ticker, "target_below": targets[ticker]})


def upsert_target(ticker, target_below, path=TARGETS_FILE):
    """Set/update a ticker's target. Returns the updated targets dict."""
    ticker = ticker.strip().upper()
    target_below = float(target_below)
    targets = load_targets(path)
    targets[ticker] = target_below
    save_targets(targets, path)
    return targets


def remove_target(ticker, path=TARGETS_FILE):
    """Remove a ticker's target if present. Returns the updated targets dict."""
    ticker = ticker.strip().upper()
    targets = load_targets(path)
    targets.pop(ticker, None)
    save_targets(targets, path)
    return targets


def format_target(target_below):
    """Format a target price for display."""
    if target_below is None:
        return "—"
    return f"${target_below:.2f}"
