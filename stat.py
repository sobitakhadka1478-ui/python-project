# start.py - Compute min, max, avg, total from electricity table

import mariadb
import sys
import argparse

# === CONFIGURATION ===
DB_USER = "e25016212"
DB_PASSWORD = "Rc9hchNBZy4"
DB_HOST = "mariadb.vamk.fi"
DB_PORT = 3306

DB_NAME = "e2501622_database"
# =====================


def get_connection():
    try:
        conn = mariadb.connect(
            user=DB_USER,
            password=DB_PASSWORD,
            host=DB_HOST,
            port=DB_PORT,
            database=DB_NAME
        )
        return conn
    except mariadb.Error as e:
        print(f"Cannot connect to database: {e}")
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(description="Electricity statistics")

    parser.add_argument("--ps", type=int, default=858,
                        help="Property ID (default 858)")

    parser.add_argument("--stat", choices=["day", "month", "year"], default="day",
                        help="Group statistics by day, month or year")

    parser.add_argument("--st_number", help="Start date (YYYY-MM-DD)")
    parser.add_argument("--end", help="End date (YYYY-MM-DD)")

    args = parser.parse_args()

    conn = get_connection()
    cursor = conn.cursor()

    # Grouping
    if args.stat == "day":
        group_expr = "DATE(timestamp)"
    elif args.stat == "month":
        group_expr = "DATE_FORMAT(timestamp, '%Y-%m')"
    else:
        group_expr = "YEAR(timestamp)"

    query = f"""
        SELECT
            {group_expr} AS period,
            MIN(value) AS min_value,
            MAX(value) AS max_value,
            AVG(value) AS avg_value,
            SUM(value) AS total_value
        FROM electricity
        WHERE property = ?
    """

    params = [args.ps]

    if args.st_number:
        query += " AND timestamp >= ?"
        params.append(args.st_number)

    if args.end:
        query += " AND timestamp < DATE_ADD(?, INTERVAL 1 DAY)"
        params.append(args.end)

    query += " GROUP BY period ORDER BY period;"

    try:
        cursor.execute(query, params)
        rows = cursor.fetchall()
    except mariadb.Error as e:
        print(f"Query failed: {e}")
        sys.exit(1)

    if not rows:
        print("No data found.")
    else:
        print(f"\nStatistics for property {args.ps} grouped by {args.stat}")
        print("-" * 65)
        print(f"{'Period':<15} {'Min':>10} {'Max':>10} {'Avg':>10} {'Total':>12}")
        print("-" * 65)

        for row in rows:
            print(f"{row[0]:<15} {row[1]:>10.2f} {row[2]:>10.2f} {row[3]:>10.2f} {row[4]:>12.2f}")

        print("-" * 65)

    cursor.close()
    conn.close()


if __name__ == "__main__":
    main()
