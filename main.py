'''
Author: Armand Meijers
Date: 2026-11-27
Description: Main entry point for all modules and functions in the project.
'''

#import internal modules
from pathlib import Path
import scripts.frontend as frontend

#main function co-ordinating everything
def main():
    #main csv path
    csv_path = Path(__file__).parent / "data" / "raw" / "MonsterDatasetCSV.csv"
    
    #builds app
    app = frontend.MainApp(csv_path)
    
    #keeps app on loop
    app.mainloop()

#main check
if __name__ == "__main__":
    main()
