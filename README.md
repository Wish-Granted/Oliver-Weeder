# Oliver Weeder

A desktop app that speeds up weeding library items in Oliver. Highlight a barcode, press a key, and the app returns the item and adds it to Oliver’s weeding list.

It is set up for the SCBO library on Brisbane Catholic Education’s Oliver system, and you need a BCE login to use it.

> **Note:** the app adds barcodes to the weeding list but does not submit it. Check the list in the Weeding panel and finish the weed in Oliver yourself.

## Features

- **Weed by keypress:** highlight a barcode and press the keybind (default `F12`; click the key name to change it).
- **Bulk upload:** load a `.txt` or `.csv` file of barcodes. For text files, set the separator (default is one per line). For CSV files, pick the barcode column. You can cancel part way, and failed items are marked red.
- **Manual entry:** type a barcode and click **Enter**.
- **History:** search, sort and clear previously weeded items.
- **Always on top:** keep the window above other apps.

## Install

Download the zip for your computer from the [Releases page](https://github.com/Wish-Granted/Oliver-Weeder/releases).

### Windows

1. Extract the whole zip.
2. Open the `OliverWeeder` folder and run `OliverWeeder.exe`. Keep the other files beside it.
3. If SmartScreen appears, click **More info** → **Run anyway**.

### macOS (Apple Silicon)

1. Unzip and move `OliverWeeder.app` to **Applications**.
2. Open it. The app isn’t notarised, so if macOS blocks it, go to **System Settings → Privacy & Security** and click **Open Anyway**.
3. Grant the permissions below, then quit and reopen the app.

## macOS permissions

The app needs these to see your keybind while you’re in another app and to copy the highlighted barcode. A prompt may not appear, so here is how to add them by hand.

| macOS version | Where to add OliverWeeder |
| --- | --- |
| 27.3 or later | Privacy & Security → **System & App Protection Override** |
| Earlier | Privacy & Security → **Accessibility** |

1. Open **System Settings** and go to the pane above.
2. Click **+**, choose `OliverWeeder.app` from Applications, and turn it on. On 27.3 or later, allow control of the **entire Mac and all apps**.
3. Go to **Privacy & Security → Input Monitoring** and add it there too.
4. Quit and reopen the app.

On 27.3 or later, the app won’t be accepted under **Accessibility**, which is now for assistive technologies. On a school-managed Mac, you may need an administrator.

### Stopped working after an update?

macOS can ignore an old permission after a new build, even if it still looks switched on. Remove OliverWeeder from both lists with **−**, then add it again.

On a laptop keyboard you may need to press **Fn + F12**.

## Troubleshooting

| Problem | Try this |
| --- | --- |
| “Please wait for the oliver pages to load” | Wait for both panels to finish loading. |
| “Failed to get clipboard” | Check the barcode is still highlighted. On macOS, check the permissions. |
| Keybind does nothing in other apps | On macOS, redo the permission steps. |

Logs are saved here:

- macOS: `~/Library/Application Support/SCBO/OliverWeeder/logs/`
- Windows: `%APPDATA%\SCBO\OliverWeeder\logs\`

## Privacy

Weeding history, including **borrower names**, and your login session are stored on the computer, in the folder above `logs`. Don’t share that folder, and take care on shared computers.

## Run from source

Requires Python 3.12.

```bash
pip install -r requirements.txt
python app.py          # add --debug for more logging
```

On macOS, running from source means granting permissions to your terminal or editor instead.
