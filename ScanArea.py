import tkinter as tk
from Controller.ScannerController import ScannerController
from pynput import keyboard
import logging


def on_press(key):
    try:
        if key.char == 'a':
            app.start_sweep()
        if key.char == 'b':
            app.view.notebook.select(1)
        if key.char == 'c':
            app.view.notebook.select(0)
    except AttributeError:
        logging.error(f"Error: {key} is not a valid key. {AttributeError}")

def start_listener():
    listener = keyboard.Listener(on_press=on_press)
    listener.start()


if __name__ == "__main__":
    root = tk.Tk()
    app = ScannerController(root)
    start_listener()
    root.mainloop()