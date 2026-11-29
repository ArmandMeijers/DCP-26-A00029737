'''
Author: Armand Meijers
Date: 2026-11-27
Description: Home screen, sale entry and charts.
'''

#all imports
import csv
import datetime
import json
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
        self.notes_path = csv_path.with_name("graph_notes.json")
        self.title("DCP data analysis")
        self.geometry("900x600")
        self.minsize(600, 400)
        self.page = ttk.Frame(self, padding=12)
        self.page.pack(fill="both", expand=True)
        self.show_home()

    #CLEARS page content when called pressed
    def clear_page(self):
        for widget in self.page.winfo_children():
            widget.destroy()

    def show_home(self):
        self.clear_page()
        buttons = ttk.Frame(self.page)
        buttons.place(relx=0.5, rely=0.5, anchor="center")
        ttk.Button(buttons, text="Add data", command=self.show_add_data).pack(
            fill="x", pady=8, ipadx=44, ipady=12
        )
        ttk.Button(buttons, text="View graphs", command=self.show_graphs).pack(
            fill="x", pady=8, ipadx=44, ipady=12
        )

    def show_add_data(self):
        self.clear_page()
        ttk.Button(self.page, text="Back", command=self.show_home).pack(anchor="w", ipadx=8, ipady=3)
        form = ttk.Frame(self.page)
        form.pack(pady=16)
        now = datetime.datetime.now()
        fields = [
            ("Date", "Date (DD/MM/YYYY)", now.strftime("%d/%m/%Y")),
            ("Time", "Time (HH:MM)", now.strftime("%H:%M")),
            ("MonsterType", "Flavour", ""),
            ("Price", "Price (€)", ""),
            ("OnBrand", "On-brand?", "Yes"),
        ]
        self.entries = {}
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

        ttk.Button(form, text="Save sale", command=self.save_form).grid(
            row=len(fields), column=1, pady=10, ipadx=10, ipady=4
        )
        self.entries["MonsterType"].focus_set()

    def save_form(self):
        values = {column: entry.get().strip() for column, entry in self.entries.items()}
        try:
            self.save_sale(values)
        except (ValueError, OSError, csv.Error) as error:
            tkinter.messagebox.showerror("Could not save sale", str(error), parent=self)
            return
        tkinter.messagebox.showinfo("Sale saved", "The sale was added to the CSV.", parent=self)
        self.show_home()

    def save_sale(self, values):
        sale_date = datetime.datetime.strptime(values["Date"], "%d/%m/%Y").date()
        sale_time = datetime.time.fromisoformat(values["Time"])
        if not values["MonsterType"]:
            raise ValueError("Enter a flavour.")
        price = float(values["Price"])
        if not 0 < price <= 20:
            raise ValueError("Enter a price greater than €0 and at most €20.")

        with self.csv_path.open(newline="", encoding="utf-8-sig") as file:
            lines = file.readlines()
        reader = csv.DictReader(lines)
        fieldnames = reader.fieldnames
        next_id = max((int(row["MonsterID"]) for row in reader), default=0) + 1

        with self.csv_path.open("a", newline="", encoding="utf-8") as file:
            if lines and not lines[-1].endswith(("\n", "\r")):
                file.write("\r\n")
            csv.DictWriter(file, fieldnames=fieldnames).writerow({
                **values,
                "MonsterID": next_id,
                "Date": sale_date.strftime("%d/%m/%Y"),
                "Time": sale_time.isoformat(),
                "Price": price,
            })

    def show_graphs(self):
        db_path = sql_queries.csv_convertor_to_SQL(self.csv_path)
        sql_queries.show_sales_reports(db_path)
        figures = data_visualization.create_sales_figures(data_visualization.load_sales(db_path))
        self.graph_notes = {}
        if self.notes_path.exists():
            self.graph_notes = json.loads(self.notes_path.read_text(encoding="utf-8"))
        self.clear_page()
        ttk.Button(self.page, text="Back", command=self.show_home).pack(anchor="w", ipadx=8, ipady=3)
        tabs = ttk.Notebook(self.page)
        tabs.pack(fill="both", expand=True, pady=(8, 0))
        tk_backend = matplotlib.backends.backend_registry.load_backend_module("TkAgg")
        for title, figure in figures.items():
            tab = ttk.Frame(tabs)
            tabs.add(tab, text=title)
            self.add_note_box(tab, title)
            canvas = tk_backend.FigureCanvas(figure, master=tab)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True)

    def add_note_box(self, tab, title):
        notes = ttk.Frame(tab, padding=(8, 4))
        notes.pack(side="bottom", fill="x")
        ttk.Label(notes, text="Key takeaways").pack(anchor="w")

        editor = tkinter.Text(notes, height=3, width=1, wrap="word")
        editor.insert("1.0", self.graph_notes.get(title, ""))
        ttk.Button(
            notes, text="Save note", command=lambda: self.save_note(title, editor)
        ).pack(side="right", padx=(8, 0), ipadx=8, ipady=3)
        editor.pack(side="left", fill="x", expand=True)

    def save_note(self, title, editor):
        notes = {**self.graph_notes, title: editor.get("1.0", "end-1c")}
        try:
            self.notes_path.write_text(json.dumps(notes, indent=2, ensure_ascii=False), encoding="utf-8")
        except OSError as error:
            tkinter.messagebox.showerror("Could not save note", str(error), parent=self)
            return
        self.graph_notes = notes
        tkinter.messagebox.showinfo("Note saved", "Your takeaway was saved.", parent=self)
