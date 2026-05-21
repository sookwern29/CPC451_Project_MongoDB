#!/usr/bin/env python3
"""
import_data.py – Import E-Commerce Dataset into MongoDB
========================================================
Usage:
  python import_data.py --mode standalone   # loads into localhost:27017
  python import_data.py --mode docker       # loads into localhost:27018
"""

import argparse
import os
import sys
import time

import pandas as pd
from pymongo import MongoClient, ASCENDING
from pymongo.errors import ConnectionFailure, BulkWriteError

# ── Configuration ──────────────────────────────────────────────────────────────
DATASET_PATH = r"C:\Users\Sook Wern\Downloads\CPC452 Project\Dataset\ecommerce_dataset_+1m.csv"
DB_NAME      = "ecommerce_db"
COLLECTION   = "orders"
BATCH_SIZE   = 5_000          # rows per insert batch

PORTS = {"standalone": 27017, "docker": 27018}
# ───────────────────────────────────────────────────────────────────────────────


def get_client(mode: str) -> MongoClient:
    port = PORTS[mode]
    try:
        client = MongoClient(f"mongodb://localhost:{port}/", serverSelectionTimeoutMS=5_000)
        client.admin.command("ping")
        print(f"[OK]  Connected to MongoDB ({mode}) on port {port}")
        return client
    except ConnectionFailure as e:
        print(f"[ERR] Cannot connect to MongoDB ({mode}) on port {port}")
        if mode == "docker":
            print("      Make sure the container is running:  cd docker && docker-compose up -d")
        else:
            print("      Make sure MongoDB service is running: net start MongoDB")
        sys.exit(1)


def create_indexes(collection) -> None:
    print("[INFO] Creating indexes …")
    indexes = [
        [("country", ASCENDING)],
        [("category", ASCENDING), ("sub_category", ASCENDING)],
        [("customer_segment", ASCENDING)],
        [("payment_method", ASCENDING)],
        [("shipping_method", ASCENDING)],
        [("order_year", ASCENDING), ("order_month", ASCENDING)],
    ]
    for idx in indexes:
        collection.create_index(idx)
    print("[OK]  Indexes created")


def import_data(mode: str) -> None:
    if not os.path.exists(DATASET_PATH):
        print(f"[ERR] Dataset not found: {DATASET_PATH}")
        sys.exit(1)

    client = get_client(mode)
    col    = client[DB_NAME][COLLECTION]

    existing = col.count_documents({})
    if existing > 0:
        print(f"[INFO] Dropping existing collection ({existing:,} documents) …")
        col.drop()

    print(f"[INFO] Reading {DATASET_PATH}")
    print(f"[INFO] Inserting in batches of {BATCH_SIZE:,} …\n")

    t0            = time.perf_counter()
    total_inserted = 0

    for batch_no, chunk in enumerate(
        pd.read_csv(DATASET_PATH, chunksize=BATCH_SIZE, low_memory=False), start=1
    ):
        records = chunk.where(pd.notna(chunk), None).to_dict("records")
        try:
            result = col.insert_many(records, ordered=False)
            total_inserted += len(result.inserted_ids)
        except BulkWriteError as exc:
            total_inserted += exc.details.get("nInserted", 0)

        elapsed = time.perf_counter() - t0
        print(
            f"  Batch {batch_no:4d} | Inserted: {total_inserted:>9,} | "
            f"Elapsed: {elapsed:6.1f}s",
            end="\r",
        )

    print()  # newline after progress line
    create_indexes(col)

    elapsed      = time.perf_counter() - t0
    final_count  = col.count_documents({})
    print(f"\n{'='*55}")
    print(f"  Import complete  ({mode.upper()})")
    print(f"  Documents : {final_count:,}")
    print(f"  Time      : {elapsed:.2f} s")
    print(f"  Database  : {DB_NAME}.{COLLECTION}")
    print(f"{'='*55}")
    client.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Import e-commerce CSV into MongoDB")
    parser.add_argument(
        "--mode", choices=["standalone", "docker"], required=True,
        help="Which MongoDB instance to target"
    )
    import_data(parser.parse_args().mode)
