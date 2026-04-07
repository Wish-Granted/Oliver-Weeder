from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
import selenium.common.exceptions

from pynput import keyboard
import pyperclip

from time import sleep

import threading

from tkinterhelper import *

debug = True

SCRIPT_DIRECTORY: str = os.path.dirname(os.path.abspath(__file__))
default_font: str = "Bahnschrift"
first_launch = True
assets: dict
WINDOW_DIMENSIONS = {"x": 500, "y":450}

keyboard_controller = keyboard.Controller()

def init_style_sheet() -> None:
    ttk_styles.configure("TButton",
                font=(default_font, 12),
                borderwidth=5)
    ttk_styles.configure("Small.TButton",
                font=(default_font, 10),
                borderwidth=5),
    ttk_styles.configure("Custom.TCheckbutton",
                font=(default_font, 10))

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

    update_window_size(root, WINDOW_DIMENSIONS["x"], WINDOW_DIMENSIONS["y"], centered=True)

    title: Label = Label(frame_Window, text="SCBO Oliver Weeder", font=(default_font, 18, "bold"))
    title.place(relx=0.5, rely=0.15, anchor=CENTER)

    logo: Label = Label(frame_Window, image=assets["main_menu"]["logo"])

    button_start: Button = ttk.Button(frame_Window, text="Start", command=lambda: do_clear_frame(frame_Window, lambda: run_mode_selection(root, frame_Window)))

    logo.place(relx=0.5, rely=0.5, anchor=CENTER)
    button_start.place(relx=0.5, rely=0.85, anchor=CENTER)

    root.mainloop()

