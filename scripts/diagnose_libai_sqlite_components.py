#!/usr/bin/env python3
"""Read-only audit of SQLite decomposition eligibility for Li Bai's 12 candidate glyphs."""
from __future__ import annotations
import hashlib, json, sqlite3
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data/layer1_intelligence/knowledge.sqlite3"
SCORE = ROOT / "layer2_notation/notation_instance/instances/libai_jingyesi_kaishu_v1.2.1.json"
GF0013 = ROOT / "layer1_intelligence/knowledge/sources/calligraphy/foundations/gf0013_2009_independent_character_standard.json"
GLYPHS = list("床前光疑是地霜举望低思故")
PROFILE, LANGUAGE = "kaishu", "zh-Hans"

def sha256(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""): h.update(chunk)
    return h.hexdigest()

def valid_parts(parts):
    if not isinstance(parts,list): return []
    return [p for p in parts if isinstance(p,dict)
        and isinstance(p.get("sequence"),int) and not isinstance(p.get("sequence"),bool)
        and isinstance(p.get("glyph"),str) and len(p["glyph"])==1]

def main():
    before=sha256(DB)
    score=json.loads(SCORE.read_text(encoding="utf-8"))
    occurrences=Counter()
    actual_components=0
    for page in score.get("work",{}).get("pages",[]):
        for line in page.get("lines",[]):
            for ch in line.get("characters",[]):
                glyph=ch.get("glyph")
                if glyph in GLYPHS: occurrences[glyph]+=1
                for comp in ch.get("components",[]):
                    if any(str(ref).startswith("prov-layer1-sqlite-decomposition-")
                           for ref in comp.get("provenance_refs",[])):
                        actual_components+=1

    standard=json.loads(GF0013.read_text(encoding="utf-8")).get("official_list",{})
    independent=set(standard.get("characters",[]))
    if standard.get("listed_character_count")!=256 or len(independent)!=256:
        raise SystemExit("GF0013 positive list failed validation; refusing to infer suppression.")

    db=sqlite3.connect(DB.resolve().as_uri()+"?mode=ro",uri=True)
    db.row_factory=sqlite3.Row
    try:
        integrity=db.execute("PRAGMA quick_check").fetchone()[0]
        if integrity!="ok": raise SystemExit(f"SQLite quick_check failed: {integrity}")
        marks=",".join("?" for _ in GLYPHS)
        rows=db.execute(f"""SELECT decomposition_id,glyph,script_profile,status,method,notes,
             parts_json,source_ids_json,created_by,created_at,reviewed_by,reviewed_at,review_rationale
             FROM character_decompositions WHERE glyph IN ({marks})
             ORDER BY glyph,script_profile,decomposition_id""",GLYPHS).fetchall()
        all_rows=db.execute("""SELECT decomposition_id,glyph,script_profile,status,method,notes,
             parts_json,source_ids_json,created_by,created_at,reviewed_by,reviewed_at,review_rationale
             FROM character_decompositions ORDER BY glyph,script_profile,decomposition_id""").fetchall()
        all_records=[]
        for row in all_rows:
            item=dict(row)
            item["parts"]=json.loads(item.pop("parts_json") or "[]")
            item["source_ids"]=json.loads(item.pop("source_ids_json") or "[]")
            all_records.append(item)
        records=[]; projected_occurrences=0; projected_components=0
        for row in rows:
            r=dict(row); parts=json.loads(r.pop("parts_json") or "[]")
            sources=json.loads(r.pop("source_ids_json") or "[]"); valid=valid_parts(parts)
            reasons=[]
            if r["status"] not in {"candidate","needs_review"}: reasons.append(f"status_not_attachable:{r['status']}")
            if r["script_profile"]!=PROFILE: reasons.append(f"script_profile_mismatch:{r['script_profile']!r}!={PROFILE!r}")
            if LANGUAGE in {"zh-Hans","zh-CN"} and r["glyph"] in independent:
                reasons.append("suppressed_by_GF0013_independent_character_positive_list")
            if not valid: reasons.append("no_valid_component_parts")
            passes=not reasons; n=occurrences[r["glyph"]] if passes else 0
            if passes: projected_occurrences+=n; projected_components+=len(valid)*n
            records.append({**r,"parts":parts,"valid_parts":valid,"source_ids":sources,
                "attachment_filters_pass":passes,"skip_reasons":reasons,
                "score_occurrences":occurrences[r["glyph"]],
                "components_per_occurrence_if_applied":len(valid),
                "projected_components_across_score":len(valid)*n})
    finally: db.close()
    after=sha256(DB)
    report={
      "report_schema":"libai_sqlite_component_diagnostic.v1","read_only":True,
      "database_integrity":integrity,"database_sha256_before":before,
      "database_sha256_after":after,"database_unchanged":before==after,
      "score_id":score.get("score_id"),"script_profile":PROFILE,"language_scope":LANGUAGE,
      "glyphs_audited":GLYPHS,
      "all_character_decompositions_row_count":len(all_records),
      "all_character_decompositions_rows":all_records,
      "glyph_and_id_inventory":[{"glyph":g,"decomposition_ids":[x["decomposition_id"] for x in all_records if x["glyph"]==g]} for g in sorted({x["glyph"] for x in all_records})],
      "glyphs":[{"glyph":g,"score_occurrences":occurrences[g],
        "gf0013_independent_positive":g in independent,
        "matching_sqlite_record_count":sum(x["glyph"]==g for x in records),
        "records":[x for x in records if x["glyph"]==g]} for g in GLYPHS],
      "summary":{
        "matching_sqlite_records_all_profiles_and_statuses":len(records),
        "records_passing_all_attachment_filters":sum(x["attachment_filters_pass"] for x in records),
        "records_skipped":sum(not x["attachment_filters_pass"] for x in records),
        "score_occurrences_that_would_receive_sqlite_parts":projected_occurrences,
        "sqlite_derived_components_that_would_be_attached":projected_components,
        "sqlite_derived_components_already_in_canonical_score":actual_components},
      "notes":[
        "All script profiles and statuses are inventoried; the composer query itself requires an exact script-profile match.",
        "Attachment rules mirror _apply_sqlite_candidate_decompositions: candidate/needs_review status, exact profile, valid parts, and GF0013 suppression for simplified Chinese.",
        "The standard Li Bai request has no user-supplied component trees; explicit-tree precedence is not activated.",
        "Approved records are reported but not attached by this candidate pathway.",
        "No score, database, source record, or review status is modified."
      ]}
    if before!=after: raise SystemExit("Database SHA-256 changed during read-only diagnostic.")
    out=ROOT/"libai_sqlite_component_diagnostic.json"
    out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"summary":report["summary"],"all_character_decompositions_row_count":len(all_records),"all_character_decompositions_rows":all_records,"glyph_and_id_inventory":report["glyph_and_id_inventory"]},ensure_ascii=False,indent=2))
    print(f"REPORT={out}")
if __name__=="__main__": main()
