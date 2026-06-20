from __future__ import annotations

import argparse
import csv
import random
import secrets
import string
from datetime import date, timedelta
from pathlib import Path

import oracledb
from dotenv import dotenv_values


ROOT = Path(__file__).resolve().parents[2]
ENV_PATH = ROOT / ".env"


def load_env() -> dict[str, str]:
    values = dotenv_values(ENV_PATH)
    return {key: str(value) for key, value in values.items() if value is not None}


def make_password() -> str:
    alphabet = string.ascii_letters + string.digits + "_#"
    return "Dq#" + "".join(secrets.choice(alphabet) for _ in range(21))


def connect_from_env(env: dict[str, str], user: str, password: str) -> oracledb.Connection:
    return oracledb.connect(
        user=user,
        password=password,
        dsn=env["ORACLE_DSN"],
        config_dir=env["ORACLE_CONFIG_DIR"],
        wallet_location=env["ORACLE_WALLET_LOCATION"],
        wallet_password=env.get("ORACLE_WALLET_PASSWORD") or None,
    )


def execute_ignore(cur: oracledb.Cursor, sql: str, ignored_codes: tuple[int, ...]) -> None:
    try:
        cur.execute(sql)
    except oracledb.DatabaseError as exc:
        error = exc.args[0]
        if getattr(error, "code", None) not in ignored_codes:
            raise


def update_env_user(user: str, password: str) -> None:
    lines = ENV_PATH.read_text().splitlines()
    replacements = {
        "ORACLE_USER": user,
        "ORACLE_PASSWORD": password,
    }
    output: list[str] = []
    seen: set[str] = set()
    for line in lines:
        if "=" not in line or line.lstrip().startswith("#"):
            output.append(line)
            continue
        key = line.split("=", 1)[0]
        if key in replacements:
            output.append(f"{key}={replacements[key]}")
            seen.add(key)
        else:
            output.append(line)
    for key, value in replacements.items():
        if key not in seen:
            output.append(f"{key}={value}")
    ENV_PATH.write_text("\n".join(output) + "\n")


def create_user(admin_conn: oracledb.Connection, user: str, password: str) -> None:
    cur = admin_conn.cursor()
    quoted_password = password.replace('"', '""')
    cur.execute("select count(*) from dba_users where username = :user_name", user_name=user.upper())
    exists = cur.fetchone()[0] > 0
    if exists:
        cur.execute(f'alter user {user} identified by "{quoted_password}" account unlock')
    else:
        cur.execute(f'create user {user} identified by "{quoted_password}"')
    grants = [
        f"grant create session to {user}",
        f"grant create table to {user}",
        f"grant create view to {user}",
        f"grant create sequence to {user}",
        f"grant create procedure to {user}",
        f"alter user {user} quota unlimited on data",
    ]
    for sql in grants:
        cur.execute(sql)
    admin_conn.commit()


