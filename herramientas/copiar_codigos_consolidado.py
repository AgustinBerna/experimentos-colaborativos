"""Copia fuentes versionadas sin modificar sus bytes y registra su procedencia.

Ejecutar desde un checkout con los submodulos inicializados. No entrena modelos.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ref", required=True, help="Commit fuente del repositorio principal")
    args = parser.parse_args()
    commit = git(ROOT, "rev-parse", args.ref).decode().strip()
    target = ROOT / "consolidado/codigo"
    if (target / "MANIFIESTO.json").exists():
        raise SystemExit("La copia ya existe; usar un checkout limpio para generar otra version.")
    records = []
    sources = []

    def copy(repo, revision, prefix, destination, url):
        sources.append(dict(repository=url, commit=revision, source=prefix, destination=destination))
        listing = git(repo, "ls-tree", "-r", "-z", revision, "--", prefix or ".").split(b"\0")
        for entry in filter(None, listing):
            meta, name = entry.split(b"\t", 1)
            mode, kind, oid = meta.decode().split()
            if kind != "blob":
                raise ValueError(f"Objeto no soportado: {entry!r}")
            path = name.decode()
            relative = Path(path).relative_to(prefix) if prefix else Path(path)
            dest = target / destination / relative
            data = git(repo, "cat-file", "blob", oid)
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
            records.append(dict(path=dest.relative_to(target).as_posix(),
                                source_path=path, commit=revision, repository=url,
                                git_mode=mode, sha256=hashlib.sha256(data).hexdigest()))

    main_url = "https://github.com/AgustinBerna/experimentos-colaborativos"
    for folder in ("exp_01_imputacion", "exp_02_indicadores_missing", "e7_ceros_gcp"):
        copy(ROOT, commit, folder, f"agustin/{folder}", main_url)
    for folder, author in (("experimentos-colab-mica", "mica"), ("experimento-colab-flor", "flor")):
        path = f"fuentes/{folder}"
        revision = git(ROOT, "rev-parse", f"{commit}:{path}").decode().strip()
        copy(ROOT / path, revision, "", author, f"https://github.com/AgustinBerna/{folder}")
    (target / "MANIFIESTO.json").write_text(json.dumps(
        {"sources": sources, "files": records}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Copiados {len(records)} archivos; bytes originales preservados.")


if __name__ == "__main__":
    main()
