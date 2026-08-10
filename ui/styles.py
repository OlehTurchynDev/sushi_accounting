import tkinter as tk
from tkinter import ttk


def configure_styles(root: tk.Tk) -> None:
    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure("Card.TFrame", background="#ffffff", relief="flat")
    style.configure("Header.TLabel", background="#f4f5f7", font=(None, 18, "bold"))
    style.configure("StatTitle.TLabel", background="#ffffff", font=(None, 10, "bold"))
    style.configure("StatValue.TLabel", background="#ffffff", font=(None, 14, "bold"))
    style.configure("Action.TButton", font=(None, 10, "bold"), padding=10)
    style.configure("Treeview.Heading", font=(None, 10, "bold"))
    style.configure("Treeview", rowheight=28, font=(None, 10))
