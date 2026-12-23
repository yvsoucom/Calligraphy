"""Generate a source-grounded CWSR v1.2.1 excerpt for 顏家廟碑.

The transcription text is from the National Palace Museum P1996 album record.
The Met 1977.375.14a-d image is recorded separately as a visual reference
witness; the two witnesses are not conflated.
"""
# Copyright (c) 2025-2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for details.
from __future__ import annotations

import json
from pathlib import Path

from layer1_intelligence.notation_authoring.general_cwsr_composer import (
    AuthoringRequest,
    compose_score,
    save_score_instance,
)

ROOT = Path(__file__).resolve().parents[3]
OUTPUT = (
    ROOT
    / "layer2_notation"
    / "notation_instance"
    / "instances"
    / "yan_zhenqing_yan_family_temple_stele_opening_excerpt_v1.2.1.json"
)


def build_request() -> AuthoringRequest:
    """Return the explicit source and transcription request; no historical performance is inferred."""
    text = (
        "唐故通議大夫行薛王友柱國贈秘書少監國子祭酒\n"
        "太子少保顏君廟碑銘并序"
    )
    return AuthoringRequest(
        text=text,
        title="顏家廟碑 — opening transcription excerpt",
        creator="Yan Zhenqing (institutional attribution; historical transmission debated)",
        language="zh-Hant",
        script_profile="kaishu",
        scenario="source_transcription",
        style="Yan Zhenqing-attributed Kaishu; source-witness study",
        exemplar="Met object 64029 (visual reference only; distinct from NPM P1996 text witness)",
        score_id="cwsr-yan-family-temple-stele-opening-excerpt-kaishu-source-transcription-v1-2-1",
        authoring_intent=(
            "Create a source-grounded transcription excerpt without inventing historical "
            "performance, rhythm, geometry, or brush execution."
        ),
        evidence_constraints=(
            "Text from NPM P1996; visual reference from Met 1977.375.14a-d is a separate "
            "witness. Line breaks are editorial. The NPM transcription's full stops after "
            "祭酒 and 序 are omitted from stroke-character nodes and retained in work attributes. "
            "Stroke order is conventional CNS11643/GF 0023 data, not Yan Zhenqing's historical "
            "brush-event sequence."
        ),
        work_attributes={
            "original_transcription_with_punctuation": "唐故通議大夫行薛王友柱國贈秘書少監國子祭酒。太子少保顏君廟碑銘并序。",
            "transcription_editorial_punctuation_omitted": ["。"],
            "transcription_layout_note": "Two editorial transcription lines; not a reproduction of the physical columns or page layout of either witness.",
            "stroke_sequence_evidence_note": "CNS11643 and GF 0023 provide conventional primary-feature stroke order, not the historical brush-event sequence of this rubbing or of Yan Zhenqing.",
        },
        source_refs=[
            "npm_yan_family_temple_stele_p1996_transcription",
            "met_yan_family_temple_stele_64029",
            "cns11643_full_character_library",
            "moe_gf0023_2020",
        ],
        text_source_refs=["npm_yan_family_temple_stele_p1996_transcription"],
        text_provenance={
            "provenance_id": "prov-npm-yf-p1996-text",
            "epistemic_status": "sourced",
            "source": "National Palace Museum, 顏氏家廟碑（一）冊, P1996",
            "description": (
                "Opening inscription text transcribed from the NPM P1996 collection record. "
                "This is a distinct album witness from the Met 1977.375.14a-d rubbing."
            ),
        },
        additional_provenance=[
            {
                "provenance_id": "prov-met-yf-64029-image",
                "epistemic_status": "sourced",
                "source": "The Metropolitan Museum of Art, object 64029",
                "description": (
                    "Visual reference image for the 20th-century rubbing of the stele dated "
                    "780; used as a separate visual witness, not as the source of the NPM "
                    "text transcription."
                ),
                "sha256": "cddd29cfe88163bb2c4e57b95632cf8d013c5b687418f08fdb891248063941fd",
            }
        ],
    )


def generate(output: Path = OUTPUT) -> tuple[Path, dict]:
    request = build_request()
    score, report = compose_score(request, allow_proposed=True)
    saved = save_score_instance(score, output, allow_proposed=True)
    return saved, report


if __name__ == "__main__":
    output, report = generate()
    print(json.dumps({
        "output": str(output),
        "scenario": report.get("scenario"),
        "character_count": sum(
            len(line.get("characters", []))
            for page in json.loads(output.read_text(encoding="utf-8"))["work"]["pages"]
            for line in page.get("lines", [])
        ),
        "stroke_count": report.get("stroke_instances_composed"),
        "score_level": report.get("score_level"),
        "text_source": "National Palace Museum P1996",
        "visual_reference": "The Metropolitan Museum of Art object 64029 (separate witness)",
    }, ensure_ascii=False, indent=2))
