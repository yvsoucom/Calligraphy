# Copyright (c) 2025-2026 Lican Huang
# Licensed under the MIT License.
# See the LICENSE file in the project root for details.
"""Structural checks for 篆书 candidate catalogues."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
BASE=ROOT/"layer2_notation/notation_system/taxonomy/supporting/script_catalogues/zhuanshu"
FILES={"strokes":BASE/"zhuanshu_stroke_realization_registry_v1.0.json","components":ROOT/"layer2_notation/notation_system/taxonomy/character/work/script_catalogues/zhuanshu/zhuanshu_component_registry_v1.0.json","characters":BASE/"zhuanshu_exemplar_character_studies_v1.0.json"}
def validate():
    data={k:json.loads(p.read_text(encoding="utf-8")) for k,p in FILES.items()}
    errors=[]
    for key,obj in data.items():
        if obj.get("script")!="zhuanshu": errors.append(f"{key}: script mismatch")
    collections={"strokes":data["strokes"].get("realizations",[]),"components":data["components"].get("components",[]),"characters":data["characters"].get("characters",[])}
    for key,items in collections.items():
        ids=[x.get("id") if key!="characters" else x.get("record_id") for x in items]
        if len(ids)!=len(set(ids)): errors.append(f"{key}: duplicate IDs")
        if any(not x for x in ids): errors.append(f"{key}: missing ID")
    for x in collections["strokes"]:
        if not all(x.get(k) for k in ("id","name_zh","description","family","evidence")): errors.append("stroke entry missing required field")
        if x.get("script")!="zhuanshu": errors.append("stroke script mismatch")
    for x in collections["components"]:
        if not all(x.get(k) for k in ("id","glyph","role","decomposition_status","exemplar_observation_status")): errors.append("component entry missing required field")
    for x in collections["characters"]:
        if x.get("stroke_order_status")=="verified" and (not x.get("stroke_order") or any(e.get("evidence_status")!="verified" for e in x["stroke_order"])): errors.append(f"{x.get('record_id')}: invalid verified order")
        if x.get("decomposition_status")=="unresolved" and x.get("stroke_order_status")!="unknown": errors.append(f"{x.get('record_id')}: unresolved record must keep order unknown")
    return {"ok":not errors,"counts":{k:len(v) for k,v in collections.items()},"errors":errors,"scope":"Structural integrity only; not expert or image validation."}
if __name__=="__main__":
    result=validate(); print(json.dumps(result,ensure_ascii=False,indent=2)); raise SystemExit(0 if result["ok"] else 1)
