# Data Centric Programming Assignment 2026

This Python desktop app records your drink purchases in a **CSV file**, imports the data into **SQLite**, and displays the results as graphs in a dedicated application using ttkbootstrap.

## Questions

1. How much money do I spend on Monster in general?
2. Which Monster flavour do I buy most often?
3. What time do I most often buy Monster?
4. Do I buy more on-brand or off-brand products?

## Data dictionary

Each row in the CSV represents one purchase.

| Column | Type | Meaning |
| --- | --- | --- |
| `MonsterID` | Integer | Unique purchase ID. The app assigns the next ID when saving a sale. |
| `Date` | Date | Purchase date. The CSV uses `DD/MM/YYYY`, and SQLite stores it as `YYYY-MM-DD`. |
| `Time` | Time | Time of purchase in 24-hour format, with optional seconds. |
| `MonsterType` | Text | Name or flavour of the drink. |
| `Price` | Decimal number | Purchase price in euros. The SQLite import accepts prices above €0 and up to €20. |
| `OnBrand` | Text | `Yes` for on-brand or `No` for off-brand. The brand chart displays missing values as `Unknown`. |

## The application

![Front Page](images/AppImages/Image1.png)
![Add data page](images/AppImages/Image2.png)
![Graph display page](images/AppImages/Image3.png)
![Graph display page](images/AppImages/Image4.png)

## Instructions for use

```powershell
python -m pip install pandas matplotlib ttkbootstrap
python main.py
```

- **Add data** opens the purchase form. Click **Save sale** to append a row to the CSV.
- **View graphs** imports the CSV into SQLite and opens six chart tabs. SQL report summaries appear in the terminal.
- **Back** returns to the home screen.

## How it works

1. `main.py` locates the CSV and launches the app.
2. When **View graphs** is selected, the SQL module imports the CSV rows into the `monster_sales` table.
3. The visualisation module loads the table into a pandas DataFrame and creates the Matplotlib charts. The frontend displays each chart in its own tab on the graph page.

The tabs show daily sales, flavour popularity by order count, the top 10 dates by total spend, on-brand versus off-brand order counts, the price distribution, and purchase times by date.

### Saving a purchase

The form appends the entered values and the next purchase ID to the CSV.

```python
with self.csv_path.open("a", newline="", encoding="utf-8") as file:
    if lines and not lines[-1].endswith(("\n", "\r")):
        file.write("\r\n")
    csv.DictWriter(file, fieldnames=fieldnames).writerow({
        **values,
        "MonsterID": next_id,
    })
```

### Reading the SQLite table

Pandas loads the table and parses the `Date` column so it can group purchases by date.

```python
def load_sales(db_path):
    connection = sqlite3.connect(db_path)
    try:
        return pd.read_sql("SELECT * FROM monster_sales", connection, parse_dates=["Date"])
    finally:
        connection.close()
```

### Plotting daily sales

Pandas adds up the prices for each day, and Matplotlib plots the daily totals.

```python
revenue = df.resample("D", on="Date")["Price"].sum()
ax.plot(revenue.index, revenue, marker="o", markersize=3)
```

## Project structure

| File | Purpose |
| --- | --- |
| [main.py](main.py) | Starts the app and locates the dataset. |
| [scripts/frontend.py](scripts/frontend.py) | Builds the home screen, sale form, and chart tabs. |
| [scripts/sql_queries.py](scripts/sql_queries.py) | Imports CSV rows into SQLite and prints SQL reports. |
| [scripts/data_visualization.py](scripts/data_visualization.py) | Loads the SQLite table into pandas and builds the charts. |
| [data/raw/MonsterDatasetCSV.csv](data/raw/MonsterDatasetCSV.csv) | Stores the purchase records. |
| [data/processed/monster_sales.sqlite](data/processed/monster_sales.sqlite) | Stores the validated records used in the reports and charts. |

## Python imports

| Import | Use |
| --- | --- |
| `pandas` | Loads and groups the sales data. |
| `matplotlib` | Builds the charts and displays them inside Tkinter. |
| `ttkbootstrap` | Provides the desktop window and interface widgets. |
| `tkinter` | Provides the desktop GUI toolkit and message dialogs. |
| `csv` | Reads the dataset and appends purchases. |
| `datetime` | Provides the form defaults and parses purchase dates and times. |
| `sqlite3` | Creates and queries the SQLite database. |
| `pathlib` | Builds paths to the CSV and database. |
| `contextlib` | Closes database connections in the SQL module. |

## Findings

- **Most purchased flavour.** Pasific Punch is my personal favourite and the flavour I bought most often. I bought it **8 times** and spent **€25.05** on it.
- **Total spending.** I spent **€97.15** across **35 purchases**.
- **Average price.** The average price across on-brand and off-brand energy drinks was **€2.78**.
- **Highest spending day.** I spent **€6.55** on **6 November**, my highest total for a single day.
- **Brand comparison.** I bought **29 on-brand** products and **6 off-brand** products.
- **Most common purchase time.** I bought drinks most often between **9 am and 11 am**.

## References

- [ttkbootstrap documentation](https://www.ttkbootstrap.org/en/latest/)
- [Matplotlib](https://matplotlib.org)
- [W3Schools pandas tutorial](https://www.w3schools.com/python/pandas/)

## Images of my data collection

![Data collection proof 1](images/proof1.jpg)

![Data collection proof 2](images/proof2.jpg)

![Data collection proof 3](images/proof3.jpg)

## What I am most proud of in the assignment

I got to familiarise myself with **ttkbootstrap**, a more up-to-date graphics module. I had used it a little in earlier personal projects, and this project gave me the chance to explore more of it and build a responsive interface.

I also got to investigate my own habits and explore data that affects my lifestyle, from how much I spend to which flavours I buy. I could see whether the data matched my personal preferences.

## What I learned

- I learned how to import **CSV files into SQLite** and execute SQL commands through Python.
- I learned how to create an interface that lets me view and add data in one app using **Matplotlib** and **ttkbootstrap**.
- I learned how to combine multiple complex modules into a single working system.
- I learned how to set up and structure a full project so it is **modular and scalable**.
