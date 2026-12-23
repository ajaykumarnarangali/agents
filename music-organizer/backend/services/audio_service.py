import hashlib
import os
from dotenv import load_dotenv
from concurrent.futures import ThreadPoolExecutor
from repositories import song_repository as song_repo
import acoustid
from mutagen import File

load_dotenv()


def getFileHash(filePath):
    sha256 = hashlib.sha256()

    with open(filePath, "rb") as file:
        for chunk in iter(lambda: file.read(8192), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


file_hash_cache = set()
ACOUSTID_API_KEY = os.getenv("ACOUSTID_API_KEY")


async def test_musicbrainz():
    url = "https://musicbrainz.org/ws/2/recording/4f1a5839-745b-407c-83f2-ab98a35a668e"

    try:
        async with httpx.AsyncClient(timeout=60) as client:
            response = await client.get(
                url,
                params={"inc": "releases+genres+tags", "fmt": "json"},
                headers={
                    "User-Agent": "MusicOrganizer/1.0 (your-real-email@example.com)"
                },
            )

            print("Status:", response.status_code)
            print("Response:", response.json())

    except Exception as e:
        print(type(e).__name__, str(e))


async def process_single_song(song: dict):

    file_hash = getFileHash(song["file_path"])

    if file_hash in file_hash_cache:
        return None

    # exists = await song_repo.is_file_exist(file_hash)

    # if exists:
    #     file_hash_cache.add(file_hash)
    #     return None

    duration, fingerprint = acoustid.fingerprint_file(song["file_path"])

    audio = File(song["file_path"])

    if audio:
        print(audio.tags)

    # response = requests.post(
    #     "https://api.acoustid.org/v2/lookup",
    #     data={
    #         "client": ACOUSTID_API_KEY,
    #         "duration": str(int(duration)),
    #         "fingerprint": fingerprint,
    #         "meta": "recordings releasegroups",
    #     },
    #     timeout=15
    # )

    # print("Response:", response.json())
    # file_hash_cache.add(file_hash)


song_path = r"G:\Mohalal Hits\01Chitram - EERAN MEGHAM.MP3"
import asyncio
import httpx

if __name__ == "__main__":
    asyncio.run(test_musicbrainz())
