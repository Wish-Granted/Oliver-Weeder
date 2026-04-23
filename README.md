# SCBO Oliver Weeder 🌿

**SCBO Oliver Weeder** is a specialized automation tool designed to streamline the "weeding" process within the **Oliver v5 Library Management System**. By automating the repetitive synchronization between the "Return" and "Weeding" interfaces, this tool saves significant time for library staff during collection maintenance.

---

## 🚀 Features

* **Dual Operational Modes:**
    * **Classic Mode:** Highlight an Oliver number in any application (PDF, Excel, etc.) and press a hotkey to instantly return and weed the item.
    * **CSV/Upload Mode:** Bulk process items by uploading a `.csv` or `.txt` file, or pasting a list directly from your clipboard.
* **Automated Browser Workflow:** Automatically handles logins (SSO support), tiles windows side-by-side, and navigates to the necessary modules.
* **Safety & Validation:** Automatically verifies barcode formats (e.g., checking for 'E', 'A', 'R', or 'PW' prefixes) to prevent errors.
* **Customizable Keybinds:** Set your preferred hotkey (default is `F2`) to trigger the weeding process.
* **Always-on-Top Interface:** A toggleable UI that stays visible over your browser for real-time status monitoring.

---

## 📦 Downloads

You can find the latest versions for Windows and macOS in the **[Releases](https://github.com/YOUR_USERNAME/YOUR_REPO_NAME/releases)** section.

| Platform | File Type | Notes |
| :--- | :--- | :--- |
| **Windows** | `.exe` | Portable executable; no Python installation required. |
| **macOS** | `.dmg` | Standard disk image for macOS installation. |

---

## 📖 How to Use

### 1. Initial Setup
1. Launch the application and click **Start**.
2. A Chrome window will open. **Avoid touching the mouse** while the bot automatically tiles the windows.
3. Log in to your Oliver system if prompted. The bot will wait until it detects the Return and Weed interfaces.

### 2. Mode Selection
* **Classic Mode:** Highlight an Oliver number on your screen and hit your designated hotkey (e.g., `F2`). The bot copies the number, returns the item in the first window, and weeds it in the second.
* **Upload Mode:** * **File:** Upload a `.csv` or `.txt`. For CSVs, you can select which column contains the barcodes.
    * **Clipboard:** Paste a list of numbers and define the separator (comma, newline, etc.).

---

## 🛠️ Technical Details

* **Language:** Python 3
* **Libraries:** * `Selenium`: Web automation and browser control.
    * `Tkinter` / `CustomTkinter`: Graphical User Interface.
    * `Pynput`: Global hotkey listening.
    * `Pyperclip`: Clipboard management.

---

## ⚠️ Disclaimer
*This tool is a third-party automation script and is not officially affiliated with Softlink or Oliver v5. Users should ensure they have the appropriate administrative permissions before performing batch weeding operations.*

