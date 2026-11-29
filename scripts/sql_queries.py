'''
Author: Armand Meijers
Date: 2026-11-27
Description: Read and validate CSV data before saving it to SQLite.
'''

#imports
import csv
import sqlite3
from contextlib import closing
from datetime import date, datetime, time
from pathlib import Path

#converts csv file to SQL database table
def csv_convertor_to_SQL(csv_path):
    #loads and creates files required (csv and sql)
    csv_path = Path(csv_path)
    db_path = csv_path.parent.parent / "processed" / "monster_sales.sqlite"
    db_path.parent.mkdir(parents=True, exist_ok=True)

    # run through every row and validates if match required
    # if match then write data in a sql table to be used
    with open(csv_path, newline="", encoding="utf-8-sig") as file:
        rows = csv.DictReader(file)
        required_columns = {"MonsterID", "Date", "Time", "MonsterType", "Price"}

        #error check
        if not rows.fieldnames or not required_columns.issubset(rows.fieldnames):
            raise ValueError("CSV must contain MonsterID, Date, Time, MonsterType and Price columns")

        #creates sql table
        with closing(sqlite3.connect(db_path)) as db, db:
            db.execute("""CREATE TABLE IF NOT EXISTS monster_sales (
                MonsterID INTEGER PRIMARY KEY,
                Date TEXT NOT NULL,
                Time TEXT NOT NULL,
                MonsterType TEXT NOT NULL,
                Price REAL NOT NULL CHECK (Price > 0 AND Price <= 20),
                OnBrand TEXT
            )""")
            columns = {column[1] for column in db.execute("PRAGMA table_info(monster_sales)")}
            if "OnBrand" not in columns:
                db.execute("ALTER TABLE monster_sales ADD COLUMN OnBrand TEXT")

            #reads every row and writes in sql table
            for line, row in enumerate(rows, start=2):
                try:
                    # Empty required values are considered missing.
                    if any(not row[column] or not row[column].strip()
                           for column in required_columns):
                        raise ValueError("Missing required value")

                    #saves each rows data points
                    monster_id = int(row["MonsterID"])
                    raw_date = row["Date"].strip()
                    if "/" in raw_date:
                        sale_date = datetime.strptime(raw_date, "%d/%m/%Y").date()
                    else:
                        sale_date = date.fromisoformat(raw_date)
                    sale_time = time.fromisoformat(row["Time"].strip())
                    price = float(row["Price"])
                    brand = {"yes": "Yes", "no": "No"}.get(
                        (row.get("OnBrand") or "").strip().lower()
                    )

                    #error check
                    if monster_id <= 0:
                        raise ValueError("MonsterID must be positive")
                    if price <= 0 or price > 20:
                        raise ValueError("Price must be between 0 and 20")

                    #inserts data into table if valid
                    db.execute(
                        """INSERT INTO monster_sales
                           (MonsterID, Date, Time, MonsterType, Price, OnBrand)
                           VALUES (?, ?, ?, ?, ?, ?)
                           ON CONFLICT(MonsterID) DO UPDATE SET
                               OnBrand = COALESCE(excluded.OnBrand, monster_sales.OnBrand)""",
                        (monster_id, sale_date.isoformat(), sale_time.isoformat(),
                         row["MonsterType"].strip(), price, brand),
                    )

                #error check
                except (ValueError, sqlite3.IntegrityError) as error:
                    print(f"Skipping row {line}: {error}")

    #returns database path
    return str(db_path)


#SQL queries
TOTAL_SALES_QUERY = """
    SELECT COUNT(*) AS total_orders, SUM(Price) AS total_sales
    FROM monster_sales;
"""

MOST_COMMON_FLAVOUR_QUERY = """
    SELECT MonsterType, COUNT(*) AS order_count
    FROM monster_sales
    GROUP BY MonsterType
    ORDER BY order_count DESC
    LIMIT 1;
"""

EARLIEST_ABOVE_AVERAGE_QUERY = """
    SELECT MonsterID, Date, Time, MonsterType, Price
    FROM monster_sales
    WHERE Price > (SELECT AVG(Price) FROM monster_sales)
    ORDER BY Date ASC, Time ASC
    LIMIT 5;
"""

AVERAGE_PRICE_QUERY = """
    SELECT AVG(Price) AS average_price
    FROM monster_sales;
"""

SALES_BY_FLAVOUR_QUERY = """
    SELECT MonsterType, COUNT(*) AS order_count, SUM(Price) AS total_sales
    FROM monster_sales
    GROUP BY MonsterType
    ORDER BY total_sales DESC;
"""

#runs above sql commands
def show_sales_reports(db_path):
    #opens sql database file
    with closing(sqlite3.connect(db_path)) as db:

        #executes query
        total_orders, total_sales = db.execute(TOTAL_SALES_QUERY).fetchone()
        print(f"Total orders: {total_orders}")
        print(f"Total sales: €{total_sales or 0:.2f}")

        #executes query
        flavour = db.execute(MOST_COMMON_FLAVOUR_QUERY).fetchone()
        print(f"Most common flavour: {flavour[0]} ({flavour[1]} orders)" if flavour else "Most common flavour: no data")

        #executes query
        average = db.execute(AVERAGE_PRICE_QUERY).fetchone()[0]
        print(f"Average price: €{average:.2f}" if average is not None else "Average price: no data")

        #executes query
        print("Sales by flavour:")
        for flavour, count, sales in db.execute(SALES_BY_FLAVOUR_QUERY):
            print(f"  {flavour}: {count} orders, €{sales:.2f} total")

        #executes query
        print("Earliest orders priced above average:")
        for order in db.execute(EARLIEST_ABOVE_AVERAGE_QUERY):
            print(f"  {order[1]} {order[2]} - {order[3]} - €{order[4]:.2f}")
