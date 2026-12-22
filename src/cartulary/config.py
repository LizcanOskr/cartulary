import json
import os
from pathlib import Path

CONFIG_DIR = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / "cartulary"
CONFIG_FILE = CONFIG_DIR / "config.json"

DEFAULT_CATEGORIES = [
    {"name": "Imágenes", "path": "", "extensions": [".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp", ".svg", ".heic", ".avif", ".tif", ".tiff"]},
    {"name": "Documentos", "path": "", "extensions": [".pdf", ".doc", ".docx", ".odt", ".txt", ".md", ".rtf", ".xls", ".xlsx", ".ods", ".ppt", ".pptx", ".odp", ".csv", ".epub"]},
    {"name": "Vídeos", "path": "", "extensions": [".mp4", ".mkv", ".avi", ".mov", ".webm", ".flv", ".m4v"]},
    {"name": "Audio", "path": "", "extensions": [".mp3", ".wav", ".flac", ".ogg", ".m4a", ".aac", ".opus"]},
    {"name": "Comprimidos", "path": "", "extensions": [".zip", ".rar", ".7z", ".tar", ".gz", ".xz", ".bz2", ".rpm", ".deb", ".iso"]},
]


def _xdg_user_dir(name: str, fallback: str) -> str:
    try:
        import subprocess
        r = subprocess.run(["xdg-user-dir", name], capture_output=True, text=True, timeout=2)
        if r.returncode == 0 and r.stdout.strip():
            return r.stdout.strip()
    except Exception:
        pass
    return str(Path.home() / fallback)


def default_config() -> dict:
    return {
        "sources": [_xdg_user_dir("DESKTOP", "Desktop"), _xdg_user_dir("DOWNLOAD", "Downloads")],
        "min_age_days": 7,
        "categories": [dict(c) for c in DEFAULT_CATEGORIES],
        "desvan_path": "",
    }


def load_config() -> dict:
    cfg = default_config()
    if CONFIG_FILE.exists():
        try:
            data = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                # merge shallowly, preserve category structure if present
                for k in ("sources", "min_age_days", "desvan_path"):
                    if k in data:
                        cfg[k] = data[k]
                if isinstance(data.get("categories"), list) and data["categories"]:
                    # merge by name to keep default extensions when updating
                    by_name = {c["name"]: dict(c) for c in cfg["categories"]}
                    merged = []
                    for c in data["categories"]:
                        if isinstance(c, dict) and c.get("name"):
                            base = by_name.get(c["name"], {"name": c["name"], "path": "", "extensions": []})
                            base["path"] = c.get("path", base.get("path", ""))
                            if isinstance(c.get("extensions"), list):
                                base["extensions"] = c["extensions"]
                            merged.append(base)
                            by_name.pop(c["name"], None)
                    # keep any defaults not present (user may have removed intentionally; but safer to keep)
                    for leftover in by_name.values():
                        merged.append(leftover)
                    cfg["categories"] = merged
        except Exception:
            pass
    return cfg


def save_config(cfg: dict) -> None:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    CONFIG_FILE.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
