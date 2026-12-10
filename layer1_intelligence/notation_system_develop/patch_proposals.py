# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.
"""Read-only Python review and unified-diff proposal generation."""
import ast, difflib, hashlib
from pathlib import Path, PurePosixPath
from .research_models import CodeOptimizationProposal


def _safe_path(root, relative):
    rel=PurePosixPath(relative)
    if rel.is_absolute() or not rel.parts or any(p in {"..","."} for p in rel.parts):
        raise ValueError("Target must be a safe repository-relative path")
    base=Path(root).resolve(); target=(base/Path(*rel.parts)).resolve()
    if base not in target.parents:
        raise ValueError("Target escapes repository root")
    return target


def review_python_file(repo_root, relative_path):
    path=_safe_path(repo_root,relative_path)
    if path.suffix!=".py" or not path.is_file():
        raise ValueError("Target must be an existing Python source file")
    source=path.read_text(encoding="utf-8"); tree=ast.parse(source,filename=relative_path)
    findings=[]
    for node in ast.walk(tree):
        if isinstance(node,ast.FunctionDef) and len(node.body)>80:
            findings.append(f"Function {node.name} has more than 80 top-level statements.")
        if isinstance(node,ast.ExceptHandler) and node.type is None:
            findings.append("Bare except clause found; narrow exception types.")
        if isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id=="eval":
            findings.append("Dynamic eval() call found; review safer alternatives.")
    if not findings: findings.append("No configured heuristic finding; this is not proof of correctness.")
    proposal=CodeOptimizationProposal(
        target_path=relative_path,problem="; ".join(findings),
        proposed_improvement="Review findings, make a minimal change, and add regression tests.",
        expected_benefit="Improve maintainability and reduce selected implementation risks.",
        tests_required=["Existing affected-module tests","Focused regression tests"],risk="medium")
    return {"proposal":proposal,"findings":findings,
            "source_sha256":hashlib.sha256(source.encode("utf-8")).hexdigest()}


def create_patch_draft(repo_root,relative_path,replacement_text):
    path=_safe_path(repo_root,relative_path)
    if not path.is_file(): raise FileNotFoundError(path)
    old=path.read_text(encoding="utf-8").splitlines(keepends=True)
    new=replacement_text.splitlines(keepends=True)
    return "".join(difflib.unified_diff(old,new,fromfile=f"a/{relative_path}",tofile=f"b/{relative_path}"))
