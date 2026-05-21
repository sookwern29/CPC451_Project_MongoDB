#!/usr/bin/env python3
"""
run_queries.py – Execute the 4 Meaningful Analytical Queries
=============================================================
Usage:
  python run_queries.py --mode standalone
  python run_queries.py --mode docker

Results + timing are saved to  results_<mode>.json
"""

import argparse
import json
import sys
import time

from pymongo import MongoClient
from pymongo.errors import ConnectionFailure
from tabulate import tabulate

# ── Configuration ──────────────────────────────────────────────────────────────
DB_NAME    = "ecommerce_db"
COLLECTION = "orders"
PORTS      = {"standalone": 27017, "docker": 27018}
# ───────────────────────────────────────────────────────────────────────────────

# ══════════════════════════════════════════════════════════════════════════════
#  QUERY DEFINITIONS
# ══════════════════════════════════════════════════════════════════════════════

QUERIES = {

    # ── Q1 ────────────────────────────────────────────────────────────────────
    "Q1": {
        "name": "Top Revenue Product Categories",
        "description": (
            "Identifies the top 10 product categories and sub-categories by total revenue, "
            "enriched with profit margin, discount rate, and average unit price — revealing "
            "which product lines drive the most business value."
        ),
        "pipeline": [
            {"$group": {
                "_id":               {"category": "$category", "sub_category": "$sub_category"},
                "total_revenue":     {"$sum":  "$total_price_usd"},
                "total_profit":      {"$sum":  "$profit_usd"},
                "total_orders":      {"$sum":  1},
                "avg_profit_margin": {"$avg":  "$profit_margin_percent"},
                "avg_discount":      {"$avg":  "$discount_percent"},
                "avg_unit_price":    {"$avg":  "$unit_price_usd"},
            }},
            {"$sort": {"total_revenue": -1}},
            {"$limit": 10},
            {"$project": {
                "category":          "$_id.category",
                "sub_category":      "$_id.sub_category",
                "total_revenue":     {"$round": ["$total_revenue",     2]},
                "total_profit":      {"$round": ["$total_profit",      2]},
                "total_orders":      1,
                "avg_profit_margin": {"$round": ["$avg_profit_margin", 2]},
                "avg_discount":      {"$round": ["$avg_discount",      2]},
                "avg_unit_price":    {"$round": ["$avg_unit_price",    2]},
                "_id": 0,
            }},
        ],
        "headers": ["Category", "Sub-Category", "Total Revenue (USD)",
                    "Total Profit (USD)", "Orders", "Avg Margin (%)",
                    "Avg Discount (%)", "Avg Unit Price (USD)"],
        "row_keys": ["category", "sub_category", "total_revenue", "total_profit",
                     "total_orders", "avg_profit_margin", "avg_discount", "avg_unit_price"],
    },

    # ── Q2 ────────────────────────────────────────────────────────────────────
    "Q2": {
        "name": "Most Profitable Countries",
        "description": (
            "Ranks the top 10 countries by total profit, alongside revenue, "
            "profit margin, order count, and average order value — providing a "
            "geographic profitability map to prioritise market investment."
        ),
        "pipeline": [
            {"$group": {
                "_id":               "$country",
                "total_profit":      {"$sum":  "$profit_usd"},
                "total_revenue":     {"$sum":  "$total_price_usd"},
                "total_orders":      {"$sum":  1},
                "avg_profit_margin": {"$avg":  "$profit_margin_percent"},
                "avg_order_value":   {"$avg":  "$total_price_usd"},
            }},
            {"$sort": {"total_profit": -1}},
            {"$limit": 10},
            {"$project": {
                "country":           "$_id",
                "total_profit":      {"$round": ["$total_profit",      2]},
                "total_revenue":     {"$round": ["$total_revenue",     2]},
                "total_orders":      1,
                "avg_profit_margin": {"$round": ["$avg_profit_margin", 2]},
                "avg_order_value":   {"$round": ["$avg_order_value",   2]},
                "_id": 0,
            }},
        ],
        "headers": ["Country", "Total Profit (USD)", "Total Revenue (USD)",
                    "Total Orders", "Avg Profit Margin (%)", "Avg Order Value (USD)"],
        "row_keys": ["country", "total_profit", "total_revenue",
                     "total_orders", "avg_profit_margin", "avg_order_value"],
    },

    # ── Q3 ────────────────────────────────────────────────────────────────────
    "Q3": {
        "name": "Monthly Revenue Trend Analysis",
        "description": (
            "Examines monthly revenue and order patterns across all years, including "
            "weekend vs weekday order split and average order value, to identify "
            "seasonal trends and peak business periods."
        ),
        "pipeline": [
            {"$group": {
                "_id":             {"year": "$order_year", "month": "$order_month"},
                "total_revenue":   {"$sum":  "$total_price_usd"},
                "total_profit":    {"$sum":  "$profit_usd"},
                "total_orders":    {"$sum":  1},
                "avg_order_value": {"$avg":  "$total_price_usd"},
                "weekend_orders":  {"$sum":  {"$cond": [{"$eq": ["$is_weekend", "Yes"]}, 1, 0]}},
                "weekday_orders":  {"$sum":  {"$cond": [{"$eq": ["$is_weekend", "No"]},  1, 0]}},
            }},
            {"$addFields": {
                "weekend_pct": {"$round": [
                    {"$multiply": [{"$divide": ["$weekend_orders", "$total_orders"]}, 100]}, 2
                ]},
            }},
            {"$sort": {"_id.year": 1, "_id.month": 1}},
            {"$project": {
                "year":            "$_id.year",
                "month":           "$_id.month",
                "total_revenue":   {"$round": ["$total_revenue",   2]},
                "total_profit":    {"$round": ["$total_profit",    2]},
                "total_orders":    1,
                "avg_order_value": {"$round": ["$avg_order_value", 2]},
                "weekend_orders":  1,
                "weekday_orders":  1,
                "weekend_pct":     1,
                "_id": 0,
            }},
        ],
        "headers": ["Year", "Month", "Total Revenue (USD)", "Total Profit (USD)",
                    "Total Orders", "Avg Order Value (USD)",
                    "Weekend Orders", "Weekday Orders", "Weekend %"],
        "row_keys": ["year", "month", "total_revenue", "total_profit",
                     "total_orders", "avg_order_value",
                     "weekend_orders", "weekday_orders", "weekend_pct"],
    },

    # ── Q4 ────────────────────────────────────────────────────────────────────
    "Q4": {
        "name": "Payment Method Revenue Analysis",
        "description": (
            "Analyses revenue contribution, order volume, payment success rate, and "
            "average discount per payment method — revealing customer payment preferences "
            "and the financial impact of each channel."
        ),
        "pipeline": [
            {"$group": {
                "_id":             "$payment_method",
                "total_revenue":   {"$sum":  "$total_price_usd"},
                "total_orders":    {"$sum":  1},
                "avg_order_value": {"$avg":  "$total_price_usd"},
                "paid_count":      {"$sum":  {"$cond": [{"$eq": ["$payment_status", "Paid"]},    1, 0]}},
                "pending_count":   {"$sum":  {"$cond": [{"$eq": ["$payment_status", "Pending"]}, 1, 0]}},
                "avg_discount":    {"$avg":  "$discount_percent"},
                "total_profit":    {"$sum":  "$profit_usd"},
            }},
            {"$addFields": {
                "success_rate": {"$round": [
                    {"$multiply": [{"$divide": ["$paid_count", "$total_orders"]}, 100]}, 2
                ]},
            }},
            {"$sort": {"total_revenue": -1}},
            {"$project": {
                "payment_method":  "$_id",
                "total_revenue":   {"$round": ["$total_revenue",   2]},
                "total_orders":    1,
                "avg_order_value": {"$round": ["$avg_order_value", 2]},
                "paid_count":      1,
                "pending_count":   1,
                "success_rate":    1,
                "avg_discount":    {"$round": ["$avg_discount",    2]},
                "total_profit":    {"$round": ["$total_profit",    2]},
                "_id": 0,
            }},
        ],
        "headers": ["Payment Method", "Total Revenue (USD)", "Total Orders",
                    "Avg Order Value (USD)", "Paid", "Pending",
                    "Success Rate (%)", "Avg Discount (%)", "Total Profit (USD)"],
        "row_keys": ["payment_method", "total_revenue", "total_orders",
                     "avg_order_value", "paid_count", "pending_count",
                     "success_rate", "avg_discount", "total_profit"],
    },
}