def reset_schema(conn: oracledb.Connection) -> None:
    cur = conn.cursor()
    for table in [
        "campaign_daily_metrics",
        "support_tickets",
        "chargebacks",
        "refunds",
        "payment_attempts",
        "order_items",
        "orders",
        "inventory_snapshots",
        "products",
        "merchants",
    ]:
        execute_ignore(cur, f"drop table {table} purge", (942,))

    statements = [
        """
        create table merchants (
            merchant_id number primary key,
            merchant_name varchar2(120) not null,
            merchant_segment varchar2(40) not null,
            region varchar2(40) not null,
            country varchar2(40) not null,
            signup_date date not null,
            is_test_merchant number(1) default 0 not null
        )
        """,
        """
        create table products (
            product_id number primary key,
            category varchar2(60) not null,
            product_name varchar2(140) not null,
            list_price number(12,2) not null,
            margin_pct number(5,2) not null
        )
        """,
        """
        create table inventory_snapshots (
            snapshot_id number primary key,
            product_id number not null references products(product_id),
            warehouse_region varchar2(40) not null,
            snapshot_date date not null,
            on_hand_qty number not null,
            reorder_point number not null
        )
        """,
        """
        create table orders (
            order_id number primary key,
            merchant_id number not null references merchants(merchant_id),
            order_date date not null,
            customer_segment varchar2(40) not null,
            channel varchar2(40) not null,
            order_status varchar2(40) not null,
            order_total number(12,2) not null
        )
        """,
        """
        create table order_items (
            order_item_id number primary key,
            order_id number not null references orders(order_id),
            product_id number not null references products(product_id),
            quantity number not null,
            unit_price number(12,2) not null
        )
        """,
        """
        create table payment_attempts (
            payment_id number primary key,
            order_id number not null references orders(order_id),
            merchant_id number not null references merchants(merchant_id),
            payment_date date not null,
            payment_method varchar2(40) not null,
            status varchar2(30) not null,
            amount number(12,2) not null,
            failure_reason varchar2(80),
            risk_score number(5,2) not null,
            customer_email varchar2(160)
        )
        """,
        """
        create table refunds (
            refund_id number primary key,
            payment_id number not null references payment_attempts(payment_id),
            refund_date date not null,
            refund_amount number(12,2) not null,
            refund_reason varchar2(80) not null
        )
        """,
        """
        create table chargebacks (
            chargeback_id number primary key,
            payment_id number not null references payment_attempts(payment_id),
            chargeback_date date not null,
            chargeback_amount number(12,2) not null,
            reason_code varchar2(40) not null
        )
        """,
        """
        create table support_tickets (
            ticket_id number primary key,
            merchant_id number not null references merchants(merchant_id),
            opened_date date not null,
            closed_date date,
            issue_type varchar2(60) not null,
            severity varchar2(20) not null,
            csat_score number(2)
        )
        """,
        """
        create table campaign_daily_metrics (
            campaign_id number not null,
            metric_date date not null,
            channel varchar2(40) not null,
            region varchar2(40) not null,
            spend number(12,2) not null,
            impressions number not null,
            clicks number not null,
            conversions number not null,
            revenue number(12,2) not null
        )
        """,
    ]
    for sql in statements:
        cur.execute(sql)
    conn.commit()


def create_semantic_views(conn: oracledb.Connection) -> None:
    cur = conn.cursor()
    for view in ["fact_payments", "fact_refunds", "fact_chargebacks", "dim_merchants"]:
        execute_ignore(cur, f"drop view {view}", (942,))
    cur.execute(
        """
        create view dim_merchants as
        select
            merchant_id,
            merchant_name,
            merchant_segment,
            region,
            country,
            signup_date,
            is_test_merchant
        from merchants
        """
    )
    cur.execute(
        """
        create view fact_payments as
        select
            p.payment_id,
            p.order_id,
            p.merchant_id,
            p.payment_date,
            p.payment_method,
            p.status,
            p.amount,
            p.failure_reason,
            p.risk_score,
            p.customer_email,
            m.region,
            m.merchant_segment
        from payment_attempts p
        join merchants m on m.merchant_id = p.merchant_id
        """
    )
    cur.execute(
        """
        create view fact_refunds as
        select
            r.refund_id,
            r.payment_id,
            p.merchant_id,
            r.refund_date,
            r.refund_amount,
            r.refund_reason,
            p.payment_method,
            m.region,
            m.merchant_segment
        from refunds r
        join payment_attempts p on p.payment_id = r.payment_id
        join merchants m on m.merchant_id = p.merchant_id
        """
    )
    cur.execute(
        """
        create view fact_chargebacks as
        select
            c.chargeback_id,
            c.payment_id,
            p.merchant_id,
            c.chargeback_date,
            c.chargeback_amount,
            c.reason_code,
            p.payment_method,
            m.region,
            m.merchant_segment
        from chargebacks c
        join payment_attempts p on p.payment_id = c.payment_id
        join merchants m on m.merchant_id = p.merchant_id
        """
    )
    conn.commit()


