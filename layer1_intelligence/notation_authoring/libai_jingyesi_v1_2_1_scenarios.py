"""Author three Li Bai 静夜思 scenarios as CWSR v1.2.1 score instances.

The three scores share one exact 20-character poem structure. Scenario-specific
rhythm and performance annotations are authored at their proper score scopes.
No stroke geometry, trajectories, or undocumented brush actions are inferred.
"""
from __future__ import annotations

import argparse
import copy
import json
from pathlib import Path
from typing import Any

from layer1_intelligence.notation_authoring.general_cwsr_composer import (
    AuthoringRequest, compose_score,
)
from layer2_notation.notation_system.validation.taxonomy_loader import (
    load_all_domain_taxonomies,
    load_taxonomy_manifest,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUTPUT_DIR = (
    REPO_ROOT / "layer2_notation" / "notation_instance" / "instances"
    / "libai_jingyesi_v1.2.1_scenarios"
)
POEM_LINES = ("床前明月光", "疑是地上霜", "举头望明月", "低头思故乡")
POEM_TEXT = "床前明月光，疑是地上霜。举头望明月，低头思故乡。"

# Canonical taxonomy IDs are resolved against the loaded manifests at build time.
RHYTHM_IDS = {
    "macro_tempo_arc": "cwsr.rhythm.whole_work.rhythm.macro_tempo_arc",
    "tension_arc": "cwsr.rhythm.whole_work.rhythm.tension_arc",
    "line_pause_grouping": "cwsr.rhythm.line.rhythm.pause_grouping",
    "line_tempo_curve": "cwsr.rhythm.line.rhythm.tempo_curve",
    "character_pulse": "cwsr.rhythm.character.rhythm.intra_character_pulse",
    "character_pause_release": "cwsr.rhythm.character.rhythm.pause_and_release",
    "cadence": "cwsr.rhythm.cadence",
    "continuity": "cwsr.rhythm.continuity",
}
PERFORMANCE_IDS = {
    "work_expression": "cwsr.performance.whole_work.performance.work_wide_expression",
    "line_gesture": "cwsr.performance.line.performance.continuous_gesture",
    "character_gesture": "cwsr.performance.character.performance.brush_gesture",
}


def _taxonomy_pins() -> dict[str, Any]:
    manifest = load_taxonomy_manifest()
    domains = load_all_domain_taxonomies()
    return {
        "taxonomy_manifest_version": manifest["taxonomy_manifest_version"],
        "domains": {
            name: domains[name]["taxonomy_version"]
            for name in ("WORK", "RHYTHM", "PERFORMANCE")
        },
    }


def _character_id(line_index: int, char_index: int) -> str:
    return f"line-{line_index}-char-{char_index}"



def _synthetic_fixture_stroke_plans(text: str) -> dict[str, dict[str, Any]]:
    """Synthetic one-row plans used only by software scenario fixtures, not as calligraphy facts."""
    concepts = load_all_domain_taxonomies()["WORK"]["concepts"]
    stroke_type = next(item["id"] for item in concepts if "stroke" in item.get("scope", []))
    return {
        glyph: {
            "plan_status": "complete",
            "authoring": {
                "origin": "human_authored",
                "author": "CWSR synthetic scenario fixture",
                "revision": "fixture-1",
                "rationale": "Synthetic stroke row for schema, scenario and PDF regression tests; not a calligraphic transcription.",
            },
            "strokes": [{
                "stroke_id": "fixture-template-stroke",
                "stroke_index": 1,
                "stroke_type_concept_id": stroke_type,
                "rhythm": {},
                "performance": {},
            }],
        }
        for glyph in dict.fromkeys(character for character in text if not character.isspace())
    }


def _base_score(score_id: str, scenario_title: str, scenario_description: str) -> dict[str, Any]:
    # The common composer owns parsing, stable hierarchy IDs, taxonomy pins,
    # metadata and provenance. This fixture adds only scenario-specific details.
    score, _coverage = compose_score(
        AuthoringRequest(
            text="\n".join(POEM_LINES),
            script_profile="kaishu",
            scenario="quiet_studio",
            title="静夜思",
            language="zh-Hans",
            score_id=score_id,
            stroke_plans=_synthetic_fixture_stroke_plans("\\n".join(POEM_LINES)),
        ),
        allow_proposed=True,
        knowledge_root=Path("/__cwsr_fixture_no_knowledge_scan__"),
    )
    score["metadata"]["title"] = f"李白《静夜思》— {scenario_title}"
    score["metadata"]["description"] = (
        f"Synthetic authored scenario fixture. {scenario_description} "
        "It is a notation example, not a historical record of Li Bai's "
        "calligraphy or a reconstruction of a specific performance. The one-stroke rows exist only for schema and renderer testing."
    )
    score["work"]["work_id"] = "work-jingyesi"
    score["work"]["title"] = "静夜思"
    score["work"]["text"] = POEM_TEXT
    score["work"]["information"]["notes"] = (
        "Poem by 李白. The fixture preserves the common simplified-character "
        "text variant and four-verse grouping."
    )
    score["provenance"].append({
        "provenance_id": "prov-synthetic-authoring",
        "epistemic_status": "authored",
        "source": "CWSR Li Bai scenario fixture authoring",
        "description": (
            "Scenario-specific rhythm and performance annotations are authored "
            "for this illustrative fixture; they are not historical observations."
        ),
    })
    return score


def _annotation(annotation_id: str, concept_id: str, value: Any, notes: str) -> dict[str, Any]:
    return {
        "annotation_id": annotation_id,
        "concept_id": concept_id,
        "value": value,
        "notes": notes,
        "provenance_refs": ["prov-synthetic-authoring"],
    }


def _event(
    event_id: str,
    concept_id: str,
    sequence_index: int,
    target_ids: list[str],
    notes: str,
    *,
    normative_status: str = "optional",
) -> dict[str, Any]:
    return {
        "event_id": event_id,
        "concept_id": concept_id,
        "actor_id": "calligrapher",
        "target_ids": target_ids,
        "sequence_index": sequence_index,
        "epistemic_status": "authored",
        "normative_status": normative_status,
        "notes": notes,
        "provenance_refs": ["prov-synthetic-authoring"],
    }


def _require_concepts(score: dict[str, Any]) -> None:
    taxonomy = load_all_domain_taxonomies()
    index = {
        concept["id"]: (domain, concept)
        for domain, payload in taxonomy.items()
        for concept in payload["concepts"]
    }
    expected_scopes = {
        RHYTHM_IDS["macro_tempo_arc"]: "whole_work",
        RHYTHM_IDS["tension_arc"]: "whole_work",
        RHYTHM_IDS["line_pause_grouping"]: "line",
        RHYTHM_IDS["line_tempo_curve"]: "line",
        RHYTHM_IDS["character_pulse"]: "character",
        RHYTHM_IDS["character_pause_release"]: "character",
        RHYTHM_IDS["cadence"]: "whole_work",
        RHYTHM_IDS["continuity"]: "whole_work",
        PERFORMANCE_IDS["work_expression"]: "whole_work",
        PERFORMANCE_IDS["line_gesture"]: "line",
        PERFORMANCE_IDS["character_gesture"]: "character",
    }
    for concept_id, expected_scope in expected_scopes.items():
        domain = "RHYTHM" if concept_id.startswith("cwsr.rhythm.") else "PERFORMANCE"
        if concept_id not in index or index[concept_id][0] != domain:
            raise ValueError(f"Required {domain} concept is absent: {concept_id}")
        if expected_scope not in index[concept_id][1].get("scope", []):
            raise ValueError(
                f"Concept {concept_id} is not declared for {expected_scope} scope"
            )


def build_quiet_studio() -> dict[str, Any]:
    """Sequence-first studio score with deliberately sparse annotations."""
    score = _base_score(
        "libai-jingyesi-quiet-studio-v1.2.1",
        "Quiet studio",
        "Sequence-first writing in a private studio, with minimal rhythm and performance notation.",
    )
    score["work"]["rhythm"] = {
        "annotations": [
            _annotation(
                "quiet-rhythm-continuity",
                RHYTHM_IDS["continuity"],
                {"mode": "qualitative", "scope": "whole_work"},
                "A single continuous poem sequence; no measured or prescribed clock time.",
            )
        ]
    }
    score["work"]["performance"] = {
        "events": [
            _event(
                "quiet-writing-session",
                PERFORMANCE_IDS["work_expression"],
                1,
                ["work-jingyesi"],
                "Quiet individual writing session; no audience, ceremony, posture, or brush technique is assumed.",
            )
        ]
    }
    return score


def build_rhythm_authored() -> dict[str, Any]:
    """Relative rhythm score; no absolute clock or compulsory BPM is imposed."""
    score = _base_score(
        "libai-jingyesi-rhythm-authored-v1.2.1",
        "Rhythm-authored",
        "Relative durations, grouping, accents, pauses, and cadence are explicitly authored without a compulsory clock.",
    )
    work = score["work"]
    work["information"]["attributes"]["authoring_scenario"] = "rhythm_authored"
    work.pop("performance", None)
    work["rhythm"] = {
        "annotations": [
            _annotation(
                "poem-tempo-arc",
                RHYTHM_IDS["macro_tempo_arc"],
                {"relative_profile": ["measured", "slightly_suspended", "renewed", "settled"], "clock_required": False},
                "An authored relative pacing arc across the four lines; labels are interpretive notation, not measured timing.",
            ),
            _annotation(
                "poem-cadence",
                RHYTHM_IDS["cadence"],
                {"closure": "settled", "relative_duration": 1.25, "unit": "relative_unit"},
                "Relative closing weight; no seconds, BPM, or absolute start time is specified.",
            ),
        ]
    }
    for line_index, line in enumerate(work["pages"][0]["lines"], start=1):
        line["rhythm"] = {
            "annotations": [
                _annotation(
                    f"line-{line_index}-grouping",
                    RHYTHM_IDS["line_pause_grouping"],
                    {"group": "verse", "relative_duration": [1, 1, 1, 1]},
                    "The five characters remain in their authored verse order; relative values are illustrative.",
                ),
                _annotation(
                    f"line-{line_index}-tempo",
                    RHYTHM_IDS["line_tempo_curve"],
                    {"profile": "authored_qualitative", "clock_required": False},
                    "Qualitative pacing contour only; not a claim about a historical recitation or performance.",
                ),
            ]
        }
    # Mark only selected occurrences as authored accents/pauses, not as fixed universal rules.
    for line_index, char_index, label in (
        (2, 1, "opening emphasis"),
        (2, 5, "line-ending suspension"),
        (3, 3, "lifted phrase emphasis"),
        (4, 5, "final settling"),
    ):
        character = work["pages"][0]["lines"][line_index - 1]["characters"][char_index - 1]
        character["rhythm"] = {
            "annotations": [
                _annotation(
                    f"accent-{line_index}-{char_index}",
                    RHYTHM_IDS["character_pulse"],
                    {"accent": label, "relative_duration": 1.0, "unit": "relative_unit"},
                    "An authored relative accent; this is not a measured duration or stroke-level instruction.",
                )
            ]
        }
    return score


def build_full_performance() -> dict[str, Any]:
    """Full event score: preparation, movement, brush handling, writing, optional presentation."""
    score = _base_score(
        "libai-jingyesi-full-performance-v1.2.1",
        "Full performance",
        "A complete illustrative performance event sequence with optional preparation, embodied movement, brush handling, writing, and presentation.",
    )
    work = score["work"]
    work["information"]["attributes"]["authoring_scenario"] = "full_performance"
    # Events at narrower semantic scopes are attached to those exact score nodes.
    first_line = work["pages"][0]["lines"][0]
    first_line["performance"] = {
        "events": [
            _event(
                "performance-body-movement",
                PERFORMANCE_IDS["line_gesture"],
                2,
                ["line-1"],
                "Optional embodied repositioning and coordinated movement during writing; no trajectory or measured kinematics is asserted.",
            )
        ]
    }
    first_line["characters"][0]["performance"] = {
        "events": [
            _event(
                "performance-brush-handling",
                PERFORMANCE_IDS["character_gesture"],
                3,
                [_character_id(1, 1)],
                "Brush handling is represented as a semantic performance intention; grip, force, orientation, and exact technique remain unspecified.",
            )
        ]
    }
    work["performance"] = {
        "events": [
            _event(
                "performance-preparation",
                PERFORMANCE_IDS["work_expression"],
                1,
                ["work-jingyesi"],
                "Optional preparation and arrangement of the writing space and materials; exact ritual or procedure is not prescribed.",
            ),
            _event(
                "performance-writing",
                PERFORMANCE_IDS["work_expression"],
                4,
                ["work-jingyesi"],
                "Writing proceeds through the four authored lines in order. This event does not encode stroke geometry or trajectories.",
            ),
            _event(
                "performance-review",
                PERFORMANCE_IDS["work_expression"],
                5,
                ["work-jingyesi"],
                "Optional completion and review of the written work.",
            ),
            _event(
                "performance-presentation",
                PERFORMANCE_IDS["work_expression"],
                6,
                ["work-jingyesi"],
                "Optional audience-facing presentation; no audience, music, ceremony, or public setting is assumed.",
            ),
        ]
    }
    work["rhythm"] = {
        "annotations": [
            _annotation(
                "performance-sequence-rhythm",
                RHYTHM_IDS["macro_tempo_arc"],
                {"sequence": "preparation_to_writing_to_optional_presentation", "clock_required": False},
                "Ordinal event sequence only; event order does not imply elapsed time.",
            )
        ]
    }
    return score


def build_three_scenarios() -> dict[str, dict[str, Any]]:
    """Return all three v1.2.1 instances after checking taxonomy IDs."""
    scenarios = {
        "01_quiet_studio.json": build_quiet_studio(),
        "02_rhythm_authored.json": build_rhythm_authored(),
        "03_full_performance.json": build_full_performance(),
    }
    for score in scenarios.values():
        _require_concepts(score)
    return scenarios


def write_three_scenarios(output_dir: Path = DEFAULT_OUTPUT_DIR) -> list[Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for filename, score in build_three_scenarios().items():
        path = output_dir / filename
        path.write_text(json.dumps(score, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        written.append(path)
    return written


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate three Li Bai 静夜思 CWSR v1.2.1 scenarios.")
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    args = parser.parse_args()
    for path in write_three_scenarios(args.output_dir):
        print(path)


if __name__ == "__main__":
    main()
