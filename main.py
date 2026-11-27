'''
Author: Armand Meijers
Date: 2026-11-27
Description: Main entry point for all modules and functions in the project.
'''

#import internal modules
import scripts.frontend as frontend
import scripts.sql_queries as sql
import scripts.data_visualization as data

#main function co-ordinating everything
def main():
    mainApp = frontend.MainApp()
    mainApp.mainloop()

#main check
if __name__ == "__main__":
    main()