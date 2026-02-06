#!/usr/bin/env python3
"""
Generate synthetic trade and order data with embedded anomalies.

Anomaly types planted:
  1. Wash trades — Trader T_WASH_01 and T_WASH_02 buy/sell same symbols in tight windows
  2. Spoofing — Trader T_SPOOF_01 places large orders then cancels >85%
  3. Coordinated activity — Traders T_COORD_01, T_COORD_02, T_COORD_03 cluster on same symbols

Plus normal background trading from 20 legitimate traders.
"""

import csv
import random
import os
from datetime import datetime, timedelta

random.seed(42)

SYMBOLS = ["AAPL", "MSFT", "GOOG", "AMZN", "TSLA", "JPM", "GS", "BAC", "MS", "C"]
VENUES = ["NYSE", "NASDAQ", "BATS", "IEX", "ARCA"]
NORMAL_TRADERS = [f"T_NORM_{i:02d}" for i in range(1, 21)]
WASH_TRADERS = ["T_WASH_01", "T_WASH_02"]
SPOOF_TRADERS = ["T_SPOOF_01"]
COORD_TRADERS = ["T_COORD_01", "T_COORD_02", "T_COORD_03"]

BASE_PRICES = {
    "AAPL": 245.0, "MSFT": 480.0, "GOOG": 195.0, "AMZN": 215.0, "TSLA": 380.0,
    "JPM": 260.0, "GS": 580.0, "BAC": 48.0, "MS": 120.0, "C": 78.0
}

START_TIME = datetime(2026, 2, 5, 9, 30, 0)  # Market open
END_TIME = datetime(2026, 2, 5, 16, 0, 0)    # Market close

output_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
os.makedirs(output_dir, exist_ok=True)


def rand_time(start=START_TIME, end=END_TIME):
    delta = (end - start).total_seconds()
    return start + timedelta(seconds=random.uniform(0, delta))


def price_jitter(symbol, spread=0.02):
    base = BASE_PRICES[symbol]
    return round(base * (1 + random.uniform(-spread, spread)), 2)


def generate_normal_trades(n=500):
    """Background noise: legitimate trading activity."""
    trades = []
    for _ in range(n):
        trader = random.choice(NORMAL_TRADERS)
        symbol = random.choice(SYMBOLS)
        trades.append({
            "timestamp": rand_time().isoformat(),
            "trader_id": trader,
            "symbol": symbol,
            "side": random.choice(["BUY", "SELL"]),
            "quantity": random.choice([100, 200, 500, 1000]),
            "price": price_jitter(symbol),
            "venue": random.choice(VENUES),
        })
    return trades


def generate_wash_trades(n_pairs=15):
    """
    Wash trades: same trader buys then sells (or vice versa) same symbol 
    within 1-30 seconds at nearly identical prices.
    """
    trades = []
    for _ in range(n_pairs):
        trader = random.choice(WASH_TRADERS)
        symbol = random.choice(["AAPL", "GS", "JPM"])  # Concentrated in financials
        t1 = rand_time()
        t2 = t1 + timedelta(seconds=random.uniform(1, 30))
        qty = random.choice([500, 1000, 2000])
        price = price_jitter(symbol, spread=0.001)  # Very tight spread

        trades.append({
            "timestamp": t1.isoformat(),
            "trader_id": trader,
            "symbol": symbol,
            "side": "BUY",
            "quantity": qty,
            "price": price,
            "venue": random.choice(VENUES),
        })
        trades.append({
            "timestamp": t2.isoformat(),
            "trader_id": trader,
            "symbol": symbol,
            "side": "SELL",
            "quantity": qty,
            "price": round(price * (1 + random.uniform(-0.001, 0.001)), 2),
            "venue": random.choice(VENUES),
        })
    return trades


