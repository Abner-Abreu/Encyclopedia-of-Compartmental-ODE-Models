"""GUI entry point for the Encyclopedia of Compartmental ODE Models."""

import tkinter as tk

from ..container import build_container
from .app import App


def main():
    container = build_container()
    root = tk.Tk()
    App(root, container)  # Tkinter gets the container with use cases
    root.mainloop()


if __name__ == "__main__":
    main()
