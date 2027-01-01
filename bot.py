"""Telegram bot poller for price-target commands.

Usage:
  TELEGRAM_BOT_TOKEN=... python bot.py

Commands (sent to the bot in Telegram):
  /pt TICKER PRICE    set/update price target (alert when price <= PRICE)
  /pt TICKER          show current price target
  /ptlist             list all price targets
  /ptclear TICKER     remove price target
"""

import json
import os
import sys
import urllib.parse
import urllib.request

from price_targets import format_target, load_targets, remove_target, upsert_target

POLL_TIMEOUT = 30


def send_telegram(token, chat_id, message):
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    data = urllib.parse.urlencode({"chat_id": chat_id, "text": message}).encode()
    req = urllib.request.Request(url, data=data)
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read())


def get_updates(token, offset=None, timeout=POLL_TIMEOUT):
    params = {"timeout": timeout}
    if offset is not None:
        params["offset"] = offset
    url = f"https://api.telegram.org/bot{token}/getUpdates?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url)
    with urllib.request.urlopen(req, timeout=timeout + 10) as resp:
        return json.loads(resp.read())


def set_commands(token):
    url = f"https://api.telegram.org/bot{token}/setMyCommands"
    commands = [
        {"command": "pt", "description": "Set/show PT: /pt TICKER PRICE"},
        {"command": "ptlist", "description": "List all price targets"},
        {"command": "ptclear", "description": "Clear PT: /ptclear TICKER"},
    ]
    data = urllib.parse.urlencode({"commands": json.dumps(commands)}).encode()
    req = urllib.request.Request(url, data=data)
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read())


def handle_command(text, targets_path="price_targets.csv"):
    """Handle a bot command and return (reply_text, updated)."""
    parts = text.strip().split()
    if not parts:
        return None, False
    cmd = parts[0].lower().split("@")[0]

    if cmd == "/ptlist":
        targets = load_targets(targets_path)
        if not targets:
            return "No price targets set.", False
        lines = ["Price targets (alert when price <= target):"]
        for ticker, target in sorted(targets.items()):
            lines.append(f"{ticker}: {format_target(target)}")
        return "\n".join(lines), False

    if cmd == "/ptclear":
        if len(parts) != 2:
            return "Usage: /ptclear TICKER", False
        ticker = parts[1].upper()
        targets = load_targets(targets_path)
        if ticker not in targets:
            return f"No price target set for {ticker}.", False
        remove_target(ticker, targets_path)
        return f"Cleared price target for {ticker}.", True

    if cmd == "/pt":
        if len(parts) == 2:
            ticker = parts[1].upper()
            targets = load_targets(targets_path)
            target = targets.get(ticker)
            if target is None:
                return f"No price target set for {ticker}.", False
            return f"{ticker} PT below: {format_target(target)}", False
        if len(parts) == 3:
            ticker = parts[1].upper()
            try:
                target = float(parts[2].lstrip("$"))
            except ValueError:
                return f"Invalid price: {parts[2]!r}", False
            if target <= 0:
                return "Price target must be > 0.", False
            upsert_target(ticker, target, targets_path)
            return f"Set {ticker} price target: alert when price <= ${target:.2f}", True
        return "Usage: /pt TICKER PRICE  or  /pt TICKER  or  /ptlist", False

    return None, False


def main():
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    if not token:
        print("TELEGRAM_BOT_TOKEN not set", file=sys.stderr)
        return 1

    try:
        result = set_commands(token)
        if result.get("ok"):
            print("Telegram commands registered")
        else:
            print(f"command registration warning: {result}", file=sys.stderr)
    except Exception as e:
        print(f"command registration warning: {e}", file=sys.stderr)

    print("Price-target bot polling... (Ctrl+C to stop)")
    offset = None
    while True:
        try:
            result = get_updates(token, offset=offset)
        except Exception as e:
            print(f"poll error: {e}", file=sys.stderr)
            continue
        for update in result.get("result", []):
            offset = update["update_id"] + 1
            msg = update.get("message") or {}
            text = msg.get("text") or ""
            chat = msg.get("chat") or {}
            chat_id = chat.get("id")
            if not chat_id or not text.startswith("/"):
                continue
            reply, _ = handle_command(text)
            if reply:
                try:
                    send_telegram(token, chat_id, reply)
                except Exception as e:
                    print(f"send error: {e}", file=sys.stderr)


if __name__ == "__main__":
    sys.exit(main())
