import os
import shutil
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional


@dataclass
class FileEntry:
    path: Path
    name: str
    size: int
    age_days: int
    category: Optional[str] = None  # matched category name, or None
    destination: Optional[str] = None  # resolved destination dir
    status: str = "pending"  # pending | moved | skipped | error
    message: str = ""


def human_size(n: int) -> str:
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024 or unit == "TB":
            return f"{n:.1f} {unit}" if unit != "B" else f"{n} {unit}"
        n /= 1024
    return f"{n:.1f} TB"


def is_eligible(path: Path, min_age_days: int, now: Optional[float] = None) -> bool:
    try:
        st = path.stat()
    except OSError:
        return False
    if not path.is_file():
        return False
    age_seconds = (now if now is not None else time.time()) - st.st_mtime
    return age_seconds >= min_age_days * 86400


def match_category(path: Path, categories: list[dict]) -> Optional[dict]:
    ext = path.suffix.lower()
    for cat in categories:
        exts = {e.lower() if e.startswith(".") else f".{e.lower()}" for e in cat.get("extensions", [])}
        if ext in exts:
            return cat
    return None


def scan(sources: list[str], categories: list[dict], min_age_days: int) -> list[FileEntry]:
    now = time.time()
    entries: list[FileEntry] = []
    seen = set()
    for src in sources:
        src_path = Path(os.path.expanduser(src))
        if not src_path.is_dir():
            continue
        try:
            children = sorted(src_path.iterdir(), key=lambda p: p.name.lower())
        except OSError:
            continue
        for p in children:
            if p.name.startswith('.'):
                continue
            if not p.is_file():
                continue
            try:
                st = p.stat()
            except OSError:
                continue
            if (now - st.st_mtime) < min_age_days * 86400:
                continue
            real = str(p.resolve())
            if real in seen:
                continue
            seen.add(real)
            age_days = int((now - st.st_mtime) // 86400)
            cat = match_category(p, categories)
            dest = None
            cat_name = None
            if cat:
                cat_name = cat.get("name")
                cat_path = cat.get("path", "").strip()
                if cat_path:
                    dest = os.path.expanduser(cat_path)
            entries.append(FileEntry(
                path=p,
                name=p.name,
                size=st.st_size,
                age_days=age_days,
                category=cat_name,
                destination=dest,
            ))
    return entries


def ensure_unique(dest_dir: Path, name: str) -> Path:
    target = dest_dir / name
    if not target.exists():
        return target
    stem = Path(name).stem
    suffix = Path(name).suffix
    i = 1
    while True:
        candidate = dest_dir / f"{stem} ({i}){suffix}"
        if not candidate.exists():
            return candidate
        i += 1


def move_file(entry: FileEntry, dest_dir: str) -> FileEntry:
    try:
        d = Path(os.path.expanduser(dest_dir))
        d.mkdir(parents=True, exist_ok=True)
        target = ensure_unique(d, entry.name)
        shutil.move(str(entry.path), str(target))
        entry.destination = str(d)
        entry.status = "moved"
        entry.message = f"Movido a {target}"
    except Exception as e:
        entry.status = "error"
        entry.message = str(e)
    return entry
