import logging
import os
import re
import struct
from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException, UploadFile
from fastapi.responses import FileResponse
from PIL import Image, UnidentifiedImageError

ROOT = Path(os.environ.get("MEDIA_DIR", "uploads"))
LIMIT = 50 * 1024 * 1024
TYPES = {
    "jpg": "image/jpeg",
    "png": "image/png",
    "webp": "image/webp",
    "mp4": "video/mp4",
    "webm": "video/webm",
}


def media_type(upload: UploadFile) -> str:
    stream = upload.file
    head = stream.read(4096)
    stream.seek(0)
    if head[4:8] == b"ftyp" and head[8:12] in (
        b"isom",
        b"iso2",
        b"iso4",
        b"iso5",
        b"iso6",
        b"mp41",
        b"mp42",
        b"avc1",
        b"M4V ",
    ):
        # MP4 metadata can follow the entire video payload.
        offset = 0
        for _ in range(256):
            stream.seek(offset)
            header = stream.read(8)
            if len(header) != 8:
                break
            size, kind = struct.unpack(">I4s", header)
            if size == 1:
                size = int.from_bytes(stream.read(8), "big")
            if size < 8 or offset + size > (upload.size or 0):
                break
            if kind == b"moov" and b"vide" in stream.read(min(size - 8, 2**20)):
                return "mp4"
            offset += size
        raise HTTPException(415, "Unsupported MP4")
    if (
        head.startswith(bytes.fromhex("1a45dfa3"))
        and b"webm" in head
        and any(codec in head for codec in (b"V_VP8", b"V_VP9", b"V_AV1"))
    ):
        return "webm"
    try:
        with Image.open(stream, formats=["JPEG", "PNG", "WEBP"]) as image:
            if image.width * image.height > 25000000:
                raise HTTPException(413, "Image too large")
            kind = {"JPEG": "jpg", "PNG": "png", "WEBP": "webp"}[image.format]
            image.verify()
            return kind
    except (
        OSError,
        ValueError,
        SyntaxError,
        Image.DecompressionBombError,
        UnidentifiedImageError,
    ) as exc:
        raise HTTPException(415, "Unsupported media") from exc


def remove_files(keys: list[str]):
    for key in keys:
        try:
            (ROOT / key).unlink(missing_ok=True)
        except OSError:
            logging.getLogger(__name__).exception("Could not remove attachment")


def store(files: list[UploadFile], keys: list[str]):
    if not 1 <= len(files) <= 4 or sum(file.size or 0 for file in files) > LIMIT:
        raise HTTPException(413, "Too many or too large attachments")
    ROOT.mkdir(parents=True, exist_ok=True)
    remaining = LIMIT
    for upload in files:
        ext = media_type(upload)
        key = f"{uuid4().hex}.{ext}"
        upload.file.seek(0)
        with (ROOT / key).open("xb") as output:
            keys.append(key)
            while chunk := upload.file.read(1024 * 1024):
                remaining -= len(chunk)
                if remaining < 0:
                    raise HTTPException(413, "Attachments too large")
                output.write(chunk)


def serve(key: str):
    if (
        not re.fullmatch(r"[0-9a-f]{32}[.](jpg|png|webp|mp4|webm)", key)
        or not (ROOT / key).is_file()
    ):
        raise HTTPException(404, "Attachment not found")
    return FileResponse(
        ROOT / key,
        media_type=TYPES[key.split(".")[-1]],
        headers={
            "X-Content-Type-Options": "nosniff",
            "Content-Security-Policy": "default-src 'none'; sandbox",
        },
    )
