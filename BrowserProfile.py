from pathlib import Path

from PySide6.QtCore import QStandardPaths
from PySide6.QtWebEngineCore import QWebEngineProfile

profile = None

def get_profile() -> QWebEngineProfile:
    global profile
    if profile is None:
        base = Path(QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppDataLocation))
        profile = QWebEngineProfile("OliverWeeder")
        profile.setPersistentStoragePath(str(base / "webprofile" / "storage"))
        profile.setCachePath(str(base / "webprofile" / "cache"))
        profile.setPersistentCookiesPolicy(QWebEngineProfile.PersistentCookiesPolicy.ForcePersistentCookies)
    return profile