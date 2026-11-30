"""Collect source-grounded knowledge from project files and optional retrieved text."""
from pathlib import Path
import json

class KnowledgeAgent:
    def __init__(self, project_root):
        self.root = Path(project_root)

    def inspect_project(self):
        library = self.root / "character_lib"
        templates = []
        if library.exists():
            for file in sorted(library.rglob("*.json")):
                try:
                    data = json.loads(file.read_text(encoding="utf-8"))
                    templates.append({
                        "path": str(file.relative_to(self.root)),
                        "character": file.stem,
                        "style": file.parent.name.lower(),
                        "stroke_count": len(data.get("strokes", [])),
                        "template": data
                    })
                except (ValueError, OSError):
                    continue
        return {
            "project_root": str(self.root),
            "existing_templates": templates,
            "source_count": len(templates),
            "knowledge_limitations": [
                "Project templates are direct source evidence only for the styles represented in the library.",
                "Other style profiles require external references or expert-validated examples."
            ]
        }
