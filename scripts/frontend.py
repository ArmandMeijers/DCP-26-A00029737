'''
Author: Armand Meijers
Date: 2026-11-27
Description: frontend code for inferface
'''

#imports
import ttkbootstrap as ttk

#Main ui initializer
class MainApp(ttk.Window):
    def __init__(self):
        super().__init__()

        self.title("DCP data analysis ")
        self.geometry("900x600")
        self.minsize(600, 400)