# ══════════════════════════════════════════════════════════════════════════════
#  HELPERS
# ══════════════════════════════════════════════════════════════════════════════

def get_client(mode: str) -> MongoClient:
    port = PORTS[mode]
    try:
        client = MongoClient(f"mongodb://localhost:{port}/", serverSelectionTimeoutMS=5_000)
        client.admin.command("ping")
        return client
    except ConnectionFailure:
        print(f"[ERR] Cannot connect to MongoDB ({mode}) on port {port}")
        sys.exit(1)


def run_query(collection, q: dict) -> tuple[list, float]:
    """Execute a single aggregation pipeline, return (results, elapsed_ms)."""
    t0      = time.perf_counter()
    results = list(collection.aggregate(q["pipeline"]))
    elapsed = (time.perf_counter() - t0) * 1_000          # ms
    return results, elapsed


def print_results(q_id: str, q: dict, results: list, elapsed_ms: float) -> None:
    rows = [[r.get(k, "N/A") for k in q["row_keys"]] for r in results]
    print(f"\n{'='*70}")
    print(f"  {q_id}: {q['name']}")
    print(f"  {q['description']}")
    print(f"  Execution time: {elapsed_ms:.2f} ms   |   Rows returned: {len(results)}")
    print(f"{'='*70}")
    print(tabulate(rows, headers=q["headers"], tablefmt="rounded_outline",
                   floatfmt=".2f"))


# ══════════════════════════════════════════════════════════════════════════════
#  MAIN
# ══════════════════════════════════════════════════════════════════════════════

def main(mode: str) -> None:
    client     = get_client(mode)
    collection = client[DB_NAME][COLLECTION]

    doc_count = collection.count_documents({})
    print(f"\n[INFO] Connected ({mode.upper()})  |  Collection: {doc_count:,} documents")

    summary = {}

    for q_id, q in QUERIES.items():
        print(f"\n[RUN] {q_id}: {q['name']} …")
        results, elapsed_ms = run_query(collection, q)
        print_results(q_id, q, results, elapsed_ms)

        summary[q_id] = {
            "name":       q["name"],
            "elapsed_ms": round(elapsed_ms, 2),
            "row_count":  len(results),
            "results":    results,
        }

    # Save to JSON for compare_performance.py
    out_file = f"results_{mode}.json"
    with open(out_file, "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2, default=str)
    print(f"\n[OK]  Results saved → {out_file}")

    client.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run 4 analytical queries on MongoDB")
    parser.add_argument("--mode", choices=["standalone", "docker"], required=True)
    main(parser.parse_args().mode)
