"""Offline data snapshots for a stopped coordinator. No in-place restores."""
import hashlib
import json
from pathlib import Path
import shutil
import tempfile


def inventory(root):
    if root.is_symlink() or root.is_junction() or not root.is_dir():
        raise ValueError("Choose a regular directory.")
    files = {}
    for folder, dirs, names in root.walk(on_error=raise_error):
        for name in sorted(dirs + names):
            path = folder/name
            if path.is_symlink() or path.is_junction():
                raise ValueError("Links and junctions are not supported.")
            key = path.relative_to(root).as_posix()
            if name in dirs:
                files[key] = None
            elif path.is_file():
                with path.open("rb") as stream:
                    files[key] = hashlib.file_digest(stream, "sha256").hexdigest()
            else:
                raise ValueError("Only regular files can be copied.")
    return files


def raise_error(error):
    raise error


def snapshot(source, destination, restore=False):
    source, destination = Path(source), Path(destination)
    if destination.exists() or destination.is_symlink():
        raise FileExistsError("Choose a new destination. Existing files are never replaced.")
    if destination.resolve().is_relative_to(source.resolve()):
        raise ValueError("Choose a destination outside the source.")
    data = source/"files" if restore else source
    original = inventory(data)
    if restore:
        manifest = json.loads((source/"snapshot.json").read_bytes())
        if manifest != {"format": "qwxrk-backup/1", "entries": original}:
            raise ValueError("Backup integrity check failed.")
    elif not any(value is not None for value in original.values()):
        raise ValueError("No data files to back up.")
    with tempfile.TemporaryDirectory(dir=destination.parent) as tmp:
        stage = Path(tmp)/"payload"
        copy = stage if restore else stage/"files"
        shutil.copytree(data, copy, symlinks=True)
        if inventory(copy) != original or inventory(data) != original:
            raise ValueError("Data changed during copy. Stop the lab and retry.")
        if not restore:
            (stage/"snapshot.json").write_text(json.dumps(
                {"format": "qwxrk-backup/1", "entries": original}, sort_keys=True), encoding="utf8")
        if destination.exists() or destination.is_symlink():
            raise FileExistsError("Destination appeared during copy.")
        stage.rename(destination)
    return sum(v is not None for v in original.values())
