"""ANDR: Autonomous Notation Discovery and Reconstruction proposal workflow.

Generated outputs are proposals. They are never silently promoted to validated
historical calligraphy rules or production character templates.
"""
from pathlib import Path
import json
from notation.core.schema import make_document, validate_document
from notation.core.registry import load_profiles
from agents.knowledge_agent import KnowledgeAgent
from notation.core.stroke_inventory import strokes_for_style

SYSTEM_PROMPT = """You are a careful research assistant for CWSR calligraphy notation.
Use only defensible knowledge. Separate established conventions, observations,
inferences, and inventions. Never invent stroke coordinates or claim that a
candidate is historically authentic without supplied evidence. Return JSON only."""

class ANDRAgent:
    def __init__(self, project_root, llm=None):
        self.root = Path(project_root)
        self.llm = llm
        self.knowledge_agent = KnowledgeAgent(self.root)

    def build_proposals(self, output_dir=None, use_llm=False):
        output = Path(output_dir or self.root / "andr_output")
        output.mkdir(parents=True, exist_ok=True)
        knowledge = self.knowledge_agent.inspect_project()
        profiles = load_profiles()
        report = {
            "framework": "CWSR-ANDR",
            "schema_version": "2.0",
            "source_style": "kaishu",
            "source_template_count": knowledge["source_count"],
            "target_styles": list(profiles["styles"]),
            "generated_at": None,
            "evidence_policy": "Generated profiles and notation are unvalidated proposals.",
            "proposals": []
        }
        for style, profile in profiles["styles"].items():
            proposal = self._propose_style(style, profile, knowledge, use_llm)
            path = output / f"{style}.proposal.json"
            path.write_text(json.dumps(proposal, ensure_ascii=False, indent=2), encoding="utf-8")
            report["proposals"].append({
                "style": style,
                "file": path.name,
                "status": proposal["validation"]["status"],
                "method": proposal["provenance"]["method"]
            })
            # Create traceable character-level tasks from the actual Kaishu source
            # templates. These are conversion tasks, not fabricated target-style glyphs.
            char_dir = output / "character_tasks" / style
            char_dir.mkdir(parents=True, exist_ok=True)
            for source in knowledge["existing_templates"]:
                task = {
                    "cwsr_schema_version": "2.0",
                    "task_type": "cross_style_notation_development",
                    "source_style": source["style"],
                    "target_style": style,
                    "character": source["character"],
                    "source_template_path": source["path"],
                    "source_stroke_count": source["stroke_count"],
                    "target_style_stroke_inventory": strokes_for_style(style),
                    "source_template": source["template"],
                    "instructions": [
                        "Analyze which source features remain reusable in the target script.",
                        "Identify target-style features that cannot be represented by the source template.",
                        "Use the supplied cross-style stroke inventory as a starting ontology, not as a claim of canonical completeness.",
                        "For each target-style stroke, record identity, style realization, geometry, execution, and evidence separately.",
                        "Do not assume that one renderer primitive captures every historical or stylistic realization.",
                        "Propose notation extensions separately from character geometry.",
                        "Do not fabricate stroke coordinates or stroke order.",
                        "Require target-style reference evidence before accepting a reconstructed template."
                    ],
                    "candidate_target_template": None,
                    "status": "awaiting_llm_or_reference_evidence",
                    "validation": {"status": "not_validated"}
                }
                (char_dir / f"{source['character']}.task.json").write_text(
                    json.dumps(task, ensure_ascii=False, indent=2), encoding="utf-8")
        (output / "andr_report.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        return report

    def _propose_style(self, style, profile, knowledge, use_llm):
        existing = [x for x in knowledge["existing_templates"] if x["style"] == style]
        payload = {
            "style_profile": profile,
            "stroke_inventory": strokes_for_style(style),
            "stroke_inventory_policy": (
                "Stroke identities are shared across scripts where appropriate; "
                "their visual realization, continuity, trajectory, and execution "
                "must be represented as style-dependent variants. Inventory entries "
                "are research taxonomy, not validated canonical forms."
            ),
            "shared_cwsr_levels": ["stroke", "character", "composition", "performance"],
            "reusable_capabilities": [
                "ordered stroke records", "stroke types", "start/end coordinates",
                "optional stroke segments", "character structure", "composition",
                "hints and performance attributes"
            ],
            "style_specific_requirements_to_investigate": self._requirements(style),
            "source_examples": [
                {"character": x["character"], "path": x["path"],
                 "stroke_count": x["stroke_count"]} for x in existing
            ],
            "candidate_rules": [],
            "unresolved_questions": [
                "Which rules are supported by authoritative style-specific references?",
                "Which visual features can be inferred from images, and which require writing demonstrations?",
                "Which CWSR extensions are necessary for faithful reconstruction?"
            ]
        }
        method = "rule_based_bootstrap"
        evidence = "Existing Kaishu project source plus explicitly labelled research hypotheses."
        if use_llm and self.llm:
            user_prompt = json.dumps({
                "target_style": style,
                "profile": profile,
                "existing_cwsr_capabilities": payload["reusable_capabilities"],
                "requirements_to_investigate": payload["style_specific_requirements_to_investigate"],
                "stroke_inventory": payload["stroke_inventory"],
                "available_project_evidence": [
                    {"character": x["character"], "template": x["template"]}
                    for x in knowledge["existing_templates"][:8]
                ],
                "task": "Propose notation extensions and testable hypotheses. Do not fabricate character coordinates or claim validation. Return JSON with candidate_rules, unresolved_questions, required_evidence."
            }, ensure_ascii=False)
            llm_result = self.llm.complete_json(SYSTEM_PROMPT, user_prompt)
            payload["candidate_rules"] = llm_result.get("candidate_rules", [])
            payload["unresolved_questions"] = llm_result.get("unresolved_questions", payload["unresolved_questions"])
            payload["required_evidence"] = llm_result.get("required_evidence", [])
            method = "llm_assisted_proposal"
            evidence = "LLM-generated hypotheses; independently verify each claim against external references and examples."
        doc = make_document(
            style, "*",
            payload,
            provenance={"method": method, "evidence": evidence,
                         "source_template_count": knowledge["source_count"]},
            validation={"status": "not_validated", "errors": []}
        )
        errors = validate_document(doc)
        doc["validation"]["errors"] = errors
        if errors:
            doc["validation"]["status"] = "invalid_schema"
        return doc

    @staticmethod
    def _requirements(style):
        common = {
            "kaishu": ["baseline stroke identity and order", "regular-script structure and proportions"],
            "xingshu": ["degree of stroke connection", "joined versus lifted transitions", "abbreviation conventions"],
            "caoshu": ["variant character forms", "stroke abbreviation and continuity", "legibility and variant identification"],
            "lishu": ["clerical-script stroke forms", "horizontal stroke characteristics", "structure and proportions"],
            "zhuanshu": ["seal-script variant identification", "curvilinear trajectories", "historical form and structural regularity"]
        }
        return common[style]
