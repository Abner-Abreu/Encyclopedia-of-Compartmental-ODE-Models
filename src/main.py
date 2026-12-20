import tkinter as tk

import database as data
import services as ser
from gui.app import App


def main():
    data.init_db()
    root = tk.Tk()
    service = ser.ServiceHandler()
    app = App(root, service)
    root.mainloop()


if __name__ == "__main__":
    main()
