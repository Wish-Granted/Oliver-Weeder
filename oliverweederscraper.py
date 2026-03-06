from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
import selenium.common.exceptions

from pynput import keyboard
import pyperclip

from time import sleep

from tkinterhelper import *
from tkinter import ttk

SCRIPT_DIRECTORY: str = os.path.dirname(os.path.abspath(__file__))
default_font: str = "Bahnschrift"
first_launch = True
assets: dict
window_dimensions = {"x": 500, "y":425}

def init_style_sheet() -> None:
    ttk_styles.configure("TButton",
                font=(default_font, 12),
                borderwidth=5)

def startup() -> None:
    global first_launch, ttk_styles

    if first_launch == True:
        root: Tk = Tk()
        ttk_styles = ttk.Style()
        init_style_sheet()
        assets = do_load_images(SCRIPT_DIRECTORY)

        root.wm_iconphoto(False, assets["other"]["app_icon"])
        root.title("SCBO Oliver Weeder")

        frame_Window = Frame(root, bg="#f0f0f0", border=5, relief=None)
        frame_Window.pack(expand=True, fill="both")

        first_launch = False

        window_dimensions = {"x": 300, "y":450}
        update_window_size(root, window_dimensions["x"], window_dimensions["y"], centered=True)

    title: Label = Label(frame_Window, text="SCBO Oliver Weeder", font=(default_font, 18, "bold"))
    title.place(relx=0.5, rely=0.15, anchor=CENTER)

    logo: Label = Label(frame_Window, image=assets["main_menu"]["logo"])

    button_start: Button = ttk.Button(frame_Window, text="Start")

    logo.place(relx=0.5, rely=0.5, anchor=CENTER)
    button_start.place(relx=0.5, rely=0.85, anchor=CENTER)

    root.mainloop()

def main() -> None:
    startup()

if __name__ == "__main__":
    main()