'''
Author: Armand Meijers
Date: 2026-11-27
Description: functions for executing SQL queries and interacting with the database.
'''

#imports
import ttkbootstrap as ttk

#Main ui initializer
class MainApp(ttk.Window):
    def __init__(self):
        super().__init__()

        self.title("AutoClicker v1")
        self.geometry("500x400")
        self.maxsize(280,150)
        self.minsize(280,150)