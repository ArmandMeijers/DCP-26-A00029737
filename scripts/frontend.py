'''
Author: Armand Meijers
Date: 2026-11-27
Description: Home screen, sale entry and charts.
'''

#all imports
import csv
import datetime
import tkinter
import matplotlib
import ttkbootstrap as ttk
from . import data_visualization, sql_queries

#main app class
class MainApp(ttk.Window):
    #initalizes app metadata
    def __init__(self, csv_path):
        super().__init__()
        self.csv_path = csv_path
        
        #app name
        self.title("DCP data analysis")
        
        #frame size
        self.geometry("900x600")
        self.minsize(600, 400)
        self.page = ttk.Frame(self, padding=12)
        self.page.pack(fill="both", expand=True)
        self.show_home()

    #CLEARS page content when called
    def clear_page(self):
        for widget in self.page.winfo_children():
            widget.destroy()

    #home page setup, 2 buttons for graphs and add data
    def show_home(self):
        self.clear_page()
        ttk.Label(
            self.page,
            text="DCP Project",
            font=("TkDefaultFont", 24, "bold"),
        ).pack(pady=(70, 8))
        ttk.Label(
            self.page,
            text="Analysis on daily monster habits",
            font=("TkDefaultFont", 14),
        ).pack(pady=(0, 20))

        buttons = ttk.Frame(self.page)
        buttons.place(relx=0.5, rely=0.62, anchor="center")
        
        #view 'add data' page button
        ttk.Button(buttons, text="Add data", command=self.show_add_data).pack(
            fill="x", pady=8, ipadx=44, ipady=12
        )
        
        #view 'graph' page button
        ttk.Button(buttons, text="View graphs", command=self.show_graphs).pack(
            fill="x", pady=8, ipadx=44, ipady=12
        )

    #creates add data page, loads all entry boxes
    def show_add_data(self):
        self.clear_page()
        
        #back page button
        ttk.Button(self.page, text="Back", command=self.show_home).pack(anchor="w", ipadx=8, ipady=3)
        form = ttk.Frame(self.page)
        form.pack(pady=16)
        
        #loads current time for efficency
        now = datetime.datetime.now()
        
        #available fields to enter date in
        fields = [
            ("Date", "Date (DD/MM/YYYY)", now.strftime("%d/%m/%Y")),
            ("Time", "Time (HH:MM)", now.strftime("%H:%M")),
            ("MonsterType", "Flavour", ""),
            ("Price", "Price (€)", ""),
            ("OnBrand", "On-brand?", "Yes"),
        ]
        
        self.entries = {}
        
        #reates all entry boxes for user to enter data into
        for row, (column, label, default) in enumerate(fields):
            ttk.Label(form, text=label).grid(row=row, column=0, sticky="w", padx=8, pady=4)
            if column == "OnBrand":
                entry = ttk.Combobox(form, values=("Yes", "No"), state="readonly")
                entry.set(default)
            else:
                entry = ttk.Entry(form)
                entry.insert(0, default)
            entry.grid(row=row, column=1, sticky="ew", pady=4)
            self.entries[column] = entry


        #save data button
        ttk.Button(form, text="Save sale", command=self.save_form).grid(
            row=len(fields), column=1, pady=10, ipadx=10, ipady=4
        )
        
        self.entries["MonsterType"].focus_set()

    #function called on save, saves all entered and inputs them into csv write functions
    def save_form(self):
        values = {column: entry.get().strip() for column, entry in self.entries.items()}
        
        #gives values to csv write function
        self.save_sale(values)
        tkinter.messagebox.showinfo("Sale saved", "The sale was added to the CSV.", parent=self)
        self.show_home()

    #saves and writes new data into csv file from form
    def save_sale(self, values):
        #opens csv file
        with self.csv_path.open(newline="", encoding="utf-8-sig") as file:
            lines = file.readlines()
        reader = csv.DictReader(lines)
        fieldnames = reader.fieldnames
        
        #gets current id and adds
        next_id = max((int(row["MonsterID"]) for row in reader), default=0) + 1

        #writes entered data into csv file row
        with self.csv_path.open("a", newline="", encoding="utf-8") as file:
            if lines and not lines[-1].endswith(("\n", "\r")):
                file.write("\r\n")
            csv.DictWriter(file, fieldnames=fieldnames).writerow({
                **values,
                "MonsterID": next_id,
            })

    #creates and loads all graphs into tabs and displays them
    def show_graphs(self):
        
        #loadfs and creates all figures from other modules
        db_path = sql_queries.csv_convertor_to_SQL(self.csv_path)
        sql_queries.show_sales_reports(db_path)
        figures = data_visualization.create_sales_figures(data_visualization.load_sales(db_path))
        self.clear_page()
        ttk.Button(self.page, text="Back", command=self.show_home).pack(anchor="w", ipadx=8, ipady=3)
        tabs = ttk.Notebook(self.page)
        tabs.pack(fill="both", expand=True, pady=(8, 0))
        tk_backend = matplotlib.backends.backend_registry.load_backend_module("TkAgg")
        
        #makes graphs into tabs to click through
        for title, figure in figures.items():
            tab = ttk.Frame(tabs)
            tabs.add(tab, text=title)
            canvas = tk_backend.FigureCanvas(figure, master=tab)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True)
