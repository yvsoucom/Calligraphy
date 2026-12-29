"""Read-only inventory and byte-level SHA-256 verification of Layer-1 source assets."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[2]
PACKAGE_PATHS = (
    "layer1_intelligence/knowledge/import_packages/gf0011_gf0012_scope_metadata_v1.json",
    "layer1_intelligence/knowledge/import_packages/gf0013_independent_and_component_registries_v1.json",
    "layer1_intelligence/knowledge/import_packages/gf0014_component_inventory_514_candidates_v1.json",
    "layer1_intelligence/knowledge/import_packages/gf0014_structural_knowledge_v1.json",
)
SOURCE_PREFIXES = (
    "layer1_intelligence/knowledge/sources/documents/",
    "layer1_intelligence/knowledge/sources/calligraphy/",
    "layer1_intelligence/knowledge/import_packages/",
    "layer2_notation/notation_system/taxonomy/",
)
PDF_BY_SOURCE = {
    "gf0013_2009": "layer1_intelligence/knowledge/sources/documents/gf0013_2009/gf0013-2009.pdf",
    "gf0014_2009": "layer1_intelligence/knowledge/sources/documents/gf0014_2009/现代常用字部件及部件名称规范.pdf",
}


def tracked_paths() -> list[str]:
    result = subprocess.run(
        ["git", "ls-files", "-z", *SOURCE_PREFIXES],
        cwd=ROOT, check=True, capture_output=True,
    )
    return sorted(p.decode("utf-8") for p in result.stdout.split(b"\0") if p)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def source_document_checks() -> list[dict]:
    checks = []
    for rel in PACKAGE_PATHS:
        package_path = ROOT / rel
        package = json.loads(package_path.read_text(encoding="utf-8"))
        for doc in package.get("documents", []):
            metadata = doc.get("metadata", {})
            candidates = [
                metadata.get("source_pdf_path"),
                metadata.get("repository_pdf_path"),
                metadata.get("path"),
                PDF_BY_SOURCE.get(doc.get("source_id")),
            ]
            source_path = next(
                (p for p in candidates if p and (ROOT / p).is_file()), None
            )
            if source_path is None:
                checks.append({
                    "package": rel, "document_key": doc.get("document_key"),
                    "status": "source_file_not_located",
                    "recorded_content_sha256": doc.get("content_sha256"),
                })
                continue
            actual = sha256_file(ROOT / source_path)
            expected = doc.get("content_sha256") or metadata.get("source_pdf_sha256")
            checks.append({
                "package": rel, "document_key": doc.get("document_key"),
                "source_id": doc.get("source_id"), "source_file": source_path,
                "size_bytes": (ROOT / source_path).stat().st_size,
                "actual_sha256": actual, "recorded_sha256": expected,
                "status": "match" if expected is None or expected.lower() == actual else "mismatch",
            })
    return checks


def build_report() -> dict:
    paths = tracked_paths()
    files = []
    for rel in paths:
        path = ROOT / rel
        files.append({
            "path": rel, "size_bytes": path.stat().st_size,
            "sha256": sha256_file(path), "is_import_package": rel in PACKAGE_PATHS,
        })
    production_db = ROOT / "data/layer1_intelligence/knowledge.sqlite3"
    production_db_sha = sha256_file(production_db) if production_db.is_file() else None
    checks = source_document_checks()
    return {
        "audit_type": "read_only_source_file_sha256_inventory",
        "git_commit": subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, check=True,
            capture_output=True, text=True,
        ).stdout.strip(),
        "tracked_source_file_count": len(files),
        "import_package_count": sum(row["is_import_package"] for row in files),
        "files": files,
        "package_document_hash_checks": checks,
        "package_document_hash_mismatches": [
            row for row in checks if row["status"] == "mismatch"
        ],
        "source_file_not_located": [
            row for row in checks if row["status"] == "source_file_not_located"
        ],
        "production_database": {
            "path": "data/layer1_intelligence/knowledge.sqlite3",
            "sha256_before_rebuild": production_db_sha,
            "modified_by_this_audit": False,
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = build_report()
    payload = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(payload, encoding="utf-8")
    print(payload, end="")


if __name__ == "__main__":
    main()
