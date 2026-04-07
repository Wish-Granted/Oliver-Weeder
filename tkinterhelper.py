from tkinter import *
from tkinter import messagebox
from tkinter.scrolledtext import ScrolledText
from PIL import Image, ImageTk

import os

from tkinter import ttk
from customtkinter import *

import ctypes

class frameButton(CTkFrame):
    """frame that can change colour on hover + on click!"""
    def __init__(self, master, normal_colour="#E0E0E0", hover_colour="#D5D5D5", click_colour="#C6C6C6", command=None, **kwargs):
        
        super().__init__(master, fg_color=normal_colour, **kwargs)

        self.normal_colour = normal_colour
        self.hover_colour = hover_colour
        self.click_colour = click_colour

        self.command = command
        self.is_hovered = False
        self.is_clicked = False

        # Bind events to this frame
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<ButtonPress-1>", self._on_click)
        self.bind("<ButtonRelease-1>", self._on_release)

    def add_children_bindings(self):
        """Binds on hover and onclick to children"""
        for widget in self.winfo_children():
            widget.bind("<Enter>", self._on_enter)
            widget.bind("<Leave>", self._on_leave)
            widget.bind("<ButtonPress-1>", self._on_click)
            widget.bind("<ButtonRelease-1>", self._on_release)

    
    def _on_enter(self, event=None):
        if not self.is_clicked:
            self.configure(fg_color=self.hover_colour)
            self.is_hovered = True
        else:
            self.configure(fg_color=self.click_colour)
            self.is_hovered = True

    def _on_leave(self, event=None):
        x, y = self.winfo_pointerxy()
        hovered_widget = self.winfo_containing(x, y)
        if is_descendant(hovered_widget, self):
            self.is_hovered = True
            if type(hovered_widget) == CTkCanvas:
                self.grab_set()
        else:
            self.configure(fg_color=self.normal_colour)
            self.is_hovered = False

    def _on_click(self, event=None):
        self.is_clicked = True
        self.configure(fg_color=self.click_colour)

    def _on_release(self, event=None):
        self.is_clicked = False
        if self.is_hovered:
            self.configure(fg_color=self.hover_colour)
            if self.command:
                self.command()

def get_dimensions(widget: Widget, string:bool = False) -> str:
    widget.winfo_toplevel().update()

    widget_height = widget.winfo_height()
    widget_width = widget.winfo_width()

    if string:
        return f"widget width: {widget_width}\nwidget height: {widget_height}"
    else:
        return widget_width, widget_height

def bind_all_children(parent_widget: Widget, event_handlers: dict[str:], bind_parent: bool = False):
    for child in parent_widget.winfo_children():
        for event, command in event_handlers.items():
            child.bind(event, command)
    if bind_parent:
        for event, command in event_handlers.items():
            child.bind(event, command)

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

def do_load_images(SCRIPT_DIRECTORY: str | None = None, images_to_resize: dict[str, dict[str, int | float]] | None = None) -> dict:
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

            if images_to_resize:

                if asset in images_to_resize.keys():
                    zoom = {"x": images_to_resize[asset]["zoom_x"], "y": images_to_resize[asset]["zoom_y"]}
                    original_size = asset_image.size
                    new_size = (int(original_size[0]*zoom["x"]), int(original_size[1]*zoom["y"]))
                    asset_image = asset_image.resize(new_size, Image.Resampling.LANCZOS)
            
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

def is_descendant(widget , ancestor):
    w = widget
    while w is not None:
        if w == ancestor:
            return True
        w = w.master
    return False

def insert_into_text_widget(text_widget: Text | ScrolledText, text: str):
    text_widget.config(state=NORMAL)
    text_widget.insert(END, text+"\n")
    text_widget.see(END)
    text_widget.config(state=DISABLED)

def raise_above_all(window: Tk, focus: bool = False, keep_above: bool = False):
    window.lift() # Brings window to top within its application
    window.attributes('-topmost', True) # Brings window above all other applications
    window.update() # Forces the window manager to process the request immediately
    if not keep_above:
        window.attributes('-topmost', False) # Allows other windows to cover it later
    if focus:
        window.focus_force() # Forces focus to the window

if __name__ == "__main__":

    window_test = Tk()
    window_test.title("Test Window")
    window_test.geometry("400x300")
    label_test = Label(window_test, text="Elias is not a gooner", font="consolas")
    do_Use_Custom_Window_Title_Bar(window_test, text_colour="white", background_colour="#333333", font=("aptos", 11))

    label_test.pack()
    print(get_dimensions(label_test))

    window_test.mainloop()