def seed_data(conn: oracledb.Connection) -> dict[str, int]:
    rng = random.Random(42)
    today = date.today()
    regions = ["India West", "India North", "India South", "India East", "SEA", "Middle East"]
    countries = ["India", "India", "India", "India", "Singapore", "UAE"]
    segments = ["SMB", "Mid Market", "Enterprise", "Strategic"]
    channels = ["web", "mobile_app", "partner", "store"]
    methods = ["upi", "card", "netbanking", "wallet", "bnpl"]
    categories = ["Electronics", "Fashion", "Grocery", "Home", "Beauty", "Sports", "Books", "B2B Supplies"]

    cur = conn.cursor()
    merchants = []
    for merchant_id in range(1, 301):
        region_idx = rng.randrange(len(regions))
        merchants.append(
            (
                merchant_id,
                f"Merchant {merchant_id:03d}",
                rng.choices(segments, weights=[45, 30, 18, 7])[0],
                regions[region_idx],
                countries[region_idx],
                today - timedelta(days=rng.randint(120, 1600)),
                1 if merchant_id % 97 == 0 else 0,
            )
        )
    cur.executemany("insert into merchants values (:1,:2,:3,:4,:5,:6,:7)", merchants)

    products = []
    for product_id in range(1, 401):
        category = rng.choice(categories)
        price = round(rng.uniform(99, 45000), 2)
        products.append((product_id, category, f"{category} SKU {product_id:04d}", price, round(rng.uniform(8, 42), 2)))
    cur.executemany("insert into products values (:1,:2,:3,:4,:5)", products)

    inventory = []
    snapshot_id = 1
    for product_id in range(1, 401):
        for region in regions[:4]:
            inventory.append((snapshot_id, product_id, region, today, rng.randint(0, 600), rng.randint(40, 160)))
            snapshot_id += 1
    cur.executemany("insert into inventory_snapshots values (:1,:2,:3,:4,:5,:6)", inventory)

    orders = []
    order_items = []
    payments = []
    refunds = []
    chargebacks = []
    order_item_id = 1
    refund_id = 1
    chargeback_id = 1
    for order_id in range(1, 12001):
        merchant = rng.choice(merchants)
        order_date = today - timedelta(days=rng.randint(0, 365))
        item_count = rng.randint(1, 4)
        total = 0.0
        chosen_products = rng.sample(products, item_count)
        for product in chosen_products:
            qty = rng.randint(1, 5)
            unit_price = round(product[3] * rng.uniform(0.82, 1.08), 2)
            total += qty * unit_price
            order_items.append((order_item_id, order_id, product[0], qty, unit_price))
            order_item_id += 1
        status = rng.choices(["completed", "cancelled", "pending"], weights=[88, 7, 5])[0]
        orders.append((order_id, merchant[0], order_date, rng.choice(["new", "returning", "vip"]), rng.choice(channels), status, round(total, 2)))

        risk = round(min(99.0, max(1.0, rng.gauss(32, 18))), 2)
        success_probability = 0.93 - (0.16 if risk > 70 else 0) - (0.04 if merchant[2] == "SMB" else 0)
        payment_status = "success" if rng.random() < success_probability else rng.choice(["failed", "declined", "timeout"])
        failure_reason = None if payment_status == "success" else rng.choice(["insufficient_funds", "issuer_decline", "network_timeout", "risk_block"])
        payments.append(
            (
                order_id,
                order_id,
                merchant[0],
                order_date,
                rng.choice(methods),
                payment_status,
                round(total, 2),
                failure_reason,
                risk,
                f"customer{order_id:05d}@example.test",
            )
        )
        if payment_status == "success" and rng.random() < 0.045:
            refunds.append((refund_id, order_id, order_date + timedelta(days=rng.randint(1, 30)), round(total * rng.uniform(0.15, 1.0), 2), rng.choice(["damaged", "late_delivery", "buyer_remorse", "duplicate"])))
            refund_id += 1
        if payment_status == "success" and risk > 68 and rng.random() < 0.08:
            chargebacks.append((chargeback_id, order_id, order_date + timedelta(days=rng.randint(7, 75)), round(total, 2), rng.choice(["fraud", "product_not_received", "credit_not_processed"])))
            chargeback_id += 1

    cur.executemany("insert into orders values (:1,:2,:3,:4,:5,:6,:7)", orders)
    cur.executemany("insert into order_items values (:1,:2,:3,:4,:5)", order_items)
    cur.executemany("insert into payment_attempts values (:1,:2,:3,:4,:5,:6,:7,:8,:9,:10)", payments)
    cur.executemany("insert into refunds values (:1,:2,:3,:4,:5)", refunds)
    cur.executemany("insert into chargebacks values (:1,:2,:3,:4,:5)", chargebacks)

    tickets = []
    for ticket_id in range(1, 1801):
        merchant = rng.choice(merchants)
        opened = today - timedelta(days=rng.randint(0, 180))
        severity = rng.choices(["low", "medium", "high", "critical"], weights=[48, 35, 14, 3])[0]
        closed = opened + timedelta(days=rng.randint(1, 14)) if rng.random() < 0.88 else None
        csat = rng.randint(1, 5) if closed else None
        tickets.append((ticket_id, merchant[0], opened, closed, rng.choice(["payment_failure", "settlement_delay", "refund_status", "integration", "risk_review"]), severity, csat))
    cur.executemany("insert into support_tickets values (:1,:2,:3,:4,:5,:6,:7)", tickets)

    campaigns = []
    for campaign_id in range(1, 41):
        channel = rng.choice(["search", "social", "affiliate", "email", "display"])
        region = rng.choice(regions)
        for day_offset in range(90):
            metric_date = today - timedelta(days=day_offset)
            spend = round(rng.uniform(2500, 90000), 2)
            impressions = rng.randint(20_000, 1_200_000)
            clicks = int(impressions * rng.uniform(0.006, 0.055))
            conversions = int(clicks * rng.uniform(0.015, 0.12))
            revenue = round(conversions * rng.uniform(350, 4200), 2)
            campaigns.append((campaign_id, metric_date, channel, region, spend, impressions, clicks, conversions, revenue))
    cur.executemany("insert into campaign_daily_metrics values (:1,:2,:3,:4,:5,:6,:7,:8,:9)", campaigns)
    conn.commit()

    return {
        "merchants": len(merchants),
        "products": len(products),
        "inventory_snapshots": len(inventory),
        "orders": len(orders),
        "order_items": len(order_items),
        "payment_attempts": len(payments),
        "refunds": len(refunds),
        "chargebacks": len(chargebacks),
        "support_tickets": len(tickets),
        "campaign_daily_metrics": len(campaigns),
    }


