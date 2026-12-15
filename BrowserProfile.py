from pathlib import Path

from PySide6.QtCore import QStandardPaths
from PySide6.QtWebEngineCore import QWebEngineProfile, QWebEngineDownloadRequest

profile = None

def base_dir():
    return Path(QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppDataLocation))

def image_dir():
    return base_dir() / "resource_images"

def get_profile() -> QWebEngineProfile:
    global profile
    if profile is None:
        profile = QWebEngineProfile("OliverWeeder")
        profile.setPersistentStoragePath(str(base_dir() / "webprofile" / "storage"))
        profile.setCachePath(str(base_dir() / "webprofile" / "cache"))
        profile.setPersistentCookiesPolicy(QWebEngineProfile.PersistentCookiesPolicy.ForcePersistentCookies)
        profile.downloadRequested.connect(_on_download)
    return profile

pending_downloads = {} # download file name: callback(path or None)

def _on_download(req: QWebEngineDownloadRequest):
    name = req.downloadFileName()
    callback = pending_downloads.pop(name, None)

    req.setDownloadDirectory(str(image_dir().resolve()))
    req.setDownloadFileName(name)

    def on_state(state):
        if state == QWebEngineDownloadRequest.DownloadState.DownloadCompleted:
            if callback:
                callback(image_dir() / name)
        elif state in (QWebEngineDownloadRequest.DownloadState.DownloadCancelled, QWebEngineDownloadRequest.DownloadState.DownloadInterrupted):
            if callback:
                callback(None)

    req.stateChanged.connect(on_state)
    req.accept()

def request_image_download(page, url, file_name, callback):
    image_dir().mkdir(parents=True, exist_ok=True)
    pending_downloads[file_name] = callback
    file_path: Path = (image_dir() / file_name)
    if file_path.is_file():
        callback(file_path)
        print("image already exists")
        return
    page.download(url, file_name)