'''
Author: Armand Meijers
Date: 2026-11-27
Description: Main entry point for all modules and functions in the project.
'''

#import internal modules
from pathlib import Path
import scripts.frontend as frontend
import scripts.sql_queries as sql
import scripts.data_visualization as data

#main function co-ordinating everything
def main():
    # Load the CSV into SQLite, then run the SQL reports.
    csv_path = Path(__file__).parent / "data" / "raw" / "MonsterDatasetCSV.csv"
    db_path = sql.csv_convertor_to_SQL(csv_path)
    sql.show_sales_reports(db_path)

    # Start the app after the data pipeline has run.
    mainApp = frontend.MainApp()
    mainApp.mainloop()

#main check
if __name__ == "__main__":
    main()
