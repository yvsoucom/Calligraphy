"""Independent SVG and PNG rendering functions; no CRS semantic interpretation."""
from pathlib import Path
from xml.etree.ElementTree import Element,SubElement,tostring
from layer3_implementation.real_calligraphy.svg_renderer import SVGRenderer
CANVAS={"cell_size":160,"margin_x":110,"margin_top":150,"line_gap":70,"character_gap":34,"width":1120,"height":1120}
def render_svg(work):
    w,h,c=CANVAS["width"],CANVAS["height"],CANVAS["cell_size"]
    root=Element("svg",{"xmlns":"http://www.w3.org/2000/svg","width":str(w),"height":str(h),"viewBox":f"0 0 {w} {h}","role":"img","aria-label":"Partial CRS-driven calligraphy simulation"})
    SubElement(root,"title").text="CRS-driven calligraphy simulation"
    SubElement(root,"desc").text="Partial realization using only source-linked median geometry; unresolved labels are not simulated calligraphy."
    SubElement(root,"rect",{"x":"0","y":"0","width":str(w),"height":str(h),"fill":"#f7f2e8"})
    SubElement(root,"text",{"x":str(w/2),"y":"58","text-anchor":"middle","font-size":"30","font-family":"serif","fill":"#28231d"}).text=str(work["context"].get("title","CRS realization"))
    SubElement(root,"text",{"x":str(w/2),"y":"94","text-anchor":"middle","font-size":"13","font-family":"sans-serif","fill":"#665f55"}).text="Partial simulation · source geometry only · unresolved glyphs are not simulated"
    renderer=SVGRenderer()
    for pi,page in enumerate(work["pages"]):
      for li,line in enumerate(page["lines"]):
       for ci,char in enumerate(line["characters"]):
        x=w-CANVAS["margin_x"]-c-li*(c+CANVAS["line_gap"]); y=CANVAS["margin_top"]+ci*(c+CANVAS["character_gap"])
        group=SubElement(root,"g",{"data-page-index":str(pi+1),"data-line-ref":str(line["source_node_ref"]),"data-character-ref":str(char["source_node_ref"]),"data-glyph":str(char["glyph"]),"transform":f"translate({x},{y})"})
        SubElement(group,"rect",{"x":"0","y":"0","width":str(c),"height":str(c),"fill":"none","stroke":"#d7cdbd","stroke-width":"0.8","stroke-dasharray":"3 5"})
        rendered=0
        for s in char["strokes"]:
         if s["status"]!="simulated_from_source_geometry": continue
         meta=s["geometry_metadata"]
         sg=SubElement(group,"g",{"data-stroke-id":str(s.get("task_id") or ""),"data-source-node-ref":s["source_node_ref"],"data-geometry-provenance":"knowledge_derived","data-source-dataset":str(meta.get("source_dataset") or ""),"data-stroke-type-concept-id":str(s.get("stroke_type_concept_id") or "")})
         renderer.render_ink(sg,s["samples"],params=s["render_params"]); rendered+=1
        if not rendered:
         SubElement(group,"text",{"x":str(c/2),"y":str(c*.56),"text-anchor":"middle","font-size":"14","font-family":"sans-serif","fill":"#8c8377","data-placeholder":"not-simulated"}).text="NOT SIMULATED"
    return tostring(root,encoding="utf-8",xml_declaration=True)
def render_png(svg_bytes,output_path,output_width=1680):
    try: import cairosvg
    except ImportError as exc: raise RuntimeError("PNG output requires CairoSVG") from exc
    path=Path(output_path); cairosvg.svg2png(bytestring=svg_bytes,write_to=str(path),output_width=output_width); return path
