"""File fingerprints: detect whether a file has changed."""
import hashlib
from pathlib import Path


def sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as file:
        # read in chunks so large files do not fill the memory
        while chunk := file.read(65536):
            digest.update(chunk)
    return digest.hexdigest()
