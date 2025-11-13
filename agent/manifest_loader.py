from pathlib import Path

ROOT = Path.cwd()

def load_manifest(context_name: str) -> dict:
    """
    Load manifest file under docs/ddd/context_manifests/<context>.manifest.md
    Returns a dict with keys: name, path, raw
    """
    p = ROOT / "docs" / "ddd" / "context_manifests" / f"{context_name}.manifest.md"
    if not p.exists():
        return {"name": context_name, "path": str(p), "raw": ""}
    raw = p.read_text(encoding="utf-8")
    return {"name": context_name, "path": str(p), "raw": raw}
