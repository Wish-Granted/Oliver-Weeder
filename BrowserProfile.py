from pathlib import Path

from PySide6.QtCore import QStandardPaths
from PySide6.QtWebEngineCore import QWebEngineProfile, QWebEngineDownloadRequest

BASE_DIR = base = Path(QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppDataLocation))

profile = None

def get_profile() -> QWebEngineProfile:
    global profile
    if profile is None:
        profile = QWebEngineProfile("OliverWeeder")
        profile.setPersistentStoragePath(str(BASE_DIR / "webprofile" / "storage"))
        profile.setCachePath(str(BASE_DIR / "webprofile" / "cache"))
        profile.setPersistentCookiesPolicy(QWebEngineProfile.PersistentCookiesPolicy.ForcePersistentCookies)
        profile.downloadRequested.connect(_on_download)
    return profile

IMAGE_DIR = BASE_DIR / "resource_images"
IMAGE_DIR.mkdir(exist_ok=True)

pending_downloads = {} # download file name: callback(path or None)

def _on_download(req: QWebEngineDownloadRequest):
    name = req.downloadFileName()
    callback = pending_downloads.pop(name, None)

    req.setDownloadDirectory(str(IMAGE_DIR.resolve()))
    req.setDownloadFileName(name)

    def on_state(state):
        if state == QWebEngineDownloadRequest.DownloadState.DownloadCompleted:
            if callback:
                callback(IMAGE_DIR / name)
        elif state in (QWebEngineDownloadRequest.DownloadState.DownloadCancelled, QWebEngineDownloadRequest.DownloadState.DownloadInterrupted):
            if callback:
                callback(None)

    req.stateChanged.connect(on_state)
    req.accept()

def request_image_download(page, url, file_name, callback):
    (IMAGE_DIR / file_name).unlink(missing_ok=True)   # avoid clashes with an old file
    pending_downloads[file_name] = callback
    page.download(url, file_name)