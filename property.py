# property.py - Manage properties in MariaDB (Windows version)
# Commands: L (list), A (add), D (delete), Q (quit)

import mariadb
import sys

# === DATABASE CONFIGURATION ===
DB_USER = "e2501622"
DB_PASSWORD = "Rc9hchNBZy4"
DB_HOST = "mariadb.vamk.fi"
DB_PORT = 3306
DB_NAME = "e2501622_database"
# ==============================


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
        print("Database connection failed:", e)
        sys.exit(1)


def ensure_table(conn):
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS property (
            id INT AUTO_INCREMENT PRIMARY KEY,
            code VARCHAR(50) UNIQUE NOT NULL,
            name VARCHAR(255) NOT NULL,
            location VARCHAR(255) NOT NULL
        )
    """)
    conn.commit()
    cursor.close()


def list_properties(conn):
    cursor = conn.cursor()
    cursor.execute("SELECT code, name, location FROM property ORDER BY code")
    rows = cursor.fetchall()
    cursor.close()

    if not rows:
        print("\nNo properties found.\n")
    else:
        print("\nCurrent properties:")
        for code, name, location in rows:
            print(f"Code: {code}, Name: {name}, Location: {location}")
        print()


def add_property(conn):
    code = input("Enter property code: ").strip()
    name = input("Enter property name: ").strip()
    location = input("Enter location: ").strip()

    if not code or not name or not location:
        print("Error: All fields are required.\n")
        return

    cursor = conn.cursor()

    try:
        cursor.execute(
            "INSERT INTO property (code, name, location) VALUES (?, ?, ?)",
            (code, name, location)
        )
        conn.commit()
        print("Property added successfully.\n")

    except mariadb.IntegrityError:
        print("Error: Property code already exists.\n")

    except mariadb.Error as e:
        print("Database error:", e)

    cursor.close()


def delete_property(conn):
    code = input("Enter property code to delete: ").strip()

    if not code:
        print("Error: Code cannot be empty.\n")
        return

    cursor = conn.cursor()
    cursor.execute("DELETE FROM property WHERE code = ?", (code,))
    conn.commit()

    if cursor.rowcount > 0:
        print("Property deleted.\n")
    else:
        print("Property not found.\n")

    cursor.close()


def main():
    conn = get_connection()
    ensure_table(conn)

    print("=== Property Manager (Database Version) ===\n")

    while True:
        print("(L)ist  (A)dd  (D)elete  (Q)uit")
        cmd = input("Enter command: ").strip().upper()

        if cmd == "L":
            list_properties(conn)

        elif cmd == "A":
            add_property(conn)

        elif cmd == "D":
            delete_property(conn)

        elif cmd == "Q":
            print("Goodbye!")
            break

        else:
            print("Invalid command.\n")

    conn.close()


if __name__ == "__main__":
    main()
