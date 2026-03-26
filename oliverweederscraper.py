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

SCRIPT_DIRECTORY: str = os.path.dirname(os.path.abspath(__file__))
default_font: str = "Bahnschrift"
first_launch = True
assets: dict
window_dimensions = {"x": 500, "y":425}

def init_style_sheet() -> None:
    ttk_styles.configure("TButton",
                font=(default_font, 12),
                borderwidth=5)
    ttk_styles.configure("Small.TButton",
                font=(default_font, 10),
                borderwidth=5)

def run_main_menu() -> None:
    global first_launch, ttk_styles, assets

    if first_launch == True:
        root: CTk = CTk()
        ttk_styles = ttk.Style()
        init_style_sheet()
        assets = do_load_images(SCRIPT_DIRECTORY, {
                                                "mode_1_example.png": {"zoom_x": 0.2, "zoom_y": 0.2},
                                                "mode_2_example.png": {"zoom_x": 0.2, "zoom_y": 0.2}
                                                }
        )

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

    button_start: Button = ttk.Button(frame_Window, text="Start", command=lambda: do_clear_frame(frame_Window, lambda: run_mode_selection(root, frame_Window)))

    logo.place(relx=0.5, rely=0.5, anchor=CENTER)
    button_start.place(relx=0.5, rely=0.85, anchor=CENTER)

    root.mainloop()

def run_mode_selection(root: Tk, frame_Window: Frame) -> None:
    window_dimensions = {"x": 575, "y":300}
    update_window_size(root, window_dimensions["x"], window_dimensions["y"], centered=True)

    title: Label = Label(frame_Window, text = "Select your mode", font=(default_font, 18, "bold"))

    title.place(relx=0.5, rely=0.1, anchor=CENTER)

    def on_mode_selected(mode_number: int = 0):
        do_clear_frame(frame_Window)

    modes_frame: Frame = Frame(frame_Window)

    mode_1_frame: CTkFrame = CTkFrame(modes_frame, fg_color="transparent")
    classic_label: CTkLabel = CTkLabel(mode_1_frame, text = "Classic", font=(default_font, 16))
    classic_description: CTkLabel = CTkLabel(mode_1_frame, text = "Copy oliver number from planner\nand hit f2 to return and weed", font=(default_font, 12))
    classic_example: ttk.Label = ttk.Label(mode_1_frame, text="", image=assets["mode_selection"]["mode_1_example"], borderwidth=2)
    classic_select: ttk.Button = ttk.Button(mode_1_frame, text="Select", style="Small.TButton", command=lambda: on_mode_selected())
    bind_all_children(mode_1_frame, {"<ButtonRelease-1>": lambda event: on_mode_selected(),
                                     "<Enter>"          : lambda event: event.widget.config(cursor="hand2"),
                                     "<Leave>"          : lambda event: event.widget.config(cursor="")
                                     }
    )

    mode_1_frame.pack(side=LEFT, ipadx=10, ipady=5)
    classic_label.pack(side="top", pady=5)
    classic_description.pack(side="top")
    classic_example.pack(side="top", pady=10)
    classic_select.pack(side="top")

    centre_line: Frame = Frame(modes_frame, height=150, width=2, background="#000000")
    centre_line.pack(side=LEFT, padx=50)

    mode_2_frame: CTkFrame = CTkFrame(modes_frame, fg_color="transparent")
    new_label: CTkLabel = CTkLabel(mode_2_frame, text = "CSV Upload", font=(default_font, 16))
    new_description: CTkLabel = CTkLabel(mode_2_frame, text = "Upload a CSV of oliver numbers\nor a text file seperated by comma", font=(default_font, 12))
    new_example: ttk.Label = ttk.Label(mode_2_frame, text="", image=assets["mode_selection"]["mode_2_example"], borderwidth=2)
    new_select: ttk.Button = ttk.Button(mode_2_frame, text="Select", style="Small.TButton", command=lambda: on_mode_selected())
    bind_all_children(mode_2_frame, {"<ButtonRelease-1>": lambda event: on_mode_selected(),
                                     "<Enter>"          : lambda event: event.widget.config(cursor="hand2"),
                                     "<Leave>"          : lambda event: event.widget.config(cursor="")
                                     }
    )


    mode_2_frame.pack(side=LEFT, ipadx=10, ipady=5)
    new_label.pack(side="top", pady=5)
    new_description.pack(side="top")
    new_example.pack(side="top", pady=10)
    new_select.pack(side="top")

    modes_frame.place(relx=0.5, rely=0.575, anchor=CENTER)

def main() -> None:
    run_main_menu()

if __name__ == "__main__":
    main()