def write_manifest(counts: dict[str, int], user: str) -> None:
    path = ROOT / "docs" / "DEMO_DATASET.md"
    rows = "\n".join(f"| `{name}` | {count:,} |" for name, count in counts.items())
    path.write_text(
        f"""# DataQuest Demo Dataset

This dataset is loaded into the `{user}` Oracle schema for the hackathon demo.

It complements Oracle Autonomous Database sample/marketplace-style retail data with a governed analytics dataset that is safe to recreate.

| Table | Rows |
| --- | ---: |
{rows}

## Demo Coverage

- Payments and checkout reliability.
- Refunds and chargebacks.
- Merchant segmentation and regional performance.
- Retail orders, products, and inventory.
- Support operations and campaign performance.

## Safety

The generated customer emails use the reserved `example.test` domain and are synthetic.
The loader is deterministic except for the local generated database password.
""",
        encoding="utf-8",
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--app-user", default="DATAQUEST_APP")
    parser.add_argument("--app-password", default=None)
    args = parser.parse_args()

    env = load_env()
    admin_user = env["ORACLE_USER"]
    admin_password = env["ORACLE_PASSWORD"]
    app_password = args.app_password or make_password()

    with connect_from_env(env, admin_user, admin_password) as admin_conn:
        create_user(admin_conn, args.app_user, app_password)

    with connect_from_env(env, args.app_user, app_password) as app_conn:
        reset_schema(app_conn)
        counts = seed_data(app_conn)
        create_semantic_views(app_conn)

    update_env_user(args.app_user, app_password)
    write_manifest(counts, args.app_user)
    for name, count in counts.items():
        print(f"{name}: {count}")
    print(f"Configured .env to use {args.app_user}.")


if __name__ == "__main__":
    main()