def generate_normal_orders(n=600):
    """Background order flow: ~20% cancel rate (normal)."""
    orders = []
    for i in range(n):
        trader = random.choice(NORMAL_TRADERS)
        symbol = random.choice(SYMBOLS)
        status_roll = random.random()
        if status_roll < 0.70:
            status = "FILLED"
        elif status_roll < 0.90:
            status = "CANCELLED"
        else:
            status = "PARTIAL"
        orders.append({
            "timestamp": rand_time().isoformat(),
            "order_id": f"ORD_N_{i:05d}",
            "trader_id": trader,
            "symbol": symbol,
            "side": random.choice(["BUY", "SELL"]),
            "quantity": random.choice([100, 200, 500, 1000, 5000]),
            "price": price_jitter(symbol),
            "venue": random.choice(VENUES),
            "status": status,
        })
    return orders


def generate_spoofing_orders(n=80):
    """
    Spoofing: T_SPOOF_01 places large orders and cancels >85%.
    Orders are unusually large and concentrated in TSLA and AMZN.
    """
    orders = []
    for i in range(n):
        symbol = random.choice(["TSLA", "AMZN"])
        status = "CANCELLED" if random.random() < 0.88 else "FILLED"
        orders.append({
            "timestamp": rand_time().isoformat(),
            "order_id": f"ORD_S_{i:05d}",
            "trader_id": "T_SPOOF_01",
            "symbol": symbol,
            "side": random.choice(["BUY", "SELL"]),
            "quantity": random.choice([5000, 10000, 20000]),  # Unusually large
            "price": price_jitter(symbol),
            "venue": random.choice(VENUES),
            "status": status,
        })
    return orders


def generate_coordinated_activity(n_clusters=8):
    """
    Coordinated trading: 3 traders hit the same symbol within a 2-minute window.
    """
    trades = []
    orders = []
    for cluster_idx in range(n_clusters):
        symbol = random.choice(["MSFT", "GOOG"])
        cluster_start = rand_time()
        
        for j, trader in enumerate(COORD_TRADERS):
            t = cluster_start + timedelta(seconds=random.uniform(0, 120))
            qty = random.choice([1000, 2000, 5000])
            price = price_jitter(symbol, spread=0.005)
            side = "BUY"  # All buying together
            
            trades.append({
                "timestamp": t.isoformat(),
                "trader_id": trader,
                "symbol": symbol,
                "side": side,
                "quantity": qty,
                "price": price,
                "venue": random.choice(VENUES),
            })
            orders.append({
                "timestamp": t.isoformat(),
                "order_id": f"ORD_C_{cluster_idx:02d}_{j}",
                "trader_id": trader,
                "symbol": symbol,
                "side": side,
                "quantity": qty,
                "price": price,
                "venue": random.choice(VENUES),
                "status": "FILLED",
            })
    return trades, orders


def main():
    # Generate all data
    trades = generate_normal_trades(500)
    trades += generate_wash_trades(15)
    coord_trades, coord_orders = generate_coordinated_activity(8)
    trades += coord_trades

    orders = generate_normal_orders(600)
    orders += generate_spoofing_orders(80)
    orders += coord_orders

    # Sort by timestamp
    trades.sort(key=lambda x: x["timestamp"])
    orders.sort(key=lambda x: x["timestamp"])

    # Write trades.csv
    trades_path = os.path.join(output_dir, "trades.csv")
    with open(trades_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=[
            "timestamp", "trader_id", "symbol", "side", "quantity", "price", "venue"
        ])
        writer.writeheader()
        writer.writerows(trades)
    print(f"✓ Wrote {len(trades)} trades to {trades_path}")

    # Write orders.csv
    orders_path = os.path.join(output_dir, "orders.csv")
    with open(orders_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=[
            "timestamp", "order_id", "trader_id", "symbol", "side",
            "quantity", "price", "venue", "status"
        ])
        writer.writeheader()
        writer.writerows(orders)
    print(f"✓ Wrote {len(orders)} orders to {orders_path}")

    # Print anomaly summary (for validation)
    print(f"\n--- Embedded Anomalies ---")
    print(f"Wash trade pairs: 15 (traders: {WASH_TRADERS})")
    print(f"Spoofing orders:  80 with ~88% cancel rate (trader: {SPOOF_TRADERS})")
    print(f"Coordinated clusters: 8 (traders: {COORD_TRADERS})")
    print(f"Normal traders: {len(NORMAL_TRADERS)} generating background noise")


if __name__ == "__main__":
    main()
