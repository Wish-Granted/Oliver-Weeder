from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
import selenium.common.exceptions

from pynput import keyboard
import pyperclip

from tkinter import messagebox

from time import sleep

keyboard_controller = keyboard.Controller()
program_running = True

def on_any_key_press(key):
    global program_running
    try:
        if key == keyboard.Key.f2:
            pass
        elif key == keyboard.Key.f10:
            program_running = False
    except AttributeError:
        print("WHAT!?!")

def on_release(key):
    try:
        if key == keyboard.Key.f2:
            return False
        if key == keyboard.Key.f10:
            return False
    except AttributeError:
        print("WHAT!?!")

def wait_for_key():
    with keyboard.Listener(on_press=on_any_key_press, on_release=on_release) as listener:
        listener.join()

def start_browser() -> None:
    global driver, wait
    driver = webdriver.Chrome()

    driver.get("https://librarya.bne.catholic.edu.au/oliver/circulation/circulationDesk/dialog.do?_open=1")

    wait = WebDriverWait(driver, 99999)

def main() -> None:
    print("\n")
    print("          Welcome to the          ")
    print("         Oliver Weeder!!!         ")
    print(                                    )
    print("""                         
          -*+*******++-      
        +*******=. :****+    
       -#*******=. .+****-   
      +*******************+  
     :+******+-    #******+- 
     +******+. .  =********+ 
     :+*******#-  #********- 
      +********  =********+  
       -******=  +*******=   
        +*****. -*******+    
          -*+*******+*-      """
    )
    print(                                    )
    print("----------------------------------")
    print("                                  ")
    print("      Hit \"ENTER\" to start        ")
    print(                                    )
    print("   Please do not touch anything,  ")
    print("     while program is starting    ")
    input()
    print("    login with your credentials   ")
    print(                                    )

    start_browser()

    try:
        open_return_weeding_windows()
        return_and_weed_from_clipboard()
    except (selenium.common.exceptions.NoSuchWindowException, selenium.common.exceptions.InvalidSessionIdException):
        print(                                    )
        print("      Window has been closed,     ")
        print("      hit \"ENTER\" to restart      ")
        input()
        print("\n\n\n\n\n\n\n\n\n\n")
        main()

def open_return_weeding_windows() -> None:
    global return_window, weed_window, barcode_input, weed_input, weed_confirm
    wait.until(EC.presence_of_element_located((By.NAME, "corporationAlias")))
    dropdown = Select(driver.find_element(By.NAME, "corporationAlias"))
    dropdown.select_by_value("SCBO") 
    submit_button = driver.find_element(By.XPATH, "//button[text()='GO']")
    submit_button.click()

    with keyboard_controller.pressed(keyboard.Key.cmd):   # Windows key
        keyboard_controller.press(keyboard.Key.left)
        keyboard_controller.release(keyboard.Key.left)

    sleep(0.5)

    keyboard_controller.press(keyboard.Key.esc)
    keyboard_controller.release(keyboard.Key.esc)

    sleep(0.2)

    #click brisbane catholic education
    bce_button = wait.until(EC.element_to_be_clickable((By.XPATH, '//*[@id="logonForm"]/div[1]/div[1]/a')))
    bce_button.click()


    print("looking for return search bar...")
    #wait until return serach bar is found
    barcode_input = wait.until(EC.presence_of_element_located((By.ID, "circDeskUserText")))
    return_button = wait.until(EC.presence_of_element_located((By.XPATH, '//*[@id="returnButton"]/button')))
    return_button.click()
    print("\nreturn search bar found.")
    return_window = driver.current_window_handle

    print("looking for weed input bar...")
    barcode_input = wait.until(EC.presence_of_element_located((By.ID, "circDeskUserText")))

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

    with keyboard_controller.pressed(keyboard.Key.cmd):   # Windows key
        keyboard_controller.press(keyboard.Key.right)
        keyboard_controller.release(keyboard.Key.right)

    #open cataloguing drop down
    cataloguing_button = wait.until(EC.presence_of_element_located((By.XPATH, '//*[@id="menu_cataloguing"]'))) 
    cataloguing_button.click()
    #open weeding interface
    weeding_button = wait.until(EC.element_to_be_clickable((By.XPATH, '//*[@id="menuItem_weeding"]'))) 
    weeding_button.click()

    #wait until weed input is found
    weed_input = wait.until(EC.presence_of_element_located((By.ID, "weedItemForm_barcodes")))
    print("weed input bar found")

    print("looking for weed confirm button...")
    #wait until weed confirm is found
    weed_confirm = wait.until(EC.presence_of_element_located((By.NAME, "inputButton_barcodes")))
    print("weed confirm button found\n")   

def return_and_weed_from_clipboard():
    #when f2 is pressed, get the clipboard and paste in return and weeding bars
    print(                                    )
    print("    Copy your Oliver Number and   ")
    print("            press \"F2\"            ")
    print("        to return and weed        ")
    print(                                    )
    while program_running:
        driver.switch_to.window(return_window)
        print("waiting for f2")
        wait_for_key()
        oliver_number = pyperclip.paste()
        print(f"clipboard found: {oliver_number}")
        if oliver_number[0] != "E":
            messagebox.showerror("Error", "Clipboard does not start with E or is not an oliver number")
            continue
        if not program_running:
            break
        barcode_input.send_keys(oliver_number)
        barcode_input.send_keys(u'\ue007') #\ue007 = enter

        driver.switch_to.window(weed_window)
        weed_input.clear()
        weed_input.send_keys(oliver_number)
        weed_confirm.click()

if __name__ == "__main__":
    main()