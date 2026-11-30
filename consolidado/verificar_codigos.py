"""Verifica las copias publicadas sin Git, dependencias externas ni entrenamiento."""
import hashlib
import json
from pathlib import Path


def main():
    root = Path(__file__).resolve().parent / "codigo"
    manifest = json.loads((root / "MANIFIESTO.json").read_text(encoding="utf-8"))
    errors = []
    for record in manifest["files"]:
        path = root / record["path"]
        if not path.is_file():
            errors.append(f"Falta: {record['path']}")
        elif hashlib.sha256(path.read_bytes()).hexdigest() != record["sha256"]:
            errors.append(f"Contenido diferente: {record['path']}")
    if errors:
        raise SystemExit("\n".join(errors))
    print(f"OK: {len(manifest['files'])} archivos coinciden con sus SHA256 de origen.")


if __name__ == "__main__":
    main()
