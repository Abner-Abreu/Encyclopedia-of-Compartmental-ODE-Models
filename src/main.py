import tkinter as tk

from gui.app import App


def main():
    root = tk.Tk()
    App(root, None)  # Placeholder; wired via container in Phase 8
    root.mainloop()


if __name__ == "__main__":
    main()
