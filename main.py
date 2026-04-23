from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from gui import MainWindow


def main() -> None:
    root = tk.Tk()
    ttk.Style().theme_use("clam")
    MainWindow(root)
    root.mainloop()


if __name__ == "__main__":
    main()

