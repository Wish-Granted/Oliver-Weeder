from tkinter import *
from tkinter import messagebox
from PIL import Image, ImageTk

import os

def get_dimensions(widget: Widget, string:bool = False) -> str:
    widget.winfo_toplevel().update()

    widget_height = widget.winfo_height()
    widget_width = widget.winfo_width()

    if string:
        return f"widget width: {widget_width}\nwidget height: {widget_height}"
    else:
        return widget_width, widget_height

def do_Use_Custom_Window_Title_Bar(root: Tk, text_colour: str, background_colour: str, font):
    root.overrideredirect(True)  # Remove the default title bar
    # Custom title bar
    title_bar = Frame(root, bg=background_colour, relief="raised", bd=0, height=30, border=2)
    title_bar.pack(fill=X)

    # Title text
    title_label = Label(title_bar, text=root.wm_title(), bg=background_colour, fg=text_colour) ######### make function stuff varible input stuff
    title_label.pack(side=LEFT, padx=10)

    # Close button
    close_button = Button(title_bar, text="X", bg="#aa0000", fg="white", command=root.destroy, bd=0)
    close_button.pack(side=RIGHT)

    # Dragging logic
    def start_move(event):
        root.x = event.x
        root.y = event.y

    def do_move(event):
        x = root.winfo_pointerx() - root.x
        y = root.winfo_pointery() - root.y
        root.geometry(f"+{x}+{y}")

    title_bar.bind("<Button-1>", start_move)
    title_bar.bind("<B1-Motion>", do_move)

    #print(get_dimensions(title_bar))

def do_load_images(SCRIPT_DIRECTORY: str = None) -> dict:
    if not SCRIPT_DIRECTORY:
        SCRIPT_DIRECTORY = os.path.dirname(os.path.abspath(__file__))

    """
    for each folder in "assets" directory

        add that folder as a key in the "assets" dictionary with an empy dictionary as the value
            
            add any children of that folder as a key value of the folders dictionary (name as key, ImageTk.PhotoImage as value) to be used in tkinter
    """
    assets = {}

    ASSET_DIRECTORY = os.path.join(SCRIPT_DIRECTORY, "assets")
    for folder in os.listdir(ASSET_DIRECTORY):
        assets[folder] = {}
        FOLDER_DIRECTORY = os.path.join(ASSET_DIRECTORY, folder)
        for asset in os.listdir(FOLDER_DIRECTORY):
            asset_path: str = os.path.join(FOLDER_DIRECTORY, asset)
            asset_image = Image.open(asset_path)
            asset_imagetk = ImageTk.PhotoImage(asset_image)
            assets[folder].update({asset[:len(asset)-4]: asset_imagetk})

    return assets

def do_clear_frame(main_frame: Frame, on_finish=lambda: None) -> None:
    widgets: list[Widget] = main_frame.winfo_children()
    def do_Destroy_Next_Widget(index=0):
        if index < len(widgets):
            widgets[index].destroy()
            do_Destroy_Next_Widget(index+1)            
        else:
            on_finish()
    do_Destroy_Next_Widget()

def get_inputs(*args):
    inputlist = []
    for input in args:
        if "text" in str(input):
            output = input.get(1.0, "end-1c")
        else:
            output = input.get()
        inputlist.append(output)
    return inputlist

def do_new_listbox(listbox: Listbox, new_list: list):
    listbox.delete(0, END)
    for item in new_list:
        listbox.insert(item)

def update_window_size(root: Tk, window_width: int = 500, window_height: int = 425, centered: bool = False) -> None:
    window_dimensions: dict = {"x":window_width, "y":window_height}

    if centered:
        root.geometry(f"{window_dimensions["x"]}x{window_dimensions["y"]}+{(root.winfo_screenwidth()//2)-(window_dimensions["x"]//2)}+{(root.winfo_screenheight()//2)-(window_dimensions["y"]//2)}")    
    elif not centered:
        root.geometry(f"{window_dimensions["x"]}x{window_dimensions["y"]}")
    
    root.wm_minsize(width=window_dimensions["x"], height=window_dimensions["y"])
    root.wm_maxsize(width=window_dimensions["x"], height=window_dimensions["y"])


if __name__ == "__main__":

    window_test = Tk()
    window_test.title("Test Window")
    window_test.geometry("400x300")
    label_test = Label(window_test, text="Elias is not a gooner", font="consolas")
    do_Use_Custom_Window_Title_Bar(window_test, text_colour="white", background_colour="#333333", font=("aptos", 11))

    label_test.pack()
    print(get_dimensions(label_test))

    window_test.mainloop()