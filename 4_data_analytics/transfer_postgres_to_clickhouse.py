import os
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo

import psycopg2
import clickhouse_connect
from dotenv import load_dotenv

load_dotenv(Path(__file__).with_name(".env"), override=True)

LAGOS = ZoneInfo(os.getenv("TZ_LAGOS", "Africa/Lagos"))
NAIROBI = ZoneInfo(os.getenv("TZ_NAIROBI", "Africa/Nairobi"))

print("Connecting to PostgreSQL...")
pg = psycopg2.connect(
    host="127.0.0.1",
    port=5432,
    dbname=os.environ["POSTGRES_DB"],
    user=os.environ["POSTGRES_USER"],
    password=os.environ["POSTGRES_PASSWORD"],
)

print("Connecting to fresh ClickHouse...")
ch = clickhouse_connect.get_client(
    host="127.0.0.1",
    port=8123,
    username="default",
    password=os.getenv("CLICKHOUSE_PASSWORD", ""),
    database="default",
)

existing = ch.query("SELECT count() FROM orders").result_rows[0][0]
if existing != 0:
    raise RuntimeError(
        f"ClickHouse orders table already contains {existing} rows. "
        "Stopping to prevent duplicate loading."
    )

with pg.cursor() as cursor:
    cursor.execute("SELECT COUNT(*) FROM orders")
    expected = cursor.fetchone()[0]

print(f"PostgreSQL source rows: {expected:,}")
print("Starting transfer in batches of 2,000...")

transferred = 0
with pg.cursor(name="orders_transfer_cursor") as cursor:
    cursor.itersize = 2000
    cursor.execute("""
        SELECT order_id, client_fname, item, order_quantity, received_at
        FROM orders
        ORDER BY order_id
    """)

    while True:
        rows = cursor.fetchmany(2000)
        if not rows:
            break

        processed_at = datetime.now(NAIROBI)
        batch = []

        for order_id, client_fname, item, quantity, received_at in rows:
            if received_at is None:
                raise ValueError(f"Order {order_id} has no received_at timestamp")

            if received_at.tzinfo is None:
                received_at = received_at.replace(tzinfo=LAGOS)

            received_at = received_at.astimezone(NAIROBI)

            batch.append([
                str(order_id),
                client_fname or "",
                item or "",
                int(quantity or 0),
                1 if (quantity or 0) > 5 else 0,
                received_at,
                processed_at,
                "SNAPSHOT",
            ])

        ch.insert(
            "orders",
            batch,
            column_names=[
                "order_id",
                "customer_name",
                "item",
                "order_quantity",
                "is_bulk_order",
                "received_at",
                "processed_at",
                "operation",
            ],
        )

        transferred += len(batch)
        print(f"Transferred {transferred:,} / {expected:,}")

pg.close()

actual = ch.query("SELECT count() FROM orders").result_rows[0][0]

print("\nTRANSFER SUMMARY")
print(f"PostgreSQL source: {expected:,}")
print(f"Rows transferred: {transferred:,}")
print(f"ClickHouse rows:  {actual:,}")

if expected == transferred == actual:
    print("SUCCESS: PostgreSQL and ClickHouse row counts match.")
else:
    raise RuntimeError("Row counts do not match. Check the transfer before continuing.")

ch.close()
