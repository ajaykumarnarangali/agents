import os
import re
from api.schemas.constants import ALLOWED_AUDIO_TYPES
from mutagen import File
import hashlib
from pprint import pprint


def getFileHash(filePath):
    sha256 = hashlib.sha256()

    with open(filePath, "rb") as file:
        for chunk in iter(lambda: file.read(8192), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


def getAllSubfoldersAndFiles(folderName="", allowedTypes=None):
    if folderName == "":
        return

    entries = os.scandir(folderName)
    entriesInfo = []

    with os.scandir(folderName) as entries:
        for entry in entries:
            try:
                entryType = "folder" if entry.is_dir() else "file"
                name = os.path.splitext(entry.name)[0]
                name = re.sub(r"^\d+\s*", "", name).strip()
                entryDetails = {
                    "name": name,
                    "file_path": entry.path,
                    "type": entryType,
                }
                if entryType == "file":
                    format = os.path.splitext(entry.name)[1].lower()
                    if allowedTypes is not None and format not in allowedTypes:
                        continue
                    entryDetails.update(
                        {
                            "format": format,
                        }
                    )
                else:
                    childrens = getAllSubfoldersAndFiles(entry.path, allowedTypes)
                    entryDetails.update({"children": childrens})
                entriesInfo.append(entryDetails)
            except Exception as e:
                print(f"Failed to process {entry.path}: {e}")
                continue

    return entriesInfo

# def storeSelectedFolder():

# def storeSubfoldersOfSelectedFolder(selected_folder_id,parent_folder_id):
    


# folderName = r"H:\TestFolder"
folderName = r"F:\songs_captured_thrissur"

data = getAllSubfoldersAndFiles(folderName, ALLOWED_AUDIO_TYPES)
pprint(data, sort_dicts=False)