def run_mode_selection(root: Tk, frame_Window: Frame) -> None:

    title: Label = Label(frame_Window, text = "Select your mode", font=(default_font, 18, "bold"))

    title.place(relx=0.5, rely=0.1, anchor=CENTER)

    def on_mode_selected(mode_number: int = 0):
        do_clear_frame(frame_Window)
        run_set_up(root, frame_Window, mode_number)

    modes_frame: Frame = Frame(frame_Window)

    mode_1_frame: CTkFrame = CTkFrame(modes_frame, fg_color="transparent")
    classic_label: CTkLabel = CTkLabel(mode_1_frame, text = "Classic", font=(default_font, 16))
    classic_description: CTkLabel = CTkLabel(mode_1_frame, text = "Copy oliver number from planner\nand hit f2 to return and weed", font=(default_font, 12))
    classic_example: ttk.Label = ttk.Label(mode_1_frame, text="", image=assets["mode_selection"]["mode_1_example"], borderwidth=2)
    classic_select: ttk.Button = ttk.Button(mode_1_frame, text="Select", style="Small.TButton", command=lambda: on_mode_selected())
    bind_all_children(mode_1_frame, {"<ButtonRelease-1>": lambda event: on_mode_selected(1),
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
    centre_line.pack(side=LEFT, padx=30)

    mode_2_frame: CTkFrame = CTkFrame(modes_frame, fg_color="transparent")
    new_label: CTkLabel = CTkLabel(mode_2_frame, text = "CSV Upload", font=(default_font, 16))
    new_description: CTkLabel = CTkLabel(mode_2_frame, text = "Upload a CSV of oliver numbers\nor a text file seperated by comma", font=(default_font, 12))
    new_example: ttk.Label = ttk.Label(mode_2_frame, text="", image=assets["mode_selection"]["mode_2_example"], borderwidth=2)
    new_select: ttk.Button = ttk.Button(mode_2_frame, text="Select", style="Small.TButton", command=lambda: on_mode_selected(2))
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

def run_set_up(root: Tk, frame_Window: Frame, mode_number: int) -> None:
    raise_above_all(root, True, True)

    def open_chrome_window():
        global driver, wait
        insert_into_text_widget(startup_logs, "loading...\nplease do not touch the mouse")

        driver = webdriver.Chrome()

        insert_into_text_widget(startup_logs, "Opened window")

        if debug:
            driver.get("file:///C:/Users/DylanGrant/OneDrive - Brisbane Catholic Education/Documents/Projects/Python Projects/OliverWeeder!/oliver_mock.html")
        else:
            driver.get("https://librarya.bne.catholic.edu.au/oliver/circulation/circulationDesk/dialog.do?_open=1")

        wait = WebDriverWait(driver, 99999)

        try:
            global return_window, weed_window, barcode_input, weed_input, weed_confirm
            if debug:
                # Skip SSO/login for debug
                insert_into_text_widget(startup_logs, "DEBUG: skipping login")
            if not debug:
                wait.until(EC.presence_of_element_located((By.NAME, "corporationAlias")))
                dropdown = Select(driver.find_element(By.NAME, "corporationAlias"))
                dropdown.select_by_value("SCBO") 
                submit_button = driver.find_element(By.XPATH, "//button[text()='GO']")
                submit_button.click()
                insert_into_text_widget(startup_logs, "Navigated to SSO")

            with keyboard_controller.pressed(keyboard.Key.cmd):   # Windows key
                keyboard_controller.press(keyboard.Key.left)
                keyboard_controller.release(keyboard.Key.left)

            sleep(0.5)

            keyboard_controller.press(keyboard.Key.esc)
            keyboard_controller.release(keyboard.Key.esc)

            sleep(0.2)
            insert_into_text_widget(startup_logs, "Moved window to the left")
            raise_above_all(root)

            if not debug:
                driver.refresh()

                #click brisbane catholic education
                bce_button = wait.until(EC.element_to_be_clickable((By.XPATH, '//*[@id="logonForm"]/div[1]/div[1]/a')))
                bce_button.click()
                insert_into_text_widget(startup_logs, "Please sign in")

            #wait until return serach bar is found
            barcode_input = wait.until(EC.presence_of_element_located((By.ID, "circDeskUserText")))
            return_button = wait.until(EC.presence_of_element_located((By.XPATH, '//*[@id="returnButton"]/button')))
            return_button.click()
            return_window = driver.current_window_handle

            barcode_input = wait.until(EC.presence_of_element_located((By.ID, "circDeskUserText")))
            insert_into_text_widget(startup_logs, "Return menu found")
            
            if not debug:
                #open management window
                management_button = wait.until(EC.presence_of_element_located((By.XPATH, '//*[@id="window_management"]')))
                management_button.click()

            #wait until 2 windows
            wait.until(EC.number_of_windows_to_be(2))
            #check all windows for weed window, switch to weed window
            for window_handle in driver.window_handles:
                if window_handle != return_window:
                    weed_window = window_handle
                    break
            driver.switch_to.window(weed_window)
            insert_into_text_widget(startup_logs, "New window opened")

            with keyboard_controller.pressed(keyboard.Key.cmd):   # Windows key
                keyboard_controller.press(keyboard.Key.right)
                keyboard_controller.release(keyboard.Key.right)
            insert_into_text_widget(startup_logs, "Moved window to the right")
            raise_above_all(root)

            if not debug:
                #open cataloguing drop down
                cataloguing_button = wait.until(EC.presence_of_element_located((By.XPATH, '//*[@id="menu_cataloguing"]'))) 
                cataloguing_button.click()
                #open weeding interface
                weeding_button = wait.until(EC.element_to_be_clickable((By.XPATH, '//*[@id="menuItem_weeding"]'))) 
                weeding_button.click()

            #wait until weed input is found
            weed_input = wait.until(EC.presence_of_element_located((By.ID, "weedItemForm_barcodes")))

            #wait until weed confirm is found
            weed_confirm = wait.until(EC.presence_of_element_located((By.NAME, "inputButton_barcodes")))
            insert_into_text_widget(startup_logs, "weed menu found")

            do_clear_frame(frame_Window, on_finish=lambda: run_classic_mode(root, frame_Window) if mode_number == 1 else run_upload_mode(root, frame_Window))
        except (selenium.common.exceptions.NoSuchWindowException, selenium.common.exceptions.InvalidSessionIdException, selenium.common.exceptions.WebDriverException):
            pass

    def start_setup_thread():
        # daemon=True ensures the thread closes if you close the main app
        setup_thread = threading.Thread(target=open_chrome_window, daemon=True)
        setup_thread.start()

    title: Label = Label(frame_Window, text = "Set up Oliver Weeder", font=(default_font, 18, "bold"))
    title.place(relx=0.5, rely=0.15, anchor=CENTER)

    description: Label = Label(frame_Window, text = "Click 'start' to begin set up\nplease do not touch anything except\nwhile signing in", font=(default_font, 12))
    description.place(relx=0.5, rely=0.325, anchor=CENTER)

    def on_start():
        start.place_forget()
        startup_logs.place(relx=0.5, rely=0.425, anchor="n")
        start_setup_thread()

    start: ttk.Button = ttk.Button(frame_Window, text="Start", style="Small.TButton", command=lambda: on_start())
    start.place(relx=0.5, rely=0.5, anchor=CENTER)

    startup_logs: ScrolledText = ScrolledText(frame_Window, width=30, height=14)

def run_classic_mode(root: Tk, frame_Window: Frame) -> None:
    raise_above_all(root)

    current_keybind = "F2"
    listener = None

    title: Label = Label(frame_Window, text = "Begin weeding", font=(default_font, 18, "bold"))
    title.place(relx=0.5, rely=0.02, anchor=CENTER)

    instructions: Label = Label(frame_Window, text = f"Highlight an oliver number\nand hit '{current_keybind.upper()}' to return and weed it", font=(default_font, 12))
    instructions.place(relx=0.5, rely=0.12, anchor=CENTER)

    def start_key_listener():
        nonlocal listener
        if listener:
            listener.stop()

        def on_press(key):
            try:
                key_name = key.char.lower() if key.char else None
            except AttributeError:
                key_name = str(key).replace("Key.", "")

            if key_name == current_keybind.lower():
                with keyboard_controller.pressed(keyboard.Key.ctrl):
                    keyboard_controller.press("c")
                    keyboard_controller.release("c")
                driver.switch_to.window(return_window)

                oliver_number = pyperclip.paste()
                if oliver_number[0].lower() != "e" and oliver_number[0].lower() != "a" and oliver_number[0:2].lower() != "pw" and oliver_number[0].lower() != "r":
                    messagebox.showerror("Error", "Clipboard does not start with E or is not an oliver number")
                barcode_input.send_keys(oliver_number)
                barcode_input.send_keys(u'\ue007') #\ue007 = enter

                wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "td.circDeskRecordLink div.circDesk")))
                return_info_element = driver.find_element(By.CSS_SELECTOR, "td.circDeskRecordLink div.circDesk")
                insert_log(f"{oliver_number}: {return_info_element.text}", pady=(3,3))

                driver.switch_to.window(weed_window)
                weed_input.clear()
                weed_input.send_keys(oliver_number)
                weed_confirm.click()

        listener = keyboard.Listener(on_press=on_press)
        listener.start()  # non-blocking

    def on_closing():
        nonlocal listener
        if listener:
            listener.stop()
        root.destroy()

    # Bind the window close button (X) to our cleanup function
    root.protocol("WM_DELETE_WINDOW", on_closing)

    def change_keybind(root):    
        # Create popup window
        popup_change_keybind = Toplevel(root)
        raise_above_all(popup_change_keybind, False, True)
        popup_change_keybind.title("Set Keybind")
        popup_dimensions = {"x": 250, "y":100}
        update_window_size(popup_change_keybind, popup_dimensions["x"], popup_dimensions["y"], centered=True)
        popup_change_keybind.grab_set()  # Make it modal

        prompt = Label(popup_change_keybind, text="Press any key...")
        prompt.pack(expand=True)

        def on_key(event):
            nonlocal current_keybind
            current_keybind = event.keysym.lower()
            print(f"New keybind set: {current_keybind}")       # Return the key to your main app
            instructions.config(text=f"Highlight an oliver number\nand hit '{current_keybind.upper()}' to return and weed it")
            status.config(text=f"Waiting for '{current_keybind.upper()}' press")
            popup_change_keybind.destroy()     # Close popup
            start_key_listener()

        popup_change_keybind.bind("<Key>", on_key)
        popup_change_keybind.focus_set()

    change_keybind_button: ttk.Button = ttk.Button(frame_Window, text="Change keybind", style="Small.TButton", command=lambda: change_keybind(root))
    change_keybind_button.place(relx=0.5, rely=0.22, anchor=CENTER)
    status: Label = Label(frame_Window, text=f"Waiting for '{current_keybind.upper()}' press", font=(default_font, 10))
    status.place(relx=0.5, rely=0.275, anchor=CENTER)

    def on_toggle_always_on_top():
        if is_always_on_top.get() == 1:
            raise_above_all(root, focus=True, keep_above=True)
        else:
            raise_above_all(root, focus=False, keep_above=False)

    is_always_on_top = IntVar(value=0)
    option_always_on_top: ttk.Checkbutton = ttk.Checkbutton(frame_Window, text="Always on top?", takefocus=0, variable=is_always_on_top, command=on_toggle_always_on_top)
    option_always_on_top.place(relx=0.5, rely=0.33, anchor=CENTER)

    log_border_frame: CTkFrame = CTkFrame(frame_Window, height=250, width=450, border_width=2, corner_radius=10, fg_color="#e0e0e0", border_color="#000000")
    log_border_frame.place(relx=0.5, rely=0.38, anchor='n')
    log_frame: CTkScrollableFrame = CTkScrollableFrame(log_border_frame, width=430, height=230, fg_color="transparent")
    log_frame.pack(padx=10, pady=10, fill=BOTH, expand=True)

    def insert_log(text: str = "", pady: int | tuple[int] = 5):
        CTkLabel(log_frame, text=text).pack(pady=pady)

    start_key_listener()

def run_upload_mode(root: Tk, frame_Window: Frame) -> None:
    ...

def main() -> None:
    run_main_menu()

if __name__ == "__main__":
    main()