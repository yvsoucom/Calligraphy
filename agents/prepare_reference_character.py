"""Prepare a reference-driven CWSR learning bundle for a new Chinese character.

Copyright (c) 2024-2026 Lican Huang and Rui Huang
Conception: Rui Huang | Implementation: Lican Huang
"""
from __future__ import annotations
import argparse, json
from pathlib import Path
from datetime import date

STYLES = ("kaishu", "xingshu", "caoshu", "lishu", "zhuanshu")
STYLE_ZH = {"kaishu":"楷书", "xingshu":"行书", "caoshu":"草书", "lishu":"隶书", "zhuanshu":"篆书"}
# These are catalogue pages that enumerate actual exemplars for 龍 in the named scripts.
# They are discovery references, not licenses to redistribute the images.
REFERENCE_CANDIDATES = {
 "kaishu": ["趙孟頫", "潘伯鷹", "于右任"],
 "xingshu": ["迺賢", "董其昌", "黃庭堅", "米芾"],
 "caoshu": ["懷素", "智永", "康里巎巎"],
 "lishu": ["張遷碑", "禮器碑", "石門頌", "白石神君碑"],
 "zhuanshu": ["鄧石如", "吳昌碩", "吳大澂", "李陽冰"]
}
SOURCES = {
 "kaishu": ["https://www.cidianwang.com/shufa/long7945_ks1.htm", "https://www.sftj.com/9F8D/"],
 "xingshu": ["https://www.cidianwang.com/shufa/long7945_xs1.htm", "https://www.sftj.com/9F8D/"],
 "caoshu": ["https://www.cidianwang.com/shufa/long7945_cs.htm", "https://www.sftj.com/9F8D/"],
 "lishu": ["https://www.cidianwang.com/shufa/long7945.htm", "https://www.sftj.com/9F8D/"],
 "zhuanshu": ["https://www.cidianwang.com/shufa/long7945_zs.htm", "https://www.sftj.com/9F8D/"]
}

ANNOTATION_SCHEMA = {
 "schema_version":"cwsr-reference-annotation-1.0",
 "character":"龍", "style":None,
 "reference_image":None,
 "source_metadata":{"artist":None,"work":None,"period":None,"collection":None,"url":None,"license_or_rights":None},
 "image_geometry":{"crop_bbox":None,"baseline":None,"character_bounds":None},
 "stroke_analysis":{"stroke_count":None,"stroke_order":[],"stroke_records":[]},
 "structure":{"components":[],"spatial_relations":[],"style_specific_observations":[]},
 "performance":{"trajectory_points":[],"pressure_profile":None,"speed_profile":None,"brush_angle_profile":None,"lift_and_connection_events":[]},
 "validation":{"status":"pending_human_annotation","reviewer":None,"notes":[]}
}

def prepare(character: str, output: Path) -> dict:
    if len(character) != 1 or not ("\u3400" <= character <= "\u9fff" or "\uf900" <= character <= "\ufaff"):
        raise ValueError("Please provide exactly one CJK character.")
    output.mkdir(parents=True, exist_ok=True)
    tasks=[]
    for style in STYLES:
        d=output/style
        d.mkdir(exist_ok=True)
        annotation={**ANNOTATION_SCHEMA, "character":character, "style":style,
          "source_metadata":{**ANNOTATION_SCHEMA["source_metadata"],"url":SOURCES[style][0]},
          "validation":{**ANNOTATION_SCHEMA["validation"],"notes":[
             "Web reference catalogue located; choose a specific 龍 exemplar and record its work and rights.",
             "The catalogue image rights are not established by the listing; do not redistribute without permission.",
             "Do not infer stroke order or brush trajectories from the catalogue listing alone."]}}
        ap=d/f"{character}_{style}.annotation.json"
        ap.write_text(json.dumps(annotation,ensure_ascii=False,indent=2),encoding="utf-8")
        task={"framework":"CWSR-ANDR","task":"reference_driven_character_reconstruction",
          "character":character,"style":style,"style_name_zh":STYLE_ZH[style],
          "reference_discovery_urls":SOURCES[style],"suggested_exemplars":REFERENCE_CANDIDATES[style],"annotation_template":ap.name,
          "required_evidence":["specific reference image","artist/work attribution where available","rights or license status","annotated character boundary","stroke or trajectory annotations"],
          "reference_sources_registry":"sources.json",
          "image_ingest_command":"python -m agents.ingest_reference_image 龍 STYLE IMAGE --source-url URL --rights RIGHTS --artist ARTIST --work WORK",
          "image_analysis_command":"python -m agents.analyze_reference_image IMAGE --output-dir reference_analysis/龍/STYLE",
          "pipeline":["select exemplar","record provenance and rights","normalize image","annotate stroke regions/order","trace centerlines and brush behavior","construct style-specific CWSR notation","render from notation","compare with held-out exemplars"],
          "status":"awaiting_reference_image_and_annotation",
          "warning":"A catalogue page is not itself a verified image annotation; no authentic style output is claimed."}
        tp=d/f"{character}_{style}.task.json"
        tp.write_text(json.dumps(task,ensure_ascii=False,indent=2),encoding="utf-8")
        tasks.append({"style":style,"task":str(tp.relative_to(output)),"annotation":str(ap.relative_to(output)),"status":task["status"]})
    manifest={"framework":"CWSR","character":character,"created":date.today().isoformat(),
      "standard_dictionary_stroke_count":16 if character=="龍" else None,
      "stroke_count_note":"The 16-stroke count is the standard dictionary form for 龍; cursive, historical, and individual calligraphic realizations may merge, omit, or transform strokes.",
      "styles":tasks,"reference_candidates":REFERENCE_CANDIDATES,"source_note":"See sources.json for web-discovered 龍 examples and a CC BY-SA comparison chart. Catalogue images are not assumed reusable; confirm rights before copying.","reference_sources_file":"sources.json",
      "overall_status":"web_sources_identified_image_download_and_rights_review_pending",
      "next_action":"Download or obtain one rights-cleared exemplar per style, ingest it, preprocess its mask, then annotate and reconstruct each independently."}
    (output/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
    return manifest

def main():
    p=argparse.ArgumentParser(description="Prepare a reference-learning bundle for one Chinese character.")
    p.add_argument("character",help="One Chinese character, e.g. 龍")
    p.add_argument("--output",default=None)
    a=p.parse_args()
    root=Path(__file__).resolve().parents[1]
    out=Path(a.output) if a.output else root/"reference_data"/a.character
    report=prepare(a.character,out)
    print(f"Prepared five style-specific reference tasks for {a.character} in {out}")
    for x in report["styles"]: print(f"  {x['style']}: {x['status']}")
    print("No calligraphy images were fabricated; add selected reference images and annotations to continue.")
if __name__=="__main__": main()
