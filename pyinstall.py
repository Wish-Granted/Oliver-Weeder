import PyInstaller.__main__
import sys

# 1. Determine the correct separator for the OS
# Windows uses ';', Mac/Linux uses ':'
sep = ';' if sys.platform == 'win32' else ':'

# 2. Determine the driver filename and icon
if sys.platform == 'win32':
    driver_name = "chromedriver.exe"
    icon_name = "app_icon.ico"
else:
    driver_name = "chromedriver"
    icon_name = "app_icon.icns"

PyInstaller.__main__.run([
    "oliverweederscraper.py",
    "--onefile",
    "--noconsole",
    f"--add-data=assets{sep}assets",
    f"--add-data={driver_name}{sep}.",
    f"--icon={icon_name}",
    "--hidden-import=selenium",
    "--hidden-import=selenium.webdriver",
    "--hidden-import=selenium.webdriver.chrome.webdriver",
    "--hidden-import=selenium.webdriver.chrome.service",
    "--hidden-import=selenium.webdriver.chrome.options",
    "--hidden-import=selenium.webdriver.common.by",
    "--hidden-import=selenium.webdriver.common.keys",
    "--hidden-import=selenium.webdriver.common.action_chains",
    "--hidden-import=selenium.webdriver.support.ui",
    "--hidden-import=selenium.webdriver.support.expected_conditions",
    "--collect-submodules=selenium",
])